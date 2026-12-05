"""Factories shared by the test suites."""
import itertools

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from accounts.models import Tenant
from accounts.models.tenant import Permission

User = get_user_model()
PASSWORD = 'StrongPass123!'
_n = itertools.count(1)


def make_tenant(name=None, **kw):
    name = name or f'Tenant {next(_n)}'
    return Tenant.objects.create(name=name, slug=name.lower().replace(' ', '-'), **kw)


def make_super():
    i = next(_n)
    return User.objects.create_user(
        username=f'super{i}', email=f'super{i}@x.test', password=PASSWORD,
        role='super_admin', is_staff=True, is_superuser=True)


def make_admin(tenant):
    i = next(_n)
    return User.objects.create_user(
        username=f'admin{i}', email=f'admin{i}@x.test', password=PASSWORD,
        role='tenant_admin', tenant=tenant, is_tenant_admin=True)


def make_worker(tenant, **perms):
    """Worker; keyword args override WorkerPermission flags (e.g. can_view_stock=True)."""
    i = next(_n)
    w = User.objects.create_user(
        username=f'worker{i}', email=f'worker{i}@x.test', password=PASSWORD,
        role='user', tenant=tenant, phone_number='0300000000')
    if perms:
        for k, v in perms.items():
            setattr(w.worker_permission, k, v)
        w.worker_permission.save()
    return w


def client_for(user):
    c = APIClient()
    c.force_authenticate(user)
    return c


def make_permission(code='can_view_reports', **kw):
    return Permission.objects.get_or_create(code=code, defaults={'name': code, **kw})[0]


def make_product(tenant, **kw):
    from inventory.models import Product
    d = dict(name=f'Prod {next(_n)}', unit_type='pack', units_per_pack=10, packs_per_carton=4,
             buy_price='80.00', sell_price='100.00', stock_quantity=10, low_stock_threshold=2)
    return Product.objects.create(tenant=tenant, **{**d, **kw})


def make_customer(tenant, **kw):
    from customers.models import Customer
    d = dict(name=f'Cust {next(_n)}', phone=f'03{next(_n):09d}')
    return Customer.objects.create(tenant=tenant, **{**d, **kw})
