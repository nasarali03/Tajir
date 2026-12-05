from django.db.models import F, Min, Q

from ..models import Customer


class ListCustomersUseCase:
    """Queryset of customers scoped to the given tenant."""

    def execute(self, tenant):
        return Customer.objects.filter(tenant=tenant).annotate(
            oldest_unpaid_at=Min('bills__created_at', filter=Q(bills__paid_amount__lt=F('bills__total_amount')))
        ).order_by('name', 'id')  # explicit: GROUP BY drops Meta.ordering; id breaks ties for stable pages
