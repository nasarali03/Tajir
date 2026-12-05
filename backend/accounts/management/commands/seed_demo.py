"""Create demo/load-test data. Idempotent per tenant slug. Never run against production."""
import random

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Tenant, User
from billing.models import Bill, BillItem
from customers.models import Customer
from inventory.models import Product

PASSWORD = 'Passw0rd!demo'


class Command(BaseCommand):
    help = 'Seed a super admin plus N tenants (admin, workers, products, customers, bills).'

    def add_arguments(self, p):
        p.add_argument('--tenants', type=int, default=1)
        p.add_argument('--start', type=int, default=1, help='index of first tenant (demo-<start>)')
        p.add_argument('--workers', type=int, default=3)
        p.add_argument('--products', type=int, default=30)
        p.add_argument('--customers', type=int, default=30)
        p.add_argument('--bills', type=int, default=20)

    @transaction.atomic
    def handle(self, *a, **o):
        if not User.objects.filter(email='super@demo.test').exists():
            User.objects.create_user(username='demosuper', email='super@demo.test', password=PASSWORD,
                                     role='super_admin', is_staff=True, is_superuser=True)
        rng = random.Random(42)
        for i in range(o['start'], o['start'] + o['tenants']):
            slug = f'demo-{i}'
            t, new = Tenant.objects.get_or_create(slug=slug, defaults={'name': f'Demo Traders {i}'})
            if not new:
                continue
            User.objects.create_user(username=f'owner{i}', email=f'owner{i}@demo.test', password=PASSWORD,
                                     role='tenant_admin', tenant=t, is_tenant_admin=True, first_name='Owner', last_name=str(i))
            workers = [User.objects.create_user(username=f'worker{i}_{j}', email=f'worker{i}_{j}@demo.test', password=PASSWORD,
                                                role='user', tenant=t, first_name='Worker', last_name=str(j), phone_number='0300')
                       for j in range(1, o['workers'] + 1)]
            for w in workers:  # demo workers can do everything the worker UI offers
                wp = w.worker_permission
                wp.can_view_stock = wp.can_record_stock_in = wp.can_manage_customers = True
                wp.save()
            prods = Product.objects.bulk_create([Product(
                tenant=t, name=f'Product {i}-{n}', category=rng.choice(['Rice', 'Oil', 'Tea', 'Sugar']),
                units_per_pack=10, packs_per_carton=4, buy_price=80, sell_price=100,
                stock_quantity=rng.randint(50, 500), low_stock_threshold=10) for n in range(o['products'])])
            custs = Customer.objects.bulk_create([Customer(
                tenant=t, name=f'Customer {i}-{n}', phone=f'03{i:03d}{n:07d}', area=rng.choice(['Saddar', 'Gulberg', 'Clifton']),
                credit_limit=50000) for n in range(o['customers'])])
            for _ in range(o['bills']):
                c, p, w = rng.choice(custs), rng.choice(prods), rng.choice(workers)
                qty = rng.randint(1, 3)
                total = qty * 400
                b = Bill.objects.create(tenant=t, customer=c, created_by=w, status='confirmed', total_amount=total)
                BillItem.objects.create(bill=b, product=p, quantity=qty, unit_type='carton', unit_price=400, total_price=total)
                Customer.objects.filter(pk=c.pk).update(outstanding_balance=c.outstanding_balance + total)
                c.outstanding_balance += total
        self.stdout.write(self.style.SUCCESS(f'Seeded. Password for all demo users: {PASSWORD}'))
