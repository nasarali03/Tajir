from rest_framework.exceptions import ValidationError


class MarkPaidUseCase:
    """Marks a fully-paid bill as confirmed."""

    def execute(self, bill):
        if bill.outstanding_amount > 0:
            raise ValidationError({
                'error': f'Cannot mark as paid. Outstanding amount: {bill.outstanding_amount}'
            })

        bill.status = 'confirmed'
        bill.save(update_fields=['status'])
