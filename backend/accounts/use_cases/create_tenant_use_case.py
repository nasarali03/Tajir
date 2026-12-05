from rest_framework.exceptions import PermissionDenied

from ..helpers.super_admin import is_super_admin
from ..api.serializers.tenants import CreateTenantSerializer, TenantSerializer


class CreateTenantUseCase:
    """Super admin creates a tenant with its tenant admin and initial permissions."""

    def execute(self, data, requesting_user):
        if not is_super_admin(requesting_user):
            raise PermissionDenied({"detail": "Only super admin can create tenants."})

        serializer = CreateTenantSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        result = serializer.save()

        tenant_data = TenantSerializer(result['tenant']).data
        return {
            "message": "Tenant created successfully.",
            "tenant": tenant_data,
            "tenant_admin": {
                "id": result['tenant_admin'].id,
                "username": result['tenant_admin'].username,
                "email": result['tenant_admin'].email,
                "first_name": result['tenant_admin'].first_name,
                "last_name": result['tenant_admin'].last_name,
                "role": result['tenant_admin'].role,
            },
            "permissions_assigned": result['permissions'],
        }
