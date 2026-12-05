from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from ..serializers.password_reset import ForgotPasswordSerializer, ResetPasswordSerializer
from ...use_cases.forgot_password_use_case import ForgotPasswordUseCase
from ...use_cases.reset_password_use_case import ResetPasswordUseCase


class ForgotPasswordView(APIView):
    """
    API view for forgot password request.
    User provides email and receives a reset token.
    Token is printed to terminal for now (email will be implemented later).
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Handle forgot password request.
        Expects email in request body.
        Generates a token and prints it to terminal.
        """
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reset_token = ForgotPasswordUseCase().execute(serializer.validated_data['email'])

        # Same response whether or not the account exists (no user enumeration).
        body = {'detail': 'If an account exists with this email, reset instructions will be sent.'}
        # The token must never be returned to the caller in production: it would allow account takeover.
        if reset_token is not None and settings.DEBUG:
            body['token'] = reset_token.token
        return Response(body, status=status.HTTP_200_OK)


class ResetPasswordView(APIView):
    """
    API view for password reset.
    User provides token and new password to reset their password.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Handle password reset.
        Expects token, password, and confirm_password in request body.
        Updates user password if token is valid.
        """
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        ResetPasswordUseCase().execute(
            serializer.validated_data['token'], serializer.validated_data['password']
        )

        return Response(
            {
                'detail': 'Password has been reset successfully.',
                'message': 'You can now login with your new password.'
            },
            status=status.HTTP_200_OK
        )
