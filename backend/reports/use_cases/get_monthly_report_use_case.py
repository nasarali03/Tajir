from datetime import timedelta

from django.db.models import Count, Sum
from django.utils import timezone

from billing.models import Bill


class GetMonthlyReportUseCase:
    """Get monthly sales breakdown (last 12 months)"""

    def execute(self, tenant):
        monthly_data = []
        for i in range(12):
            month_start = timezone.now().date().replace(day=1) - timedelta(days=i * 30)
            month_end = month_start.replace(day=28) + timedelta(days=4)  # Last day of month
            month_end = month_end - timedelta(days=month_end.day)

            sales = Bill.objects.filter(
                tenant=tenant,
                created_at__date__gte=month_start,
                created_at__date__lte=month_end
            ).aggregate(
                total=Sum('total_amount'),
                count=Count('id')
            )

            monthly_data.append({
                'month': month_start.strftime('%Y-%m'),
                'sales': sales['total'] or 0,
                'bill_count': sales['count'] or 0
            })

        return {'monthly': monthly_data[::-1]}  # Reverse to show oldest first
