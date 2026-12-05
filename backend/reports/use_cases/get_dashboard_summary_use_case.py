from django.db.models import F, Sum

from billing.models import Bill, Payment
from customers.models import Customer
from inventory.models import Product


class GetDashboardSummaryUseCase:
    """Get dashboard summary data"""

    def execute(self, tenant):
        products = Product.objects.filter(tenant=tenant)
        customers = Customer.objects.filter(tenant=tenant)
        total_sales = Bill.objects.filter(tenant=tenant).aggregate(t=Sum('total_amount'))['t'] or 0
        total_payments = Payment.objects.filter(tenant=tenant).aggregate(t=Sum('amount'))['t'] or 0

        return {
            'products': {
                'total': products.count(),
                'low_stock': products.filter(stock_quantity__lte=F('low_stock_threshold')).count(),
            },
            'customers': {
                'total': customers.count(),
                'active': customers.filter(is_active=True).count(),
            },
            'billing': {
                'total_bills': Bill.objects.filter(tenant=tenant).count(),
                'total_sales': total_sales,
                'total_payments': total_payments,
                'outstanding_amount': total_sales - total_payments,
            },
        }
