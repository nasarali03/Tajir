from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from ._helpers import get_tenant_scoped_user_or_404
from ..models import WorkerPermission
from ..api.serializers import WorkerPermissionUpdateSerializer


class UpdateWorkerPermissionsUseCase:
    """Tenant admin updates a worker's permission flags."""

    def execute(self, user_id, data, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can update worker permissions."})

        user = get_tenant_scoped_user_or_404(
            user_id, requesting_user, not_found_detail="User not found in your tenant."
        )
        if user.role != 'user':
            raise ValidationError({"detail": "Can only update permissions for regular tenant users."})

        try:
            worker_perm = WorkerPermission.objects.get(user=user, tenant=user.tenant)
        except WorkerPermission.DoesNotExist:
            raise NotFound({"detail": "Worker permission record not found."})

        serializer = WorkerPermissionUpdateSerializer(worker_perm, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return serializer.data
