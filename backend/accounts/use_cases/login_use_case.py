class LoginUseCase:
    """Shapes the login response payload from LoginSerializer's validated data."""

    def execute(self, validated_data):
        user = validated_data['user']
        return {
            'refresh': validated_data['refresh'],
            'access': validated_data['access'],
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
