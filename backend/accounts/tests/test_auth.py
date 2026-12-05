from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from accounts.models import PasswordResetToken, User
from core.testing import PASSWORD, client_for, make_admin, make_super, make_tenant, make_worker


class LoginTests(APITestCase):
    def setUp(self):
        self.tenant = make_tenant()
        self.admin = make_admin(self.tenant)
        self.worker = make_worker(self.tenant)
        self.super = make_super()

    def login(self, email, password=PASSWORD):
        return APIClient().post('/api/accounts/login/', {'email': email, 'password': password}, format='json')

    def test_login_all_roles(self):
        for user, role in [(self.admin, 'tenant_admin'), (self.worker, 'user'), (self.super, 'super_admin')]:
            r = self.login(user.email)
            self.assertEqual(r.status_code, 200, r.data)
            self.assertEqual(r.data['user']['role'], role)
            self.assertIn('access', r.data)
            self.assertIn('refresh', r.data)

    def test_email_is_case_insensitive(self):
        self.assertEqual(self.login(self.admin.email.upper()).status_code, 200)

    def test_wrong_password_and_unknown_user_same_error(self):
        a = self.login(self.admin.email, 'nope')
        b = self.login('ghost@x.test')
        self.assertEqual(a.status_code, 400)
        self.assertEqual(a.data, b.data)
        self.assertIn('detail', a.data)  # frontend reads `detail`

    def test_inactive_user_cannot_login(self):
        self.worker.is_active = False
        self.worker.save()
        self.assertEqual(self.login(self.worker.email).status_code, 400)

    def test_django_admin_role_cannot_use_app(self):
        u = User.objects.create_user(username='dj', email='dj@x.test', password=PASSWORD, role='django_admin', is_staff=True)
        self.assertEqual(self.login(u.email).status_code, 400)

    def test_missing_fields(self):
        self.assertEqual(APIClient().post('/api/accounts/login/', {}, format='json').status_code, 400)


class TokenTests(APITestCase):
    def setUp(self):
        self.admin = make_admin(make_tenant())

    def tokens(self):
        return APIClient().post('/api/accounts/login/', {'email': self.admin.email, 'password': PASSWORD}, format='json').data

    def test_access_token_works_and_garbage_does_not(self):
        t = self.tokens()
        c = APIClient()
        c.credentials(HTTP_AUTHORIZATION=f'Bearer {t["access"]}')
        self.assertEqual(c.get('/api/accounts/profile/').status_code, 200)
        c.credentials(HTTP_AUTHORIZATION='Bearer garbage')
        self.assertEqual(c.get('/api/accounts/profile/').status_code, 401)
        self.assertEqual(APIClient().get('/api/accounts/profile/').status_code, 401)

    def test_refresh_rotates(self):
        t = self.tokens()
        r = APIClient().post('/api/accounts/refresh/', {'refresh': t['refresh']}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertIn('access', r.data)

    def test_logout_blacklists_refresh_token(self):
        t = self.tokens()
        c = APIClient()
        c.credentials(HTTP_AUTHORIZATION=f'Bearer {t["access"]}')
        self.assertEqual(c.post('/api/accounts/logout/', {'refresh': t['refresh']}, format='json').status_code, 200)
        r = APIClient().post('/api/accounts/refresh/', {'refresh': t['refresh']}, format='json')
        self.assertEqual(r.status_code, 401)

    def test_logout_requires_refresh_token(self):
        self.assertEqual(client_for(self.admin).post('/api/accounts/logout/', {}, format='json').status_code, 400)


class ProfileTests(APITestCase):
    def test_profile_shape_for_worker(self):
        t = make_tenant('Shop A')
        w = make_worker(t, can_view_stock=True)
        r = client_for(w).get('/api/accounts/profile/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['role'], 'user')
        self.assertEqual(r.data['tenant']['name'], 'Shop A')
        self.assertTrue(r.data['permissions']['can_view_stock'])
        self.assertFalse(r.data['permissions']['can_view_reports'])

    def test_profile_for_super_admin_has_no_tenant(self):
        r = client_for(make_super()).get('/api/accounts/profile/')
        self.assertEqual(r.data['role'], 'super_admin')
        self.assertIsNone(r.data['tenant'])


class SignupTests(APITestCase):
    """Signup is tenant-admin-only and confined to the admin's own tenant."""

    def setUp(self):
        self.t = make_tenant()
        self.admin = make_admin(self.t)
        self.base = {'email': 'New@x.test', 'password': 'Longenough1', 'password_confirm': 'Longenough1',
                     'first_name': 'N', 'last_name': 'U', 'tenant_id': self.t.id}

    def post(self, user=None, **kw):
        c = client_for(user) if user else APIClient()
        return c.post('/api/accounts/signup/', {**self.base, **kw}, format='json')

    def test_creates_worker_with_permission_row(self):
        r = self.post(self.admin)
        self.assertEqual(r.status_code, 201, r.data)
        u = User.objects.get(email='new@x.test')
        self.assertEqual((u.role, u.tenant_id), ('user', self.t.id))
        self.assertTrue(hasattr(u, 'worker_permission'))

    def test_anonymous_and_workers_cannot_sign_up_users(self):
        self.assertEqual(self.post().status_code, 401)
        self.assertEqual(self.post(make_worker(self.t)).status_code, 403)

    def test_cannot_add_user_to_another_tenant(self):
        other = make_tenant()
        self.assertEqual(self.post(self.admin, tenant_id=other.id).status_code, 403)
        self.assertFalse(User.objects.filter(email='new@x.test').exists())

    def test_validation(self):
        self.assertEqual(self.post(self.admin, password_confirm='different1').status_code, 400)
        self.assertEqual(self.post(self.admin, password='short', password_confirm='short').status_code, 400)
        self.assertEqual(self.post(self.admin).status_code, 201)
        self.assertEqual(self.post(self.admin).status_code, 400)  # duplicate email


class PasswordResetTests(APITestCase):
    def setUp(self):
        self.user = make_admin(make_tenant())

    @override_settings(DEBUG=False)
    def test_forgot_password_never_leaks_token_or_existence(self):
        known = APIClient().post('/api/accounts/forgot-password/', {'email': self.user.email}, format='json')
        unknown = APIClient().post('/api/accounts/forgot-password/', {'email': 'ghost@x.test'}, format='json')
        self.assertEqual(known.status_code, 200)
        self.assertEqual(unknown.status_code, 200)
        self.assertEqual(known.data, unknown.data)
        self.assertNotIn('token', known.data)
        self.assertTrue(PasswordResetToken.objects.filter(user=self.user).exists())

    def test_reset_flow_and_single_use(self):
        tok = PasswordResetToken.create_for_user(self.user).token
        body = {'token': tok, 'password': 'BrandNewPass99', 'confirm_password': 'BrandNewPass99'}
        self.assertEqual(APIClient().post('/api/accounts/reset-password/', body, format='json').status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('BrandNewPass99'))
        self.assertEqual(APIClient().post('/api/accounts/reset-password/', body, format='json').status_code, 400)

    def test_reset_rejects_bad_token_weak_and_mismatched_password(self):
        post = lambda b: APIClient().post('/api/accounts/reset-password/', b, format='json').status_code
        tok = PasswordResetToken.create_for_user(self.user).token
        self.assertEqual(post({'token': 'nope', 'password': 'BrandNewPass99', 'confirm_password': 'BrandNewPass99'}), 400)
        self.assertEqual(post({'token': tok, 'password': '12345678', 'confirm_password': '12345678'}), 400)
        self.assertEqual(post({'token': tok, 'password': 'BrandNewPass99', 'confirm_password': 'Other12345'}), 400)
