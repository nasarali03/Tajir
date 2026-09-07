from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from ..models import User


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login
    Uses email and password for authentication
    """
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        """
        Validate user credentials and return tokens
        Authenticates user by email instead of username
        """
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            email = email.lower().strip()

            try:
                user = User.objects.select_related('tenant').get(email=email)  # Get the full user object with tenant
            except User.DoesNotExist:
                raise serializers.ValidationError(
                    {'messages': ['Unable to log in with provided credentials.']}
                )

            if not user.check_password(password):
                raise serializers.ValidationError(
                    {'messages': ['Unable to log in with provided credentials.']}
                )

            if not user.is_active:
                raise serializers.ValidationError(
                    {'messages': ['User account is disabled.']}
                )

            user.last_login = timezone.now()
            user.save(update_fields=['last_login'])

            refresh = RefreshToken.for_user(user)

            attrs['user'] = user
            attrs['refresh'] = str(refresh)
            attrs['access'] = str(refresh.access_token)

            return attrs
        else:
            raise serializers.ValidationError(
                {'messages': ['Must include "email" and "password".']}
            )
