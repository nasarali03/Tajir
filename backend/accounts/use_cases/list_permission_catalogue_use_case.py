from ..models.tenant import Permission
from ..api.serializers.tenants import PermissionSerializer


class ListPermissionCatalogueUseCase:
    """Lists the active global permission catalogue."""

    def execute(self):
        permissions = Permission.objects.filter(is_active=True)
        return PermissionSerializer(permissions, many=True).data
