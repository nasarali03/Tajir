from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.utils import timezone
from ..models import User, PasswordResetToken
from ..serializers.password_reset import ForgotPasswordSerializer, ResetPasswordSerializer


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
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        email = serializer.validated_data['email']
        
        try:
            user = User.objects.get(email=email)
            
            # Create password reset token
            reset_token = PasswordResetToken.create_for_user(user, expiration_hours=24)
            
            # Print token to terminal (for now, email will be handled later)
            reset_link = f"http://localhost:3000/reset-password?token={reset_token.token}"
            print("\n" + "="*80)
            print(f"PASSWORD RESET REQUEST FOR: {user.email}")
            print(f"Reset Token: {reset_token.token}")
            print(f"Reset Link: {reset_link}")
            print(f"Token Expires At: {reset_token.expires_at}")
            print("="*80 + "\n")
            
            return Response(
                {
                    'detail': 'Password reset instructions have been sent to your email.',
                    'message': 'Please check your email for the password reset link.',
                    # For development, include token in response (remove in production)
                    'token': reset_token.token
                },
                status=status.HTTP_200_OK
            )
            
        except User.DoesNotExist:
            # Return same message for security (don't reveal if email exists)
            return Response(
                {
                    'detail': 'If an account exists with this email, reset instructions will be sent.',
                },
                status=status.HTTP_200_OK
            )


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
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        token = serializer.validated_data['token']
        new_password = serializer.validated_data['password']
        
        try:
            # Get the reset token
            reset_token = PasswordResetToken.objects.get(token=token)
            
            # Check if token is valid
            if not reset_token.is_valid():
                if reset_token.is_used:
                    return Response(
                        {'detail': 'This password reset token has already been used.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                else:
                    return Response(
                        {'detail': 'This password reset token has expired.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            
            # Update user password
            user = reset_token.user
            user.set_password(new_password)
            user.save()
            
            # Mark token as used
            reset_token.mark_as_used()
            
            return Response(
                {
                    'detail': 'Password has been reset successfully.',
                    'message': 'You can now login with your new password.'
                },
                status=status.HTTP_200_OK
            )
            
        except PasswordResetToken.DoesNotExist:
            return Response(
                {'detail': 'Invalid reset token.'},
                status=status.HTTP_400_BAD_REQUEST
            )
