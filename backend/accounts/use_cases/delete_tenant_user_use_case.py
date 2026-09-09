from rest_framework.exceptions import PermissionDenied, ValidationError

from ._helpers import get_tenant_scoped_user_or_404


class DeleteTenantUserUseCase:
    """Tenant admin deactivates (soft deletes) a worker."""

    def execute(self, user_id, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can delete users."})

        user = get_tenant_scoped_user_or_404(user_id, requesting_user)

        if user == requesting_user:
            raise ValidationError({"detail": "Cannot delete your own account."})

        user.is_active = False
        user.save()
