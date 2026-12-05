from datetime import timedelta

from django.utils import timezone

PERIOD_DAYS = {'day': 1, 'today': 1, 'week': 7, 'month': 30, 'year': 365}


def period_start(period):
    """First local date included in the period ("day" = today only). Unknown values mean 30 days."""
    return timezone.localdate() - timedelta(days=PERIOD_DAYS.get(period, 30) - 1)
