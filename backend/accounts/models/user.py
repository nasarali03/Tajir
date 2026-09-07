from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models

from .tenant import Tenant


class ApiUserManager(UserManager):
    
    def create_user(self, username, email, password=None, **extra_fields):
        """
        Creates and saves a standard User with the given email and password.
        """
        if not email:
            raise ValueError('The Email field must be set')
        if not username:
            raise ValueError('The Username field must be set')
            
        email = self.normalize_email(email)
        
        # Default role for standard users if not provided
        extra_fields.setdefault('role', 'user') 
        
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        """
        Creates and saves a Superuser with the given email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        # Explicitly set your custom role field for the super admin
        extra_fields.setdefault('role', 'super_admin')
        extra_fields.setdefault('tenant', None)
        extra_fields.setdefault('tenant_id', None)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(username, email, password, **extra_fields)

class User(AbstractUser):
    """
    Custom User model for multitenant application.
    Supports super admin, tenant admin, and regular users.
    """

    class UserRole(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Admin'
        TENANT_ADMIN = 'tenant_admin', 'Tenant Admin'
        USER = 'user', 'User'

    ROLE_CHOICES = UserRole.choices
    
    email = models.EmailField(
        unique=True,
        help_text='Email address of the user'
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='user',
        help_text='Role of the user in the system'
    )
    
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='users',
        help_text='Tenant this user belongs to (null for super admin)'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text='Designates whether this user should be treated as active'
    )

    objects = ApiUserManager()
    api_objects = objects

    is_tenant_admin = models.BooleanField(
        default=False,
        help_text='Designates whether this user is a tenant admin'
    )
    
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text='Phone number of the user'
    )
    
    profile_picture = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        help_text='Profile picture of the user'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when user was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when user was last updated'
    )
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['tenant']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_super_admin(self):
        return self.role == 'super_admin' and self.is_superuser
