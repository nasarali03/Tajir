from django.db.models import F, Sum

from billing.models import Bill, Payment
from customers.models import Customer
from inventory.models import Product

# NOTE: references Product fields (current_stock, min_stock_level) that
# don't exist on the actual Product model (see inventory/models.py:
# stock_quantity, low_stock_threshold). This was already broken before
# this class existed - logic was moved here as-is; fixing the field names
# is a separate change.


class GetDashboardSummaryUseCase:
    """Get dashboard summary data"""

    def execute(self, tenant):
        total_products = Product.objects.filter(tenant=tenant).count()
        low_stock_products = Product.objects.filter(
            tenant=tenant,
            current_stock__lte=F('min_stock_level')
        ).count()

        total_customers = Customer.objects.filter(tenant=tenant).count()
        active_customers = Customer.objects.filter(
            tenant=tenant,
            is_active=True
        ).count()

        total_bills = Bill.objects.filter(tenant=tenant).count()
        total_sales = Bill.objects.filter(tenant=tenant).aggregate(
            total=Sum('total_amount')
        )['total'] or 0

        total_payments = Payment.objects.filter(
            bill__tenant=tenant
        ).aggregate(total=Sum('amount'))['total'] or 0

        outstanding_amount = total_sales - total_payments

        return {
            'products': {
                'total': total_products,
                'low_stock': low_stock_products
            },
            'customers': {
                'total': total_customers,
                'active': active_customers
            },
            'billing': {
                'total_bills': total_bills,
                'total_sales': total_sales,
                'total_payments': total_payments,
                'outstanding_amount': outstanding_amount
            }
        }
