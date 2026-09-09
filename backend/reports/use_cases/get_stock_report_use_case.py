from django.db.models import Case, CharField, F, Value, When

from inventory.models import Product

# NOTE: references Product fields (current_stock, min_stock_level,
# max_stock_level, selling_price) that don't exist on the actual Product
# model (see inventory/models.py: stock_quantity, low_stock_threshold,
# sell_price). This was already broken before this class existed - logic
# was moved here as-is; fixing the field names is a separate change.


class GetStockReportUseCase:
    """Get current stock levels + low stock alerts"""

    def execute(self, tenant):
        products = Product.objects.filter(tenant=tenant).values(
            'name', 'current_stock', 'min_stock_level', 'max_stock_level', 'selling_price'
        ).annotate(
            stock_value=F('current_stock') * F('selling_price'),
            status=Case(
                When(current_stock__lte=F('min_stock_level'), then=Value('low_stock')),
                When(current_stock__gte=F('max_stock_level'), then=Value('overstock')),
                default=Value('normal'),
                output_field=CharField()
            )
        ).order_by('current_stock')

        return {'products': list(products)}
