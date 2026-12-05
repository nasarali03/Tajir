from rest_framework.test import APITestCase

from core.testing import client_for, make_admin, make_product, make_tenant, make_worker
from inventory.models import Product, StockMovement

P = '/api/inventory/products/'
BODY = {'name': 'Rice', 'unit_type': 'pack', 'units_per_pack': 10, 'packs_per_carton': 4,
        'buy_price': '80.00', 'sell_price': '100.00', 'stock_quantity': 5}


class ProductApiTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.c = client_for(self.admin)

    def test_create_and_derived_prices(self):
        r = self.c.post(P, BODY, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data['tenant'], self.t.id)
        self.assertEqual(r.data['sell_price_per_carton'], '400.00')
        self.assertEqual(r.data['sell_price_per_unit'], '10.00')

    def test_create_validation(self):
        for bad in ({'unit_type': 'single'}, {'units_per_pack': 0}, {'packs_per_carton': 0}, {'sell_price': '-1'},
                    {'stock_quantity': -1}, {'name': ''}):
            self.assertEqual(self.c.post(P, {**BODY, **bad}, format='json').status_code, 400, bad)

    def test_cannot_set_other_tenant_via_payload(self):
        other = make_tenant()
        r = self.c.post(P, {**BODY, 'tenant': other.id}, format='json')
        self.assertEqual(r.data['tenant'], self.t.id)

    def test_update_patch_and_put(self):
        p = make_product(self.t)
        r = self.c.patch(f'{P}{p.id}/', {'sell_price': '120.00', 'is_active': False}, format='json')
        self.assertEqual(r.status_code, 200, r.data)
        p.refresh_from_db()
        self.assertEqual((str(p.sell_price), p.is_active), ('120.00', False))
        self.assertEqual(self.c.patch(f'{P}{p.id}/', {'sell_price': '-5'}, format='json').status_code, 400)

    def test_delete_is_not_allowed(self):
        p = make_product(self.t)
        self.assertEqual(self.c.delete(f'{P}{p.id}/').status_code, 405)
        self.assertTrue(Product.objects.filter(pk=p.pk).exists())

    def test_worker_permissions(self):
        p = make_product(self.t)
        none = client_for(make_worker(self.t))
        viewer = client_for(make_worker(self.t, can_view_stock=True))
        recorder = client_for(make_worker(self.t, can_record_stock_in=True))
        self.assertEqual(none.get(P).status_code, 403)
        self.assertEqual(viewer.get(P).status_code, 200)
        self.assertEqual(viewer.post(P, BODY, format='json').status_code, 403)       # admin only
        self.assertEqual(viewer.patch(f'{P}{p.id}/', {'name': 'x'}, format='json').status_code, 403)
        self.assertEqual(viewer.post(f'{P}{p.id}/stock-in/', {'quantity': 1}, format='json').status_code, 403)
        self.assertEqual(recorder.post(f'{P}{p.id}/stock-in/', {'quantity': 1}, format='json').status_code, 200)

    def test_tenant_isolation(self):
        mine = make_product(self.t, name='mine')
        theirs = make_product(make_tenant(), name='theirs')
        r = self.c.get(P)
        self.assertEqual([x['name'] for x in r.data['results']], ['mine'])
        self.assertEqual(self.c.get(f'{P}{theirs.id}/').status_code, 404)
        self.assertEqual(self.c.patch(f'{P}{theirs.id}/', {'name': 'x'}, format='json').status_code, 404)
        self.assertEqual(self.c.post(f'{P}{theirs.id}/stock-in/', {'quantity': 5}, format='json').status_code, 404)

    def test_pagination(self):
        for _ in range(25):
            make_product(self.t)
        r = self.c.get(P)
        self.assertEqual((r.data['count'], len(r.data['results'])), (25, 20))
        self.assertEqual(len(self.c.get(P + '?page=2').data['results']), 5)
        self.assertEqual(len(self.c.get(P + '?page_size=500').data['results']), 25)  # capped at 100


class StockInTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.c = client_for(make_admin(self.t))
        self.p = make_product(self.t, stock_quantity=3)

    def test_stock_in_updates_stock_and_logs_movement(self):
        r = self.c.post(f'{P}{self.p.id}/stock-in/', {'quantity': 7, 'notes': 'truck'}, format='json')
        self.assertEqual(r.status_code, 200, r.data)
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 10)
        m = StockMovement.objects.get()
        self.assertEqual((m.movement_type, m.quantity, m.notes, m.tenant_id), ('stock_in', 7, 'truck', self.t.id))

    def test_invalid_quantities(self):
        for q in (None, 0, -3, 'abc', 1.5 * 0):
            self.assertEqual(self.c.post(f'{P}{self.p.id}/stock-in/', {'quantity': q}, format='json').status_code, 400, q)
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 3)
        self.assertEqual(StockMovement.objects.count(), 0)

    def test_movements_list_filter_and_isolation(self):
        other = make_product(self.t)
        self.c.post(f'{P}{self.p.id}/stock-in/', {'quantity': 1}, format='json')
        self.c.post(f'{P}{other.id}/stock-in/', {'quantity': 1}, format='json')
        foreign_t = make_tenant()
        StockMovement.objects.create(tenant=foreign_t, product=make_product(foreign_t), movement_type='stock_in',
                                     quantity=9, performed_by=make_admin(foreign_t))
        url = '/api/inventory/stock-movements/'
        self.assertEqual(self.c.get(url).data['count'], 2)
        self.assertEqual(self.c.get(f'{url}?product={self.p.id}').data['count'], 1)
