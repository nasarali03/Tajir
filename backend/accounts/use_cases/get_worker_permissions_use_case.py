from rest_framework.exceptions import PermissionDenied, ValidationError

from ._helpers import get_tenant_scoped_user_or_404
from ..models import WorkerPermission
from ..api.serializers import WorkerPermissionSerializer


class GetWorkerPermissionsUseCase:
    """Tenant admin views a worker's permission flags."""

    def execute(self, user_id, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can view worker permissions."})

        user = get_tenant_scoped_user_or_404(
            user_id, requesting_user, not_found_detail="User not found in your tenant."
        )
        if user.role != 'user':
            raise ValidationError({"detail": "User is not a regular tenant user."})

        # Should already exist thanks to the post_save signal on User.
        worker_perm, _created = WorkerPermission.objects.get_or_create(user=user, tenant=user.tenant)
        return WorkerPermissionSerializer(worker_perm).data
