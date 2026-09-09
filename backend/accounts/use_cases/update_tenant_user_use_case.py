from rest_framework.exceptions import PermissionDenied

from ._helpers import get_tenant_scoped_user_or_404


class UpdateTenantUserUseCase:
    """Tenant admin updates a worker's basic details."""

    def execute(self, user_id, data, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can update users."})

        user = get_tenant_scoped_user_or_404(user_id, requesting_user)

        allowed_fields = ['first_name', 'last_name', 'phone', 'is_active']
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])
        user.save()

        return {
            "message": "User updated successfully.",
            "user": {
                "id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role,
                "phone": user.phone,
                "is_active": user.is_active,
            },
        }
