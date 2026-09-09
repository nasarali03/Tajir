from rest_framework.exceptions import PermissionDenied

from ._helpers import get_tenant_or_404
from ..helpers.super_admin import is_super_admin


class DeactivateTenantUseCase:
    """Super admin deactivates (soft deletes) a tenant."""

    def execute(self, tenant_id, requesting_user):
        if not is_super_admin(requesting_user):
            raise PermissionDenied({"detail": "Only super admin can delete tenants."})

        tenant = get_tenant_or_404(tenant_id)
        tenant.is_active = False
        tenant.status = 'inactive'
        tenant.save()
