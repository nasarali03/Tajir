from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.fields import EmailField

from ._helpers import get_tenant_or_404
from ..models.user import User


class UpdateTenantAdminEmailUseCase:
    """Super admin changes the login email of a tenant's admin."""

    def execute(self, tenant_id, new_email):
        tenant = get_tenant_or_404(tenant_id)
        email = EmailField().run_validation(new_email or '').lower().strip()

        admin = User.objects.filter(tenant=tenant, role='tenant_admin').order_by('id').first()
        if admin is None:
            raise NotFound({"detail": "Tenant admin not found."})
        if User.objects.filter(email=email).exclude(pk=admin.pk).exists():
            raise ValidationError({"admin_email": ["This email is already in use."]})

        admin.email = email
        admin.save(update_fields=['email'])
        return {"message": "Tenant admin email updated successfully.", "admin_email": email}
