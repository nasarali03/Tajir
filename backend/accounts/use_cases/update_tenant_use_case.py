from ._helpers import get_tenant_or_404
from ..api.serializers.tenants import TenantSerializer


class UpdateTenantUseCase:
    """Super admin updates tenant details (partial update)."""

    def execute(self, tenant_id, data):
        tenant = get_tenant_or_404(tenant_id)

        serializer = TenantSerializer(tenant, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return serializer.data
