class GetCustomerLedgerUseCase:
    """Builds a customer's chronological transaction ledger (bills + payments)."""

    def execute(self, customer):
        from billing.models import Bill, Payment

        bills = Bill.objects.filter(customer=customer).prefetch_related('items__product', 'payments')
        payments = Payment.objects.filter(bill__customer=customer)

        ledger_entries = []

        for bill in bills:
            ledger_entries.append({
                'date': bill.created_at,
                'type': 'bill',
                'description': f'Bill #{bill.id}',
                'amount': float(bill.total_amount),
                'balance': float(bill.outstanding_amount)
            })

        for payment in payments:
            description = (
                f'Payment for Bill #{payment.bill.id}' if payment.bill else 'Customer payment'
            )
            balance = (
                float(payment.bill.outstanding_amount) if payment.bill else float(customer.outstanding_balance)
            )
            ledger_entries.append({
                'date': payment.created_at,
                'type': 'payment',
                'description': description,
                'amount': -float(payment.amount),  # Negative for payments
                'balance': balance
            })

        ledger_entries.sort(key=lambda x: x['date'])
        return ledger_entries
