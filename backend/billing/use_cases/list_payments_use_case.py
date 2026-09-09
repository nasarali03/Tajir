from ..models import Payment


class ListPaymentsUseCase:
    """Payments scoped to the tenant."""

    def execute(self, tenant):
        return Payment.objects.filter(tenant=tenant).select_related('customer', 'bill', 'received_by')
