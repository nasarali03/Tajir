from rest_framework.exceptions import PermissionDenied

from ..helpers.super_admin import is_super_admin
from ..models.tenant import Tenant
from ..api.serializers.tenants import TenantSerializer


class ListTenantsUseCase:
    """Super admin lists all tenants."""

    def execute(self, requesting_user):
        if not is_super_admin(requesting_user):
            raise PermissionDenied({"detail": "Only super admin can view all tenants."})

        tenants = Tenant.objects.all()
        return TenantSerializer(tenants, many=True).data
