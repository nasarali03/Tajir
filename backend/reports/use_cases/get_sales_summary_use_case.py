from django.db.models import Count, Sum

from billing.models import Bill


class GetSalesSummaryUseCase:
    """Get sales summary by period"""

    def execute(self, tenant, period):
        # This is a simplified version - in production you'd use proper date filtering
        bills = Bill.objects.filter(tenant=tenant).values('created_at__date').annotate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        ).order_by('-created_at__date')[:30]  # Last 30 days

        return {
            'period': period,
            'data': list(bills)
        }
