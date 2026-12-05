from django.db.models import Count, Sum

from billing.models import Bill
from ._period import period_start


class GetWorkerReportUseCase:
    """Per-worker sales for the period (default: month)."""

    def execute(self, tenant, period='month'):
        rows = (
            Bill.objects.filter(tenant=tenant, created_at__date__gte=period_start(period))
            .exclude(status='cancelled')
            .values('created_by', 'created_by__username', 'created_by__first_name')
            .annotate(total_sales=Sum('total_amount'), bill_count=Count('id'))
            .order_by('-total_sales')
        )
        return {'workers': list(rows)}
