from django.db.models import Sum

from billing.models import BillItem
from ._period import period_start


class GetTopProductsUseCase:
    """Best-selling products for the period by revenue (top 10)."""

    def execute(self, tenant, period='month'):
        rows = (
            BillItem.objects.filter(bill__tenant=tenant, bill__created_at__date__gte=period_start(period))
            .exclude(bill__status='cancelled')
            .values('product_id', 'product__name')
            .annotate(units=Sum('quantity'), revenue=Sum('total_price'))
            .order_by('-revenue')[:10]
        )
        return {'products': list(rows)}
