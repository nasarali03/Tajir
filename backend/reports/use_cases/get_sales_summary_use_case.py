from django.db.models import Count, Sum
from django.db.models.functions import TruncDate

from billing.models import Bill
from ._period import period_start


class GetSalesSummaryUseCase:
    """Sales per local day for the period (day|week|month|year), oldest first, excluding cancelled bills."""

    def execute(self, tenant, period):
        rows = (
            Bill.objects.filter(tenant=tenant, created_at__date__gte=period_start(period))
            .exclude(status='cancelled')
            .annotate(day=TruncDate('created_at'))
            .values('day')
            .annotate(total_sales=Sum('total_amount'), bill_count=Count('id'))
            .order_by('day')
        )
        return {
            'period': period,
            'data': [{'date': r['day'], 'total_sales': r['total_sales'], 'bill_count': r['bill_count']} for r in rows],
        }
