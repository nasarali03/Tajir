from ..models import Customer


class ListCustomersUseCase:
    """Queryset of customers scoped to the given tenant."""

    def execute(self, tenant):
        return Customer.objects.filter(tenant=tenant)
