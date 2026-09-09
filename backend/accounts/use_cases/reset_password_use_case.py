from rest_framework.exceptions import ValidationError

from ..models import PasswordResetToken


class ResetPasswordUseCase:
    """Validates a reset token and updates the associated user's password."""

    def execute(self, token, new_password):
        try:
            reset_token = PasswordResetToken.objects.get(token=token)
        except PasswordResetToken.DoesNotExist:
            raise ValidationError({'detail': 'Invalid reset token.'})

        if not reset_token.is_valid():
            if reset_token.is_used:
                raise ValidationError({'detail': 'This password reset token has already been used.'})
            raise ValidationError({'detail': 'This password reset token has expired.'})

        user = reset_token.user
        user.set_password(new_password)
        user.save()

        reset_token.mark_as_used()
