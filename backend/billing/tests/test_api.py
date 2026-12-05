import threading
from decimal import Decimal

from django.db import close_old_connections
from django.test import TransactionTestCase
from rest_framework.test import APITestCase

from billing.models import Bill, BillItem
from core.testing import client_for, make_admin, make_customer, make_product, make_tenant, make_worker
from customers.models import Customer
from inventory.models import Product, StockMovement

B = '/api/billing/bills/'


def item(product, qty=1, unit='carton', **kw):
    return {'product': product.id, 'quantity': qty, 'unit_type': unit, **kw}


class BillCreateTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.c = client_for(self.admin)
        self.cust = make_customer(self.t)
        # 10 units/pack, 4 packs/carton, sell 100/pack -> pack 100, carton 400, single 10
        self.p = make_product(self.t, stock_quantity=10)

    def create(self, items, **kw):
        return self.c.post(B, {'customer': self.cust.id, 'items': items, **kw}, format='json')

    def test_carton_sale_updates_everything(self):
        r = self.create([item(self.p, 2)])
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual((r.data['total_amount'], r.data['status'], r.data['outstanding_amount']), ('800.00', 'confirmed', Decimal('800.00')))
        self.p.refresh_from_db(); self.cust.refresh_from_db()
        self.assertEqual((self.p.stock_quantity, self.cust.outstanding_balance), (8, Decimal('800')))
        m = StockMovement.objects.get()
        self.assertEqual((m.movement_type, m.quantity, m.reference_bill_id), ('sale', -2, r.data['id']))

    def test_pack_and_single_units_round_up_to_cartons(self):
        r = self.create([item(self.p, 5, 'pack')])            # 5 packs -> 2 cartons, 5*100
        self.assertEqual(r.data['total_amount'], '500.00')
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 8)
        r = self.create([item(self.p, 1, 'single')])          # 1 unit -> 1 carton, price 10
        self.assertEqual(r.data['total_amount'], '10.00')
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 7)

    def test_custom_unit_price(self):
        r = self.create([item(self.p, 1, unit_price='350.50')])
        self.assertEqual(r.data['total_amount'], '350.50')

    def test_insufficient_stock_rolls_back_whole_bill(self):
        other = make_product(self.t, stock_quantity=1)
        r = self.create([item(other, 1), item(self.p, 11)])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Bill.objects.count(), 0)
        self.assertEqual(BillItem.objects.count(), 0)
        self.assertEqual(StockMovement.objects.count(), 0)
        other.refresh_from_db(); self.cust.refresh_from_db()
        self.assertEqual((other.stock_quantity, self.cust.outstanding_balance), (1, 0))

    def test_same_product_on_two_lines_cannot_exceed_stock(self):
        self.assertEqual(self.create([item(self.p, 6), item(self.p, 6)]).status_code, 400)
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 10)

    def test_validation_errors(self):
        self.assertEqual(self.create([]).status_code, 400)
        self.assertEqual(self.create([item(self.p, 0)]).status_code, 400)
        self.assertEqual(self.create([item(self.p, 1, unit_price='-1')]).status_code, 400)
        self.assertEqual(self.create([{'product': 99999, 'quantity': 1}]).status_code, 400)
        self.assertEqual(self.c.post(B, {'items': [item(self.p)]}, format='json').status_code, 400)
        self.assertEqual(self.c.post(B, {'customer': 99999, 'items': [item(self.p)]}, format='json').status_code, 400)
        self.assertEqual(Bill.objects.count(), 0)

    def test_foreign_and_inactive_references_rejected(self):
        ft = make_tenant()
        self.assertEqual(self.create([item(make_product(ft))]).status_code, 400)
        self.assertEqual(self.c.post(B, {'customer': make_customer(ft).id, 'items': [item(self.p)]}, format='json').status_code, 400)
        self.p.is_active = False; self.p.save()
        self.assertEqual(self.create([item(self.p)]).status_code, 400)
        self.p.is_active = True; self.p.save()
        self.cust.is_active = False; self.cust.save()
        self.assertEqual(self.create([item(self.p)]).status_code, 400)

    def test_bills_are_immutable_via_api(self):
        b = self.create([item(self.p)]).data['id']
        self.assertEqual(self.c.delete(f'{B}{b}/').status_code, 405)
        self.assertEqual(self.c.patch(f'{B}{b}/', {'total_amount': '1'}, format='json').status_code, 405)
        self.assertEqual(self.c.put(f'{B}{b}/', {}, format='json').status_code, 405)


class BillAccessTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.cust = make_customer(self.t)
        self.p = make_product(self.t, stock_quantity=50)
        self.w1, self.w2 = make_worker(self.t), make_worker(self.t)

    def sell(self, user):
        return client_for(user).post(B, {'customer': self.cust.id, 'items': [item(self.p)]}, format='json')

    def test_worker_sees_only_own_bills_unless_permitted(self):
        self.sell(self.w1); self.sell(self.w2)
        self.assertEqual(client_for(self.w1).get(B).data['count'], 1)
        self.w1.worker_permission.can_view_all_bills = True
        self.w1.worker_permission.save()
        self.assertEqual(client_for(self.w1).get(B).data['count'], 2)
        self.assertEqual(client_for(self.admin).get(B).data['count'], 2)

    def test_worker_without_can_create_bill_is_blocked(self):
        w = make_worker(self.t, can_create_bill=False)
        self.assertEqual(client_for(w).get(B).status_code, 403)
        self.assertEqual(self.sell(w).status_code, 403)

    def test_cross_tenant_bill_invisible(self):
        ot = make_tenant()
        oa = make_admin(ot)
        oc, op = make_customer(ot), make_product(ot)
        foreign = client_for(oa).post(B, {'customer': oc.id, 'items': [item(op)]}, format='json').data['id']
        c = client_for(self.admin)
        self.assertEqual(c.get(B).data['count'], 0)
        self.assertEqual(c.get(f'{B}{foreign}/').status_code, 404)
        self.assertEqual(c.post(f'{B}{foreign}/mark_paid/').status_code, 404)

    def test_unauthenticated(self):
        from rest_framework.test import APIClient
        self.assertEqual(APIClient().get(B).status_code, 401)


class CorrectionAndPaymentTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.w = make_worker(self.t)
        self.cust = make_customer(self.t)
        self.p = make_product(self.t, stock_quantity=50)
        self.bill = client_for(self.w).post(B, {'customer': self.cust.id, 'items': [item(self.p)]}, format='json').data['id']

    def test_correction_request_only_by_creator(self):
        url = f'{B}{self.bill}/correction-request/'
        other = make_worker(self.t, can_view_all_bills=True)
        self.assertEqual(client_for(other).post(url, {'notes': 'x'}, format='json').status_code, 403)
        r = client_for(self.w).post(url, {'notes': 'wrong qty', 'correction_data': {'q': 2}}, format='json')
        self.assertEqual(r.status_code, 200, r.data)
        self.assertIn('wrong qty', Bill.objects.get(pk=self.bill).notes)

    def test_correction_request_denied_without_permission_flag(self):
        # can_request_correction=False must be honoured.
        self.w.worker_permission.can_request_correction = False
        self.w.worker_permission.save()
        r = client_for(self.w).post(f'{B}{self.bill}/correction-request/', {'notes': 'x'}, format='json')
        self.assertEqual(r.status_code, 403)

    def test_approve_only_by_tenant_admin(self):
        url = f'{B}{self.bill}/approve-correction/'
        client_for(self.w).post(f'{B}{self.bill}/correction-request/', {'notes': 'x'}, format='json')
        self.assertEqual(Bill.objects.get(pk=self.bill).status, 'pending')
        self.assertEqual(client_for(self.w).patch(url, {'approved': True}, format='json').status_code, 403)
        self.assertEqual(client_for(self.admin).patch(url, {'approved': True}, format='json').status_code, 200)
        self.assertEqual(Bill.objects.get(pk=self.bill).status, 'corrected')

    def test_reject_restores_confirmed_and_needs_a_pending_request(self):
        url = f'{B}{self.bill}/approve-correction/'
        admin = client_for(self.admin)
        self.assertEqual(admin.patch(url, {'approved': True}, format='json').status_code, 400)  # nothing pending
        client_for(self.w).post(f'{B}{self.bill}/correction-request/', {'notes': 'x'}, format='json')
        self.assertEqual(admin.patch(url, {'approved': False}, format='json').status_code, 200)
        self.assertEqual(Bill.objects.get(pk=self.bill).status, 'confirmed')

    def test_mark_paid_requires_full_payment(self):
        c = client_for(self.admin)
        self.assertEqual(c.post(f'{B}{self.bill}/mark_paid/').status_code, 400)
        client_for(self.admin).post(f'/api/customers/{self.cust.id}/payment/', {'amount': '400', 'bill_id': self.bill}, format='json')
        self.assertEqual(c.post(f'{B}{self.bill}/mark_paid/').status_code, 200)

    def test_payments_list_scoped(self):
        c = client_for(self.admin)
        c.post(f'/api/customers/{self.cust.id}/payment/', {'amount': '50', 'bill_id': self.bill}, format='json')
        r = c.get('/api/billing/payments/')
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(client_for(make_admin(make_tenant())).get('/api/billing/payments/').data['count'], 0)


class ConcurrentSalesTests(TransactionTestCase):
    """Parallel sales against scarce stock must never oversell or corrupt balances."""

    def test_no_oversell_under_parallel_requests(self):
        t = make_tenant()
        admin = make_admin(t)
        cust = make_customer(t)
        p = make_product(t, stock_quantity=5)
        results = []

        def buy():
            try:
                r = client_for(admin).post(B, {'customer': cust.id, 'items': [item(p)]}, format='json')
                results.append(r.status_code)
            finally:
                close_old_connections()

        threads = [threading.Thread(target=buy) for _ in range(12)]
        [th.start() for th in threads]
        [th.join() for th in threads]

        p.refresh_from_db(); cust = Customer.objects.get(pk=cust.pk)
        self.assertEqual(sorted(results).count(201), 5, results)
        self.assertEqual(p.stock_quantity, 0)
        self.assertEqual(Bill.objects.filter(tenant=t).count(), 5)
        self.assertEqual(cust.outstanding_balance, Decimal('2000'))
        self.assertEqual(StockMovement.objects.filter(tenant=t, movement_type='sale').count(), 5)
        self.assertTrue(all(c in (201, 400) for c in results), results)
