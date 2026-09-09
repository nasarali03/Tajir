from ..models import PasswordResetToken, User


class ForgotPasswordUseCase:
    """
    Creates (or replaces) a password reset token for the given email.

    Returns the PasswordResetToken, or None if no user matches so the
    caller can send back a generic, non-revealing response.
    """

    def execute(self, email):
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return None

        reset_token = PasswordResetToken.create_for_user(user, expiration_hours=24)
        reset_link = f"http://localhost:3000/reset-password?token={reset_token.token}"

        # Email delivery isn't wired up yet - print the token to the terminal for now.
        print("\n" + "=" * 80)
        print(f"PASSWORD RESET REQUEST FOR: {user.email}")
        print(f"Reset Token: {reset_token.token}")
        print(f"Reset Link: {reset_link}")
        print(f"Token Expires At: {reset_token.expires_at}")
        print("=" * 80 + "\n")

        return reset_token
