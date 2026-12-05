from django.db.models import Count, Sum
from django.utils import timezone

from billing.models import Bill


class GetMonthlyReportUseCase:
    """Monthly sales for the last 12 calendar months, oldest first."""

    def execute(self, tenant):
        today = timezone.localdate()
        year, month = today.year, today.month
        months = []
        for _ in range(12):
            months.append((year, month))
            month -= 1
            if month == 0:
                year, month = year - 1, 12

        monthly = []
        for y, m in reversed(months):
            s = Bill.objects.filter(
                tenant=tenant, created_at__year=y, created_at__month=m
            ).aggregate(total=Sum('total_amount'), count=Count('id'))
            monthly.append({'month': f'{y}-{m:02d}', 'sales': s['total'] or 0, 'bill_count': s['count'] or 0})
        return {'monthly': monthly}
