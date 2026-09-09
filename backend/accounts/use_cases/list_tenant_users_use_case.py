from rest_framework.exceptions import PermissionDenied

from ..models.user import User


class ListTenantUsersUseCase:
    """Tenant admin lists all users belonging to their own tenant."""

    def execute(self, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can list users."})

        users = User.objects.filter(tenant=requesting_user.tenant).values(
            'id', 'username', 'first_name', 'last_name', 'role', 'phone_number', 'is_active'
        )
        return {"users": list(users)}
