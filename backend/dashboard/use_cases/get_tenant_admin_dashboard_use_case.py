from decimal import Decimal

from django.db.models import Count, F, Max, Q, Sum
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import User
from billing.models import Payment
from customers.models import Customer
from inventory.models import Product

from ._shared import active_bills, as_decimal


class GetTenantAdminDashboardUseCase:
    """Authorizes and assembles the tenant-admin dashboard payload."""

    def execute(self, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({'detail': 'Only tenant admins can access dashboard.'})

        tenant = requesting_user.tenant
        if not tenant:
            raise ValidationError({'detail': 'Tenant admin is not associated with a tenant.'})

        data = self._get_data(tenant)
        return {
            'stats': data['stats'],
            'low_stock_products': data['low_stock_products'],
            'recent_bills': data['recent_bills'],
            'sales_feed': data['recent_bills'][:5],
            'worker_performance': data['worker_performance'],
        }

    def _get_data(self, tenant):
        today = timezone.localdate()
        tenant_bills = active_bills(tenant=tenant)

        # ── QUERY 1: All bill stats in one aggregate ──────────────
        bill_stats = tenant_bills.aggregate(
            total_revenue=Sum('total_amount'),
            today_revenue=Sum('total_amount', filter=Q(created_at__date=today)),
            bills_today=Count('id', filter=Q(created_at__date=today)),
        )

        # ── QUERY 2: All worker counts in one aggregate ───────────
        worker_stats = (
            User.objects
            .filter(tenant=tenant, role='user')
            .aggregate(
                total=Count('id'),
                active=Count('id', filter=Q(is_active=True)),
            )
        )

        # ── QUERY 3: All product stats in one aggregate ───────────
        product_stats = (
            Product.all_objects
            .filter(tenant=tenant, is_active=True)
            .aggregate(
                total=Count('id'),
                low_stock=Count('id', filter=Q(stock_quantity__lte=F('low_stock_threshold'))),
            )
        )

        # ── QUERY 4: Low stock products list ─────────────────────
        low_stock_products = list(
            Product.all_objects
            .filter(
                tenant=tenant,
                is_active=True,
                stock_quantity__lte=F('low_stock_threshold'),
            )
            .only('id', 'name', 'stock_quantity', 'low_stock_threshold', 'unit_type')
            .order_by('stock_quantity')[:10]
        )

        # ── QUERY 5: Customer count ───────────────────────────────
        total_customers = Customer.all_objects.filter(tenant=tenant).count()

        # ── QUERY 6: Payments aggregate ──────────────────────────
        total_payments = as_decimal(
            Payment.all_objects
            .filter(tenant=tenant)
            .aggregate(total=Sum('amount'))['total']
        )

        # ── QUERY 7: Recent bills ─────────────────────────────────
        recent_bills = list(
            tenant_bills
            .select_related('customer', 'created_by')
            .only(
                'id', 'total_amount', 'status', 'created_at',
                'customer__id', 'customer__name',
                'created_by__id', 'created_by__first_name', 'created_by__last_name',
            )
            .order_by('-created_at')[:10]
        )

        # ── QUERY 8: Per-worker performance today ─────────────────
        worker_today = {
            r['created_by']: r for r in tenant_bills.filter(created_at__date=today)
            .values('created_by').annotate(bills=Count('id'), revenue=Sum('total_amount'), last_sale=Max('created_at'))
        }
        worker_performance = [
            {
                'id': w.id,
                'name': w.get_full_name() or w.username,
                'bills': worker_today.get(w.id, {}).get('bills', 0),
                'revenue': float(as_decimal(worker_today.get(w.id, {}).get('revenue'))),
                'last_sale': worker_today.get(w.id, {}).get('last_sale'),
            }
            for w in User.objects.filter(tenant=tenant, role='user', is_active=True).order_by('id')
        ]

        # ── Derived values (no extra queries) ────────────────────
        total_revenue = as_decimal(bill_stats['total_revenue'])
        today_revenue = as_decimal(bill_stats['today_revenue'])
        outstanding = max(total_revenue - total_payments, Decimal('0'))

        return {
            'stats': {
                'total_revenue': float(total_revenue),
                'today_revenue': float(today_revenue),
                'bills_today': bill_stats['bills_today'] or 0,
                'total_workers': worker_stats['total'] or 0,
                'active_workers': worker_stats['active'] or 0,
                'total_products': product_stats['total'] or 0,
                'low_stock': product_stats['low_stock'] or 0,
                'total_customers': total_customers,
                'total_payments': float(total_payments),
                'outstanding_amount': float(outstanding),
            },
            'low_stock_products': low_stock_products,
            'recent_bills': recent_bills,
            'worker_performance': worker_performance,
        }
