from datetime import timedelta

from django.db.models import Count, Sum
from django.utils import timezone

from billing.models import Bill


class GetWeeklyReportUseCase:
    """Get this week's sales vs last week"""

    def execute(self, tenant):
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        last_week_start = week_start - timedelta(days=7)
        last_week_end = week_start - timedelta(days=1)

        this_week = Bill.objects.filter(
            tenant=tenant,
            created_at__date__gte=week_start
        ).aggregate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        )

        last_week = Bill.objects.filter(
            tenant=tenant,
            created_at__date__gte=last_week_start,
            created_at__date__lte=last_week_end
        ).aggregate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        )

        return {
            'this_week': {
                'start_date': week_start,
                'sales': this_week['total_sales'] or 0,
                'bill_count': this_week['bill_count'] or 0
            },
            'last_week': {
                'start_date': last_week_start,
                'end_date': last_week_end,
                'sales': last_week['total_sales'] or 0,
                'bill_count': last_week['bill_count'] or 0
            }
        }
