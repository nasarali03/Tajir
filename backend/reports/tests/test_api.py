from decimal import Decimal

from rest_framework.test import APIClient, APITestCase

from core.testing import client_for, make_admin, make_customer, make_product, make_super, make_tenant, make_worker

R = '/api/reports/reports'
ENDPOINTS = ['dashboard', 'daily', 'weekly', 'monthly', 'workers', 'stock', 'outstanding',
             'sales_summary', 'inventory_report']


class ReportsTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.c = client_for(self.admin)
        self.cust = make_customer(self.t)
        self.p = make_product(self.t, stock_quantity=10, low_stock_threshold=2)
        self.low = make_product(self.t, stock_quantity=1, low_stock_threshold=2)
        self.c.post('/api/billing/bills/', {'customer': self.cust.id, 'items': [
            {'product': self.p.id, 'quantity': 2, 'unit_type': 'carton'}]}, format='json')
        self.c.post(f'/api/customers/{self.cust.id}/payment/', {'amount': '300'}, format='json')

    def test_every_report_endpoint_returns_200(self):
        for e in ENDPOINTS:
            r = self.c.get(f'{R}/{e}/')
            self.assertEqual(r.status_code, 200, f'{e}: {r.content[:200]}')

    def test_dashboard_numbers(self):
        d = self.c.get(f'{R}/dashboard/').data
        self.assertEqual(d['products'], {'total': 2, 'low_stock': 1})
        self.assertEqual(d['billing']['total_sales'], Decimal('800'))
        self.assertEqual(d['billing']['total_payments'], Decimal('300'))
        self.assertEqual(d['billing']['outstanding_amount'], Decimal('500'))

    def test_daily_uses_today_and_includes_payments(self):
        d = self.c.get(f'{R}/daily/').data
        self.assertEqual((d['sales']['total'], d['sales']['count'], d['payments']['total']), (Decimal('800'), 1, Decimal('300')))

    def test_monthly_has_12_ordered_months_with_current_sales(self):
        m = self.c.get(f'{R}/monthly/').data['monthly']
        self.assertEqual(len(m), 12)
        self.assertEqual([x['month'] for x in m], sorted(x['month'] for x in m))
        self.assertEqual(len({x['month'] for x in m}), 12)
        self.assertEqual(m[-1]['sales'], Decimal('800'))

    def test_stock_report_flags_low_stock(self):
        rows = {r['id']: r for r in self.c.get(f'{R}/stock/').data['products']}
        self.assertEqual(rows[self.low.id]['status'], 'low_stock')
        self.assertEqual(rows[self.p.id]['status'], 'normal')

    def test_outstanding_report(self):
        r = self.c.get(f'{R}/outstanding/').data['customers']
        self.assertEqual((len(r), r[0]['outstanding_balance']), (1, '500.00'))

    def test_reports_are_tenant_scoped(self):
        other = client_for(make_admin(make_tenant()))
        self.assertEqual(other.get(f'{R}/dashboard/').data['billing']['total_sales'], 0)
        self.assertEqual(other.get(f'{R}/workers/').data['workers'], [])
        self.assertEqual(other.get(f'{R}/stock/').data['products'], [])

    def test_worker_needs_can_view_reports(self):
        self.assertEqual(client_for(make_worker(self.t)).get(f'{R}/daily/').status_code, 403)
        self.assertEqual(client_for(make_worker(self.t, can_view_reports=True)).get(f'{R}/daily/').status_code, 200)
        self.assertEqual(APIClient().get(f'{R}/daily/').status_code, 401)


class DashboardTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.super = make_super()

    def test_super_admin_dashboard(self):
        r = client_for(self.super).get('/api/dashboard/super-admin/')
        self.assertEqual(r.status_code, 200, r.content[:300])
        self.assertIn('stats', r.data)

    def test_tenant_admin_dashboard(self):
        r = client_for(self.admin).get('/api/dashboard/tenant-admin/')
        self.assertEqual(r.status_code, 200, r.content[:300])

    def test_dashboards_are_role_gated(self):
        w = client_for(make_worker(self.t))
        self.assertEqual(w.get('/api/dashboard/super-admin/').status_code, 403)
        self.assertEqual(w.get('/api/dashboard/tenant-admin/').status_code, 403)
        self.assertEqual(client_for(self.admin).get('/api/dashboard/super-admin/').status_code, 403)
        self.assertEqual(client_for(self.super).get('/api/dashboard/tenant-admin/').status_code, 403)
        self.assertEqual(APIClient().get('/api/dashboard/super-admin/').status_code, 401)

    def test_tenant_dashboard_reflects_activity(self):
        c = client_for(self.admin)
        cust, p = make_customer(self.t), make_product(self.t, stock_quantity=5)
        c.post('/api/billing/bills/', {'customer': cust.id, 'items': [{'product': p.id, 'quantity': 1, 'unit_type': 'carton'}]}, format='json')
        r = c.get('/api/dashboard/tenant-admin/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('400', str(r.data))


class PeriodReportTests(APITestCase):
    def setUp(self):
        t = make_tenant()
        self.c = client_for(make_admin(t))
        cust, self.p = make_customer(t), make_product(t, stock_quantity=20)
        self.c.post('/api/billing/bills/', {'customer': cust.id, 'items': [
            {'product': self.p.id, 'quantity': 3, 'unit_type': 'carton'}]}, format='json')

    def test_sales_summary_groups_by_day_for_period(self):
        for period in ('day', 'week', 'month', 'year', 'garbage'):
            d = self.c.get(f'{R}/sales_summary/?period={period}').data
            self.assertEqual(len(d['data']), 1, period)
            self.assertEqual((d['data'][0]['total_sales'], d['data'][0]['bill_count']), (Decimal('1200'), 1))

    def test_top_products_and_workers(self):
        top = self.c.get(f'{R}/top-products/?period=week').data['products']
        self.assertEqual((top[0]['product__name'], top[0]['units'], top[0]['revenue']), (self.p.name, 3, Decimal('1200')))
        self.assertEqual(self.c.get(f'{R}/workers/?period=day').data['workers'][0]['bill_count'], 1)

    def test_cancelled_bills_are_excluded(self):
        from billing.models import Bill
        Bill.objects.update(status='cancelled')
        self.assertEqual(self.c.get(f'{R}/sales_summary/?period=week').data['data'], [])
        self.assertEqual(self.c.get(f'{R}/top-products/').data['products'], [])


class TenantDashboardWorkerPerformanceTests(APITestCase):
    def test_worker_performance_today(self):
        t = make_tenant()
        admin, w1, w2 = make_admin(t), make_worker(t), make_worker(t)
        cust, p = make_customer(t), make_product(t, stock_quantity=20)
        client_for(w1).post('/api/billing/bills/', {'customer': cust.id, 'items': [
            {'product': p.id, 'quantity': 1, 'unit_type': 'carton'}]}, format='json')
        perf = {x['id']: x for x in client_for(admin).get('/api/dashboard/tenant-admin/').data['worker_performance']}
        self.assertEqual((perf[w1.id]['bills'], perf[w1.id]['revenue']), (1, 400.0))
        self.assertEqual((perf[w2.id]['bills'], perf[w2.id]['last_sale']), (0, None))
