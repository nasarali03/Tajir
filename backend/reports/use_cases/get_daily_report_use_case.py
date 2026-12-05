from django.db.models import Count, Sum
from django.utils import timezone

from billing.models import Bill, Payment


class GetDailyReportUseCase:
    """Get today's sales summary"""

    def execute(self, tenant):
        today = timezone.localdate()

        bills = Bill.objects.filter(
            tenant=tenant,
            created_at__date=today
        ).exclude(status='cancelled').aggregate(
            total_sales=Sum('total_amount'),
            bill_count=Count('id')
        )

        payments = Payment.objects.filter(
            tenant=tenant,
            created_at__date=today
        ).aggregate(
            total_payments=Sum('amount'),
            payment_count=Count('id')
        )

        return {
            'date': today,
            'sales': {
                'total': bills['total_sales'] or 0,
                'count': bills['bill_count'] or 0
            },
            'payments': {
                'total': payments['total_payments'] or 0,
                'count': payments['payment_count'] or 0
            }
        }
