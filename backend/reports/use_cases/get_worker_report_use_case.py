from django.db.models import Count, Sum

from billing.models import Bill


class GetWorkerReportUseCase:
    """Get per-worker sales comparison"""

    def execute(self, tenant):
        worker_sales = Bill.objects.filter(
            tenant=tenant
        ).values('created_by__username').annotate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        ).order_by('-total_sales')

        return {'workers': list(worker_sales)}
