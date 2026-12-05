from rest_framework.exceptions import PermissionDenied

from ._helpers import get_tenant_or_404
from ..helpers.super_admin import is_super_admin
from ..api.serializers.tenants import TenantSerializer


class GetTenantDetailUseCase:
    """Super admin views a single tenant's details."""

    def execute(self, tenant_id, requesting_user):
        if not is_super_admin(requesting_user):
            raise PermissionDenied({"detail": "Only super admin can view tenant details."})

        tenant = get_tenant_or_404(tenant_id)
        return TenantSerializer(tenant).data
