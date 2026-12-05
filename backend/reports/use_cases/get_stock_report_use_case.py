from django.db.models import Case, CharField, F, Value, When

from inventory.models import Product


class GetStockReportUseCase:
    """Current stock levels (cartons) with low-stock flags."""

    def execute(self, tenant):
        products = Product.objects.filter(tenant=tenant).values(
            'id', 'name', 'stock_quantity', 'low_stock_threshold', 'sell_price', 'packs_per_carton'
        ).annotate(
            stock_value=F('stock_quantity') * F('sell_price') * F('packs_per_carton'),
            status=Case(
                When(stock_quantity=0, then=Value('out_of_stock')),
                When(stock_quantity__lte=F('low_stock_threshold'), then=Value('low_stock')),
                default=Value('normal'),
                output_field=CharField(),
            ),
        ).order_by('stock_quantity')
        return {'products': list(products)}
