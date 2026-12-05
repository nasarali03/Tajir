from rest_framework.test import APIClient, APITestCase

from accounts.models import Tenant, User, WorkerPermission
from accounts.models.tenant import TenantPermission
from core.testing import PASSWORD, client_for, make_admin, make_permission, make_super, make_tenant, make_worker

A = '/api/accounts'


class TenantManagementTests(APITestCase):
    def setUp(self):
        self.super = make_super()
        self.c = client_for(self.super)
        self.p1, self.p2 = make_permission('can_view_reports'), make_permission('can_manage_customers')
        self.payload = {
            'tenant_name': 'Acme Traders', 'tenant_slug': 'acme-traders', 'tenant_description': 'd',
            'admin_email': 'owner@acme.test', 'admin_first_name': 'O', 'admin_last_name': 'W',
            'admin_password': 'Passw0rd!x', 'admin_phone_number': '0300', 'permission_codes': ['can_view_reports'],
        }

    def create(self, **kw):
        return self.c.post(f'{A}/tenants/create/', {**self.payload, **kw}, format='json')

    def test_create_tenant_with_admin_and_permissions(self):
        r = self.create()
        self.assertEqual(r.status_code, 201, r.data)
        t = Tenant.objects.get(slug='acme-traders')
        admin = User.objects.get(email='owner@acme.test')
        self.assertEqual((admin.role, admin.tenant_id, admin.is_tenant_admin), ('tenant_admin', t.id, True))
        self.assertEqual([p['code'] for p in r.data['permissions_assigned']], ['can_view_reports'])
        # new admin can log in
        self.assertEqual(APIClient().post(f'{A}/login/', {'email': 'owner@acme.test', 'password': 'Passw0rd!x'}, format='json').status_code, 200)

    def test_create_tenant_validation_and_atomicity(self):
        self.assertEqual(self.create().status_code, 201)
        self.assertEqual(self.create().status_code, 400)  # dup name/slug/email
        self.assertEqual(self.create(tenant_name='B', tenant_slug='b', admin_email='bad').status_code, 400)
        self.assertEqual(self.create(tenant_name='C', tenant_slug='c', admin_email='c@x.test', admin_password='short').status_code, 400)
        self.assertEqual(Tenant.objects.count(), 1)

    def test_only_super_admin_can_manage_tenants(self):
        t = make_tenant()
        for user in (make_admin(t), make_worker(t)):
            c = client_for(user)
            self.assertEqual(c.get(f'{A}/tenants/').status_code, 403)
            self.assertEqual(c.post(f'{A}/tenants/create/', self.payload, format='json').status_code, 403)
            self.assertEqual(c.patch(f'{A}/tenants/{t.id}/deactivate/').status_code, 403)
            self.assertEqual(c.get(f'{A}/permissions/').status_code, 403)
        self.assertEqual(APIClient().get(f'{A}/tenants/').status_code, 401)

    def test_list_detail_update_deactivate(self):
        t = make_tenant('Zed')
        r = self.c.get(f'{A}/tenants/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.c.get(f'{A}/tenants/{t.id}/').data['name'], 'Zed')
        self.assertEqual(self.c.get(f'{A}/tenants/999999/').status_code, 404)
        r = self.c.patch(f'{A}/tenants/{t.id}/update/', {'description': 'new', 'slug': 'hacked'}, format='json')
        self.assertEqual(r.status_code, 200)
        t.refresh_from_db()
        self.assertEqual((t.description, t.slug), ('new', 'zed'))  # slug read-only
        self.assertEqual(self.c.patch(f'{A}/tenants/{t.id}/deactivate/').status_code, 200)
        t.refresh_from_db()
        self.assertFalse(t.is_active)

    def test_permissions_sync_grant_and_revoke(self):
        t = make_tenant()
        up = lambda codes: self.c.patch(f'{A}/tenants/{t.id}/permissions/update/', {'permission_codes': codes}, format='json')
        self.assertEqual(len(up(['can_view_reports', 'can_manage_customers']).data['permissions_assigned']), 2)
        self.assertEqual([p['code'] for p in up(['can_manage_customers']).data['permissions_assigned']], ['can_manage_customers'])
        self.assertEqual(TenantPermission.objects.filter(tenant=t).count(), 2)  # revoked row kept for audit
        self.assertEqual(up([]).data['permissions_assigned'], [])
        self.assertEqual(up('nope').status_code, 400)

    def test_permission_catalogue(self):
        r = self.c.get(f'{A}/permissions/')
        self.assertEqual(r.status_code, 200)
        codes = [p['code'] for p in (r.data if isinstance(r.data, list) else r.data.get('results', r.data))]
        self.assertIn('can_view_reports', codes)

    def test_update_admin_email(self):
        t = make_tenant()
        a = make_admin(t)
        other = make_admin(make_tenant())
        url = f'{A}/tenants/{t.id}/admin-email/update/'
        self.assertEqual(self.c.patch(url, {'admin_email': 'new@x.test'}, format='json').status_code, 200)
        a.refresh_from_db()
        self.assertEqual(a.email, 'new@x.test')
        self.assertEqual(self.c.patch(url, {'admin_email': other.email}, format='json').status_code, 400)
        self.assertEqual(self.c.patch(url, {'admin_email': 'bad'}, format='json').status_code, 400)
        self.assertEqual(client_for(a).patch(url, {'admin_email': 'x@x.test'}, format='json').status_code, 403)


class WorkerManagementTests(APITestCase):
    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.c = client_for(self.admin)
        self.payload = {'email': 'w@x.test', 'username': 'wuser', 'password': 'Passw0rd!x', 'first_name': 'W',
                        'last_name': 'K', 'phone_number': '0311', 'role': 'user'}

    def test_create_worker_defaults(self):
        r = self.c.post(f'{A}/users/create/', self.payload, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        w = User.objects.get(username='wuser')
        self.assertEqual((w.role, w.tenant_id), ('user', self.t.id))
        self.assertTrue(w.worker_permission.can_create_bill)
        self.assertFalse(w.worker_permission.can_view_reports)
        self.assertNotIn('password', r.data['user'])

    def test_role_from_client_cannot_escalate(self):
        # 'manager' (sent by the UI) is accepted but stored as a plain worker; admin roles are rejected.
        self.assertEqual(self.c.post(f'{A}/users/create/', {**self.payload, 'role': 'manager'}, format='json').status_code, 201)
        self.assertEqual(User.objects.get(username='wuser').role, 'user')
        r = self.c.post(f'{A}/users/create/', {**self.payload, 'email': 'z@x.test', 'username': 'z', 'role': 'super_admin'}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_username_optional_and_dupes_rejected(self):
        body = {k: v for k, v in self.payload.items() if k != 'username'}
        self.assertEqual(self.c.post(f'{A}/users/create/', body, format='json').status_code, 201)
        second = {**self.payload, 'email': 'w2@x.test'}
        self.assertEqual(self.c.post(f'{A}/users/create/', second, format='json').status_code, 201)
        self.assertEqual(self.c.post(f'{A}/users/create/', second, format='json').status_code, 400)
        self.assertEqual(self.c.post(f'{A}/users/create/', {**self.payload, 'email': 'q@x.test', 'username': 'u2', 'password': '123'}, format='json').status_code, 400)

    def test_workers_cannot_manage_users(self):
        c = client_for(make_worker(self.t))
        self.assertEqual(c.post(f'{A}/users/create/', self.payload, format='json').status_code, 403)
        self.assertEqual(c.get(f'{A}/users/').status_code, 403)

    def test_list_only_own_tenant(self):
        mine = make_worker(self.t)
        theirs = make_worker(make_tenant())
        r = self.c.get(f'{A}/users/')
        ids = [u['id'] for u in r.data['users']]
        self.assertIn(mine.id, ids)
        self.assertNotIn(theirs.id, ids)

    def test_update_and_deactivate(self):
        w = make_worker(self.t)
        r = self.c.patch(f'{A}/users/{w.id}/update/', {'first_name': 'New', 'phone': '0399'}, format='json')
        self.assertEqual(r.status_code, 200, r.data)
        w.refresh_from_db()
        self.assertEqual((w.first_name, w.phone_number), ('New', '0399'))
        self.assertEqual(self.c.delete(f'{A}/users/{w.id}/delete/').status_code, 200)
        w.refresh_from_db()
        self.assertFalse(w.is_active)
        self.assertTrue(User.objects.filter(pk=w.pk).exists())  # soft delete
        self.assertEqual(self.c.delete(f'{A}/users/{self.admin.id}/delete/').status_code, 400)
        self.assertEqual(self.c.patch(f'{A}/users/{self.admin.id}/update/', {'is_active': False}, format='json').status_code, 400)

    def test_cross_tenant_access_is_404(self):
        foreign = make_worker(make_tenant())
        self.assertEqual(self.c.patch(f'{A}/users/{foreign.id}/update/', {'first_name': 'x'}, format='json').status_code, 404)
        self.assertEqual(self.c.delete(f'{A}/users/{foreign.id}/delete/').status_code, 404)
        self.assertEqual(self.c.get(f'{A}/users/{foreign.id}/permissions/').status_code, 404)
        self.assertEqual(self.c.patch(f'{A}/users/{foreign.id}/permissions/update/', {'can_view_reports': True}, format='json').status_code, 404)

    def test_worker_permissions_get_and_update(self):
        w = make_worker(self.t)
        r = self.c.get(f'{A}/users/{w.id}/permissions/')
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.data['can_view_stock'])
        r = self.c.patch(f'{A}/users/{w.id}/permissions/update/', {'can_view_stock': True, 'can_create_bill': False}, format='json')
        self.assertEqual(r.status_code, 200)
        wp = WorkerPermission.objects.get(user=w)
        self.assertEqual((wp.can_view_stock, wp.can_create_bill, wp.can_view_reports), (True, False, False))
        self.assertEqual(self.c.get(f'{A}/users/{self.admin.id}/permissions/').status_code, 400)  # admins have none
