from django.db import transaction
from rest_framework.exceptions import PermissionDenied

from ..api.serializers.user import CreateUserSerializer
from accounts.models import User


class CreateWorkerUseCase:
    """Tenant admin creates a new regular tenant user (worker). The role sent by the client is ignored."""

    def execute(self, data, user):
        if user.role != 'tenant_admin':
            raise PermissionDenied({"detail": "Only tenant admins can create users."})

        serializer = CreateUserSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        v = serializer.validated_data

        with transaction.atomic():
            worker = User.objects.create_user(
                username=v['username'],
                email=v['email'],
                password=v['password'],
                first_name=v['first_name'],
                last_name=v['last_name'],
                phone_number=v['phone_number'],
                role=User.UserRole.USER,
                tenant=user.tenant,
            )

        return {
            "message": "User created successfully.",
            "user": {
                "id": worker.id,
                "username": worker.username,
                "email": worker.email,
                "first_name": worker.first_name,
                "last_name": worker.last_name,
                "phone_number": worker.phone_number,
                "role": worker.role,
                "is_active": worker.is_active,
            },
        }
