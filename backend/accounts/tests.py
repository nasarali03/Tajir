from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from accounts.models.tenant import Tenant


User = get_user_model()


class TenantAdminEmailUpdateTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.super_admin = User.objects.create_user(
            username='superadmin',
            email='super@example.com',
            password='StrongPass123!',
            role='super_admin',
            is_staff=True,
            is_superuser=True,
        )
        self.tenant = Tenant.objects.create(name='Acme Corp', slug='acme-corp')
        self.tenant_admin = User.objects.create_user(
            username='tenantadmin',
            email='admin@acme.test',
            password='StrongPass123!',
            role='tenant_admin',
            tenant=self.tenant,
            is_tenant_admin=True,
        )

    def test_super_admin_can_update_tenant_admin_email(self):
        self.client.force_authenticate(self.super_admin)

        response = self.client.patch(
            f'/api/tenants/{self.tenant.id}/admin-email/update/',
            {'admin_email': 'newadmin@acme.test'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.tenant_admin.refresh_from_db()
        self.assertEqual(self.tenant_admin.email, 'newadmin@acme.test')
        self.assertEqual(response.data['message'], 'Tenant admin email updated successfully.')
