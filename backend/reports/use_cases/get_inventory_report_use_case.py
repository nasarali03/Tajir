from django.db.models import F

from inventory.models import Product


class GetInventoryReportUseCase:
    """Inventory status report (stock value at sell price, in cartons)."""

    def execute(self, tenant):
        products = Product.objects.filter(tenant=tenant).values(
            'id', 'name', 'stock_quantity', 'low_stock_threshold', 'sell_price'
        ).annotate(stock_value=F('stock_quantity') * F('sell_price') * F('packs_per_carton'))
        return {'products': list(products)}
