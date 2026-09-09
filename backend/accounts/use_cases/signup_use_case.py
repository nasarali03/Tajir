from django.db import transaction
from rest_framework_simplejwt.tokens import RefreshToken

from ..helpers.user_helpers import generate_username
from ..models import User


class SignupUseCase:
    """Creates a new tenant user from signup data and issues JWT tokens for them."""

    def execute(self, validated_data):
        with transaction.atomic():
            user = User.objects.create_user(
                email=validated_data['email'],
                username=generate_username(validated_data['email']),
                password=validated_data['password'],
                first_name=validated_data.get('first_name', ''),
                last_name=validated_data.get('last_name', ''),
                role=User.UserRole.USER,
                tenant_id=validated_data['tenant_id'],
            )

            refresh = RefreshToken.for_user(user)

            return {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'role': user.role,
                    'tenant_id': user.tenant_id,
                }
            }
