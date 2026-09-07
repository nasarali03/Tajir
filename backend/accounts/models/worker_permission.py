from django.db import models
from django.conf import settings
from ..models.tenant import Tenant


class WorkerPermission(models.Model):
    """
    Model for managing permissions assigned to regular tenant users.
    
    Only applies to users with role='user'.
    Tenant admins and superusers do not have WorkerPermission records.
    """
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='worker_permission',
        help_text='The regular tenant user this permission belongs to'
    )
    
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='worker_permissions',
        help_text='The tenant this permission belongs to'
    )
    
    # Billing permissions
    can_create_bill = models.BooleanField(
        default=True,
        help_text='Can create new bills'
    )
    
    can_view_all_bills = models.BooleanField(
        default=False,
        help_text='Can view all bills (not just their own)'
    )
    
    can_request_correction = models.BooleanField(
        default=True,
        help_text='Can request corrections on bills'
    )
    
    # Stock permissions
    can_view_stock = models.BooleanField(
        default=False,
        help_text='Can view current stock levels'
    )
    
    can_record_stock_in = models.BooleanField(
        default=False,
        help_text='Can record new stock arrivals'
    )
    
    # Customer permissions
    can_manage_customers = models.BooleanField(
        default=False,
        help_text='Can create and edit customer records'
    )
    
    can_view_balances = models.BooleanField(
        default=False,
        help_text='Can view customer outstanding balances'
    )
    
    # Report permissions
    can_view_reports = models.BooleanField(
        default=False,
        help_text='Can view sales and inventory reports'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when permission was created'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Timestamp when permission was last updated'
    )
    
    class Meta:
        db_table = 'worker_permissions'
        verbose_name = 'Worker Permission'
        verbose_name_plural = 'Worker Permissions'
        indexes = [
            models.Index(fields=['tenant']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.tenant.name} permissions"