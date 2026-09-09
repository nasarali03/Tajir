from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken


class LogoutUseCase:
    """Blacklists a refresh token so it can no longer be used."""

    def execute(self, refresh_token):
        if not refresh_token:
            raise ValidationError({'detail': 'Refresh token is required.'})

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception as e:
            raise ValidationError({'detail': str(e)})
