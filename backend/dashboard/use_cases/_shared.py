"""
Small helpers shared by the dashboard use case classes.
Not a use case itself - just avoids repeating the same active-bills
query and numeric-default logic in both dashboard use cases.
"""
from decimal import Decimal

from django.utils import timezone

from billing.models import Bill


def active_bills(tenant=None):
    qs = Bill.all_objects.exclude(status='cancelled')
    if tenant is not None:
        qs = qs.filter(tenant=tenant)
    return qs


def month_start():
    now = timezone.now()
    return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def as_decimal(value):
    return value if value is not None else Decimal('0')
