from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import NotFound, ValidationError

from ..serializers import CustomerSerializer


class RecordCustomerPaymentUseCase:
    """
    Records a payment from a customer, either against a specific bill or,
    if no bill is given, applied FIFO across the customer's oldest
    outstanding bills. Raising (rather than returning) on every error path
    keeps the whole operation inside one atomic transaction, so a rejected
    overpayment never leaves partially-applied payments behind.
    """

    def execute(self, customer, amount, bill_id, notes, request):
        from billing.models import Bill, Payment

        if not amount:
            raise ValidationError({'error': 'amount is required'})

        try:
            amount = Decimal(str(amount))
        except (ValueError, InvalidOperation):
            raise ValidationError({'error': 'amount must be a number'})

        if amount <= 0:
            raise ValidationError({'error': 'amount must be positive'})

        with transaction.atomic():
            if bill_id:
                # Payment towards specific bill
                try:
                    bill = Bill.objects.get(id=bill_id, customer=customer, tenant=customer.tenant)
                except Bill.DoesNotExist:
                    raise NotFound({'error': 'Bill not found'})

                if bill.outstanding_amount < amount:
                    raise ValidationError({
                        'error': f'Payment amount exceeds outstanding balance of {bill.outstanding_amount}'
                    })

                Payment.objects.create(
                    customer=customer,
                    tenant=customer.tenant,
                    bill=bill,
                    amount=amount,
                    received_by=request.user,
                    notes=notes
                )

                bill.paid_amount += amount
                bill.save()

            else:
                # General payment - apply to oldest outstanding bills
                outstanding_bills = Bill.objects.filter(
                    customer=customer,
                    tenant=customer.tenant
                ).annotate(
                    remaining_amount=F('total_amount') - F('paid_amount')
                ).filter(remaining_amount__gt=0).order_by('created_at')

                remaining_amount = amount

                for bill in outstanding_bills:
                    if remaining_amount <= 0:
                        break

                    bill_payment = min(remaining_amount, bill.remaining_amount)

                    Payment.objects.create(
                        customer=customer,
                        tenant=customer.tenant,
                        bill=bill,
                        amount=bill_payment,
                        received_by=request.user,
                        notes=notes
                    )

                    bill.paid_amount += bill_payment
                    bill.save()

                    remaining_amount -= bill_payment

                if remaining_amount > 0:
                    raise ValidationError({
                        'error': f'Payment amount exceeds total outstanding balance. Overpayment: {remaining_amount}'
                    })

            # Update customer balance
            customer.outstanding_balance -= amount
            customer.save()

        return {
            'message': f'Payment of {amount} recorded successfully',
            'customer': CustomerSerializer(customer).data
        }
