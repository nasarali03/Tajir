from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Tenant(models.Model):
    """
    Tenant model for multitenant application.
    Each tenant is a separate organization/company.
    """
    
    class TenantStatus(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'
        SUSPENDED = 'suspended', 'Suspended'
        TRIAL = 'trial', 'Trial'
    
    name = models.CharField(
        max_length=255,
        unique=True,
        help_text='Name of the tenant'
    )
    
    slug = models.SlugField(
        unique=True,
        max_length=255,
        help_text='URL-friendly slug for the tenant'
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text='Description of the tenant'
    )
    
    status = models.CharField(
        max_length=20,
        choices=TenantStatus.choices,
        default=TenantStatus.ACTIVE,
        help_text='Status of the tenant'
    )
    
    monthly_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text='Monthly revenue from this tenant in PKR'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text='Is the tenant active'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when tenant was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when tenant was last updated'
    )
    
    class Meta:
        db_table = 'tenants'
        ordering = ['-created_at']
        verbose_name = 'Tenant'
        verbose_name_plural = 'Tenants'
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['status']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        """Override save to automatically generate slug"""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Permission(models.Model):
    """Global permission catalogue available in the system."""

    class Category(models.TextChoices):
        BILLING = 'billing', 'Billing'
        STOCK = 'stock', 'Stock'
        REPORTS = 'reports', 'Reports'
        CUSTOMERS = 'customers', 'Customers'
        WORKERS = 'workers', 'Workers'
        PLAN = 'plan', 'Plan Feature'

    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.BILLING,
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'permissions'
        ordering = ['category', 'code']

    def __str__(self):
        return f"{self.category} → {self.code}"


class TenantPermission(models.Model):
    """Assignment table for permissions granted to a tenant."""

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='permissions',
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name='tenant_assignments',
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Null = never expires',
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'tenant_permissions'
        unique_together = ('tenant', 'permission')
        ordering = ['-granted_at']
        verbose_name = 'Tenant Permission'
        verbose_name_plural = 'Tenant Permissions'

    def __str__(self):
        return f"{self.tenant.name} → {self.permission.code}"

    @property
    def is_valid(self):
        """Return True when the permission is active and not expired."""
        from django.utils import timezone

        if not self.is_active:
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        return True
