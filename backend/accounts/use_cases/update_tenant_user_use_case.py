from rest_framework.exceptions import PermissionDenied, ValidationError

from ._helpers import get_tenant_scoped_user_or_404


class UpdateTenantUserUseCase:
    """Tenant admin updates a worker's basic details."""

    def execute(self, user_id, data, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can update users."})

        user = get_tenant_scoped_user_or_404(user_id, requesting_user)

        if 'phone' in data and 'phone_number' not in data:  # frontend sends "phone"
            data = {**data, 'phone_number': data['phone']}
        if user == requesting_user and data.get('is_active') is False:
            raise ValidationError({"detail": "Cannot deactivate your own account."})
        for field in ['first_name', 'last_name', 'phone_number', 'is_active']:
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
                "phone_number": user.phone_number,
                "is_active": user.is_active,
            },
        }
