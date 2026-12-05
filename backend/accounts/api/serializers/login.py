from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from ...models import User


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    def validate(self, attrs):
        email = attrs['email'].lower().strip()
        error = {'detail': 'Unable to log in with provided credentials.'}

        try:
            user = User.objects.select_related('tenant').get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError(error)

        if not user.check_password(attrs['password']):
            raise serializers.ValidationError(error)
        if not user.is_active:
            raise serializers.ValidationError({'detail': 'User account is disabled.'})
        if user.role == User.UserRole.DJANGO_ADMIN:
            raise serializers.ValidationError(error)  # admin accounts can't use the app

        attrs['user'] = user
        return attrs
