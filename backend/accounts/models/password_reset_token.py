import secrets
from datetime import timedelta
from django.db import models
from django.utils import timezone
from .user import User


class PasswordResetToken(models.Model):
    """
    Model to store password reset tokens.
    Each token is unique and has an expiration time.
    """
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='password_reset_token',
        help_text='User requesting password reset'
    )
    
    token = models.CharField(
        max_length=255,
        unique=True,
        help_text='Unique reset token'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when token was created'
    )
    
    expires_at = models.DateTimeField(
        help_text='Timestamp when token expires'
    )
    
    is_used = models.BooleanField(
        default=False,
        help_text='Whether this token has been used'
    )
    
    class Meta:
        db_table = 'password_reset_tokens'
        ordering = ['-created_at']
        verbose_name = 'Password Reset Token'
        verbose_name_plural = 'Password Reset Tokens'
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['user']),
            models.Index(fields=['is_used']),
        ]
    
    def __str__(self):
        return f"Reset token for {self.user.email}"
    
    @staticmethod
    def generate_token():
        """Generate a secure random token."""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def create_for_user(user, expiration_hours=24):
        """
        Create a new password reset token for a user.
        Deletes any existing token for the user first.
        
        Args:
            user: User instance
            expiration_hours: Token expiration time in hours
            
        Returns:
            PasswordResetToken instance
        """
        # Delete existing token if any
        PasswordResetToken.objects.filter(user=user).delete()
        
        token = PasswordResetToken.generate_token()
        expires_at = timezone.now() + timedelta(hours=expiration_hours)
        
        reset_token = PasswordResetToken.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )
        return reset_token
    
    def is_valid(self):
        """Check if token is valid (not expired and not used)."""
        return not self.is_used and timezone.now() < self.expires_at
    
    def mark_as_used(self):
        """Mark token as used."""
        self.is_used = True
        self.save()
