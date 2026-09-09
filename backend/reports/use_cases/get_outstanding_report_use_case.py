from customers.models import Customer
from customers.serializers import CustomerSerializer


class GetOutstandingReportUseCase:
    """Get all customers with outstanding balances"""

    def execute(self, tenant):
        customers = Customer.objects.filter(
            tenant=tenant,
            outstanding_balance__gt=0
        ).order_by('-outstanding_balance')

        return {'customers': CustomerSerializer(customers, many=True).data}
