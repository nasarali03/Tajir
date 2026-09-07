from decimal import Decimal

from django.db.models import F, Sum,Count, Sum, Q
from django.utils import timezone

from accounts.models import Tenant, User
from billing.models import Bill, Payment
from customers.models import Customer
from inventory.models import Product

def _active_bills(tenant=None):
    qs = Bill.all_objects.exclude(status='cancelled')
    if tenant is not None:
        qs = qs.filter(tenant=tenant)
    return qs


def _month_start():
    now = timezone.now()
    return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def _decimal(value):
    return value if value is not None else Decimal('0')



def get_super_admin_dashboard_data():
    today       = timezone.now().date()
    month_start = _month_start()

    # ─── QUERY 1: All tenant counts in ONE query ──────────────
    # Before: 5 separate COUNT queries on Tenant table
    # After:  1 query using conditional Count filters
    tenant_stats = Tenant.objects.aggregate(
        total    =Count('id'),
        active   =Count('id', filter=Q(status=Tenant.TenantStatus.ACTIVE)),
        trial    =Count('id', filter=Q(status=Tenant.TenantStatus.TRIAL)),
        inactive =Count('id', filter=Q(status=Tenant.TenantStatus.INACTIVE)),
        suspended=Count('id', filter=Q(status=Tenant.TenantStatus.SUSPENDED)),
    )

    # ─── QUERY 2: All bill stats in ONE query ─────────────────
    # Before: _active_bills() called 3 times = 3 queries
    # After:  1 query with conditional aggregations
    bill_stats = _active_bills().aggregate(
        total_bills    =Count('id'),
        bills_today    =Count('id',   filter=Q(created_at__date=today)),
        monthly_revenue=Sum('total_amount',
                            filter=Q(created_at__gte=month_start)),
        total_revenue  =Sum('total_amount'),  # all-time, different from monthly
    )

    # ─── QUERY 3: Total payments ──────────────────────────────
    total_payments = _decimal(
        Payment.all_objects
        .aggregate(total=Sum('amount'))['total']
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
            'total_tenants'    : tenant_stats['total']     or 0,
            'active_tenants'   : tenant_stats['active']    or 0,
            'trial_tenants'    : tenant_stats['trial']     or 0,
            'inactive_tenants' : tenant_stats['inactive']  or 0,
            'suspended_tenants': tenant_stats['suspended'] or 0,

            # bill stats — from single aggregate query
            'total_bills'      : bill_stats['total_bills']     or 0,
            'bills_today'      : bill_stats['bills_today']     or 0,
            'monthly_revenue'  : float(bill_stats['monthly_revenue'] or 0),
            'total_revenue'    : float(bill_stats['total_revenue']   or 0),

            # payments + users
            'total_payments'   : float(total_payments),
            'total_users'      : total_users,
        },
        'recent_tenants': recent_tenants,
    }

def get_tenant_admin_dashboard_data(tenant):
    today = timezone.now().date()
    tenant_bills = _active_bills(tenant=tenant)

    # ── QUERY 1: All bill stats in one aggregate ──────────────
    bill_stats = tenant_bills.aggregate(
        total_revenue=Sum('total_amount'),
        today_revenue=Sum('total_amount', filter=Q(created_at__date=today)),
        bills_today  =Count('id',         filter=Q(created_at__date=today)),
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
            total    =Count('id'),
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
    total_payments = _decimal(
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

    # ── Derived values (no extra queries) ────────────────────
    total_revenue  = _decimal(bill_stats['total_revenue'])
    today_revenue  = _decimal(bill_stats['today_revenue'])
    outstanding    = max(total_revenue - total_payments, Decimal('0'))

    return {
        'stats': {
            'total_revenue'    : float(total_revenue),
            'today_revenue'    : float(today_revenue),
            'bills_today'      : bill_stats['bills_today']    or 0,
            'total_workers'    : worker_stats['total']        or 0,
            'active_workers'   : worker_stats['active']       or 0,
            'total_products'   : product_stats['total']       or 0,
            'low_stock'        : product_stats['low_stock']   or 0,
            'total_customers'  : total_customers,
            'total_payments'   : float(total_payments),
            'outstanding_amount': float(outstanding),
        },
        'low_stock_products': low_stock_products,
        'recent_bills'      : recent_bills,
    }