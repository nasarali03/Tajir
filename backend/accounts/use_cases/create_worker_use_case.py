from rest_framework.exceptions import PermissionDenied, ValidationError

from ..serializers.user import CreateUserSerializer


class CreateWorkerUseCase:
    """Tenant admin creates a new regular tenant user (worker)."""

    def execute(self, data, requesting_user):
        if requesting_user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can create users."})

        serializer = CreateUserSerializer(data=data)
        serializer.is_valid(raise_exception=True)

        if serializer.validated_data.get('role') != 'user':
            raise ValidationError({"detail": "Role must be 'user'."})

        # Force the new worker onto the requesting tenant admin's own tenant.
        serializer.save(tenant_id=requesting_user.tenant_id)
        return serializer.data
