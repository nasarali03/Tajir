from ..models import StockMovement


class ListStockMovementsUseCase:
    """Queryset of stock movements scoped to the given tenant, optionally filtered by product."""

    def execute(self, tenant, product_id=None):
        qs = StockMovement.objects.filter(tenant=tenant).select_related('product', 'performed_by')
        if product_id:
            qs = qs.filter(product_id=product_id)
        return qs.order_by('-created_at', '-id')
