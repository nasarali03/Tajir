from django.db.models import Count, Q, Sum
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied

from accounts.helpers.super_admin import is_super_admin
from accounts.models import Tenant, User
from billing.models import Payment

from ._shared import active_bills, as_decimal, month_start


class GetSuperAdminDashboardUseCase:
    """Authorizes and assembles the super-admin dashboard payload."""

    def execute(self, requesting_user):
        if not is_super_admin(requesting_user):
            raise PermissionDenied({'detail': 'Only super admin can access dashboard.'})

        data = self._get_data()
        return {
            'stats': data['stats'],
            'recent_tenants': data['recent_tenants'],
        }

    def _get_data(self):
        today = timezone.now().date()
        start_of_month = month_start()

        # ─── QUERY 1: All tenant counts in ONE query ──────────────
        # Before: 5 separate COUNT queries on Tenant table
        # After:  1 query using conditional Count filters
        tenant_stats = Tenant.objects.aggregate(
            total=Count('id'),
            active=Count('id', filter=Q(status=Tenant.TenantStatus.ACTIVE)),
            trial=Count('id', filter=Q(status=Tenant.TenantStatus.TRIAL)),
            inactive=Count('id', filter=Q(status=Tenant.TenantStatus.INACTIVE)),
            suspended=Count('id', filter=Q(status=Tenant.TenantStatus.SUSPENDED)),
        )

        # ─── QUERY 2: All bill stats in ONE query ─────────────────
        # Before: active_bills() called 3 times = 3 queries
        # After:  1 query with conditional aggregations
        bill_stats = active_bills().aggregate(
            total_bills=Count('id'),
            bills_today=Count('id', filter=Q(created_at__date=today)),
            monthly_revenue=Sum('total_amount', filter=Q(created_at__gte=start_of_month)),
            total_revenue=Sum('total_amount'),  # all-time, different from monthly
        )

        # ─── QUERY 3: Total payments ──────────────────────────────
        total_payments = as_decimal(
            Payment.all_objects.aggregate(total=Sum('amount'))['total']
        )

        # ─── QUERY 4: Total non-admin users ───────────────────────
        total_users = (
            User.objects
            .exclude(role='super_admin')
            .exclude(is_superuser=True)
            .count()
        )

        # ─── QUERY 5: Recent tenants ──────────────────────────────
        recent_tenants = (
            Tenant.objects
            .only('id', 'name', 'status', 'created_at')
            .order_by('-created_at')[:5]
        )

        return {
            'stats': {
                # tenant counts — from single aggregate query
                'total_tenants': tenant_stats['total'] or 0,
                'active_tenants': tenant_stats['active'] or 0,
                'trial_tenants': tenant_stats['trial'] or 0,
                'inactive_tenants': tenant_stats['inactive'] or 0,
                'suspended_tenants': tenant_stats['suspended'] or 0,

                # bill stats — from single aggregate query
                'total_bills': bill_stats['total_bills'] or 0,
                'bills_today': bill_stats['bills_today'] or 0,
                'monthly_revenue': float(bill_stats['monthly_revenue'] or 0),
                'total_revenue': float(bill_stats['total_revenue'] or 0),

                # payments + users
                'total_payments': float(total_payments),
                'total_users': total_users,
            },
            'recent_tenants': recent_tenants,
        }
