from django.db.models import F

from inventory.models import Product

# NOTE: references Product fields (current_stock, min_stock_level,
# max_stock_level, selling_price) that don't exist on the actual Product
# model. See get_stock_report_use_case.py for details.


class GetInventoryReportUseCase:
    """Get inventory status report"""

    def execute(self, tenant):
        products = Product.objects.filter(tenant=tenant).values(
            'name', 'current_stock', 'min_stock_level', 'max_stock_level', 'selling_price'
        ).annotate(
            stock_value=F('current_stock') * F('selling_price')
        )

        return {'products': list(products)}
