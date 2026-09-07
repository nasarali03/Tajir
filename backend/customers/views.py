from decimal import Decimal, InvalidOperation

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.db.models import F, Sum
from .models import Customer
from .serializers import CustomerSerializer
from rest_framework.permissions import IsAuthenticated
from core.permissions import HasWorkerPermission


class CustomerViewSet(viewsets.ModelViewSet):
    """ViewSet for Customer management"""
    
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_manage_customers'

    def initial(self, request, *args, **kwargs):
        if self.action in ('list', 'retrieve'):
            self.required_permission = 'can_create_bill'
        else:
            self.required_permission = 'can_manage_customers'
        super().initial(request, *args, **kwargs)
    
    def get_queryset(self):
        """Filter customers by tenant"""
        return Customer.objects.filter(tenant=self.request.user.tenant)
    
    @action(detail=True, methods=['get'], url_path='ledger')
    def ledger(self, request, pk=None):
        """Get customer's transaction ledger"""
        customer = self.get_object()
        
        # Get all bills for this customer
        from billing.models import Bill, Payment
        bills = Bill.objects.filter(customer=customer).prefetch_related('items__product', 'payments')
        payments = Payment.objects.filter(bill__customer=customer)
        
        ledger_entries = []
        
        # Add bill entries
        for bill in bills:
            ledger_entries.append({
                'date': bill.created_at,
                'type': 'bill',
                'description': f'Bill #{bill.id}',
                'amount': float(bill.total_amount),
                'balance': float(bill.outstanding_amount)
            })
        
        # Add payment entries
        for payment in payments:
            description = (
                f'Payment for Bill #{payment.bill.id}' if payment.bill else 'Customer payment'
            )
            balance = float(payment.bill.outstanding_amount) if payment.bill else float(customer.outstanding_balance)
            ledger_entries.append({
                'date': payment.created_at,
                'type': 'payment',
                'description': description,
                'amount': -float(payment.amount),  # Negative for payments
                'balance': balance
            })
        
        # Sort by date
        ledger_entries.sort(key=lambda x: x['date'])
        
        return Response({
            'customer': CustomerSerializer(customer).data,
            'ledger': ledger_entries
        })
    
    @action(detail=True, methods=['post'], url_path='payment')
    def record_payment(self, request, pk=None):
        """Record a payment from customer"""
        customer = self.get_object()
        amount = request.data.get('amount')
        bill_id = request.data.get('bill_id')  # Optional - payment towards specific bill
        notes = request.data.get('notes', '')
        
        if not amount:
            return Response(
                {'error': 'amount is required'},
                status=400
            )
        
        try:
            amount = Decimal(str(amount))
        except (ValueError, InvalidOperation):
            return Response(
                {'error': 'amount must be a number'},
                status=400
            )
        
        if amount <= 0:
            return Response(
                {'error': 'amount must be positive'},
                status=400
            )
        
        with transaction.atomic():
            from billing.models import Bill, Payment
            
            if bill_id:
                # Payment towards specific bill
                try:
                    bill = Bill.objects.get(id=bill_id, customer=customer, tenant=customer.tenant)
                except Bill.DoesNotExist:
                    return Response(
                        {'error': 'Bill not found'},
                        status=404
                    )
                
                if bill.outstanding_amount < amount:
                    return Response(
                        {'error': f'Payment amount exceeds outstanding balance of {bill.outstanding_amount}'},
                        status=400
                    )
                
                # Create payment
                payment = Payment.objects.create(
                    customer=customer,
                    tenant=customer.tenant,
                    bill=bill,
                    amount=amount,
                    received_by=request.user,
                    notes=notes
                )
                
                # Update bill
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
                payments_created = []
                
                for bill in outstanding_bills:
                    if remaining_amount <= 0:
                        break
                    
                    bill_payment = min(remaining_amount, bill.remaining_amount)
                    
                    payment = Payment.objects.create(
                        customer=customer,
                        tenant=customer.tenant,
                        bill=bill,
                        amount=bill_payment,
                        received_by=request.user,
                        notes=notes
                    )
                    
                    bill.paid_amount += bill_payment
                    bill.save()
                    
                    payments_created.append(payment)
                    remaining_amount -= bill_payment
                
                if remaining_amount > 0:
                    return Response(
                        {'error': f'Payment amount exceeds total outstanding balance. Overpayment: {remaining_amount}'},
                        status=400
                    )
            
            # Update customer balance
            customer.outstanding_balance -= amount
            customer.save()
            
            return Response({
                'message': f'Payment of {amount} recorded successfully',
                'customer': CustomerSerializer(customer).data
            })
