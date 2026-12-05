from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken


class LoginUseCase:
    def execute(self, validated_data):
        user = validated_data['user']

        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])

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
            },
        }
