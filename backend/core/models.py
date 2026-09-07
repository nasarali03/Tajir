from django.db import models
from .middleware import get_current_tenant


class TenantManager(models.Manager):
    """
    Custom manager that automatically filters querysets by the current tenant.
    For superusers, returns all objects (unscoped).
    """
    
    def get_queryset(self):
        tenant = get_current_tenant()
        if tenant is None:
            # Superuser or no tenant - return all objects
            return super().get_queryset()
        # Filter by current tenant
        return super().get_queryset().filter(tenant=tenant)


class TenantModel(models.Model):
    """
    Abstract base model for all tenant-scoped models.
    
    Automatically adds:
    - tenant: ForeignKey to Tenant model
    - created_at: DateTimeField with auto_now_add
    - Custom TenantManager for automatic tenant filtering
    - all_objects: Unscoped manager for admin use
    """
    
    tenant = models.ForeignKey(
        'accounts.Tenant',
        on_delete=models.CASCADE,
        help_text='The tenant this record belongs to'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when this record was created'
    )
    
    # Default manager with tenant filtering
    objects = TenantManager()
    
    # Unscoped manager for admin/superuser access
    all_objects = models.Manager()
    
    class Meta:
        abstract = True