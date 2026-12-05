from decimal import Decimal

from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from billing.models import Bill, Payment
from customers.models import Customer
from core.testing import client_for, make_admin, make_customer, make_product, make_tenant, make_worker

C = '/api/customers/'


class CustomerApiTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.c = client_for(self.admin)

    def test_create_and_outstanding_is_read_only(self):
        r = self.c.post(C, {'name': 'Ali', 'phone': '0300111', 'credit_limit': '5000', 'outstanding_balance': '999'}, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual((r.data['outstanding_balance'], r.data['available_credit'], r.data['tenant']), ('0.00', Decimal('5000.00'), self.t.id))

    def test_phone_unique_per_tenant_not_globally(self):
        self.assertEqual(self.c.post(C, {'name': 'A', 'phone': '0300999'}, format='json').status_code, 201)
        self.assertEqual(self.c.post(C, {'name': 'B', 'phone': '0300999'}, format='json').status_code, 400)
        other_admin = make_admin(make_tenant())
        self.assertEqual(client_for(other_admin).post(C, {'name': 'C', 'phone': '0300999'}, format='json').status_code, 201)

    def test_credit_limit_must_not_be_negative(self):
        self.assertEqual(self.c.post(C, {'name': 'A', 'phone': '1', 'credit_limit': '-1'}, format='json').status_code, 400)

    def test_delete_not_allowed(self):
        cu = make_customer(self.t)
        self.assertEqual(self.c.delete(f'{C}{cu.id}/').status_code, 405)

    def test_worker_permissions(self):
        cu = make_customer(self.t)
        biller = client_for(make_worker(self.t))                         # can_create_bill (default) -> read
        manager = client_for(make_worker(self.t, can_manage_customers=True))
        blocked = client_for(make_worker(self.t, can_create_bill=False))
        self.assertEqual(biller.get(C).status_code, 200)
        self.assertEqual(biller.post(C, {'name': 'x', 'phone': '77'}, format='json').status_code, 403)
        self.assertEqual(manager.post(C, {'name': 'x', 'phone': '77'}, format='json').status_code, 201)
        self.assertEqual(blocked.get(C).status_code, 403)
        self.assertEqual(biller.patch(f'{C}{cu.id}/', {'name': 'z'}, format='json').status_code, 403)

    def test_isolation(self):
        mine = make_customer(self.t)
        theirs = make_customer(make_tenant())
        self.assertEqual([x['id'] for x in self.c.get(C).data['results']], [mine.id])
        for url in (f'{C}{theirs.id}/', f'{C}{theirs.id}/ledger/'):
            self.assertEqual(self.c.get(url).status_code, 404)
        self.assertEqual(self.c.post(f'{C}{theirs.id}/payment/', {'amount': 5}, format='json').status_code, 404)

    def test_search_param_does_not_crash(self):
        make_customer(self.t, name='Zubair')
        self.assertEqual(self.c.get(C + '?search=Zub').status_code, 200)


class PaymentTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.c = client_for(self.admin)
        self.cust = make_customer(self.t)
        self.product = make_product(self.t, stock_quantity=100)

    def bill(self, qty=1):
        r = self.c.post('/api/billing/bills/', {'customer': self.cust.id, 'items': [
            {'product': self.product.id, 'quantity': qty, 'unit_type': 'carton'}]}, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        return r.data['id']

    def pay(self, **body):
        return self.c.post(f'{C}{self.cust.id}/payment/', body, format='json')

    def test_payment_against_specific_bill(self):
        b = self.bill(1)                                  # 400.00
        r = self.pay(amount='150', bill_id=b)
        self.assertEqual(r.status_code, 200, r.data)
        bill = Bill.objects.get(pk=b)
        self.cust.refresh_from_db()
        self.assertEqual((bill.paid_amount, self.cust.outstanding_balance), (Decimal('150'), Decimal('250')))
        self.assertEqual(Payment.objects.count(), 1)

    def test_overpay_specific_bill_rejected_atomically(self):
        b = self.bill(1)
        self.assertEqual(self.pay(amount='401', bill_id=b).status_code, 400)
        self.assertEqual(Payment.objects.count(), 0)

    def test_general_payment_is_fifo_across_bills(self):
        b1, b2 = self.bill(1), self.bill(1)               # 400 each
        self.assertEqual(self.pay(amount='500').status_code, 200)
        self.assertEqual(Bill.objects.get(pk=b1).paid_amount, Decimal('400'))
        self.assertEqual(Bill.objects.get(pk=b2).paid_amount, Decimal('100'))
        self.cust.refresh_from_db()
        self.assertEqual(self.cust.outstanding_balance, Decimal('300'))

    def test_overpay_general_rolls_back_everything(self):
        self.bill(1)
        self.assertEqual(self.pay(amount='500').status_code, 400)
        self.assertEqual(Payment.objects.count(), 0)
        self.cust.refresh_from_db()
        self.assertEqual(self.cust.outstanding_balance, Decimal('400'))

    def test_invalid_amounts(self):
        self.bill(1)
        for amt in (None, 0, -5, 'abc', ''):
            self.assertEqual(self.pay(amount=amt).status_code, 400, amt)

    def test_ledger(self):
        b = self.bill(1)
        self.pay(amount='100', bill_id=b)
        r = self.c.get(f'{C}{self.cust.id}/ledger/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([e['type'] for e in r.data['ledger']], ['bill', 'payment'])
        self.assertEqual(r.data['ledger'][1]['amount'], -100.0)


class PaginationStabilityTests(APITestCase):
    """Walking every page must return each row exactly once (the frontend fetches all pages)."""

    def test_customer_pages_have_no_duplicates_or_gaps(self):
        t = make_tenant()
        c = client_for(make_admin(t))
        same_name = [make_customer(t, name='Same Name') for _ in range(130)]
        seen = []
        for page in (1, 2):
            r = c.get(f'{C}?page_size=100&page={page}')
            self.assertEqual(r.status_code, 200)
            seen += [x['id'] for x in r.data['results']]
        self.assertEqual(sorted(seen), sorted(x.id for x in same_name))
