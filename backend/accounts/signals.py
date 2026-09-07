from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, WorkerPermission


@receiver(post_save, sender=User)
def create_worker_permission(sender, instance, created, **kwargs):
    """
    Automatically create WorkerPermission record for new regular tenant users.
    
    Only creates permissions for users with role='user'.
    Does NOT create permissions for superusers or tenant admins.
    """
    if created and instance.role == 'user':
        # Only create if user has a tenant (should always be true for regular users)
        if instance.tenant:
            WorkerPermission.objects.get_or_create(
                user=instance,
                defaults={
                    'tenant': instance.tenant,
                    # All permissions default to False except can_create_bill and can_request_correction
                    'can_create_bill': True,
                    'can_view_all_bills': False,
                    'can_request_correction': True,
                    'can_view_stock': False,
                    'can_record_stock_in': False,
                    'can_manage_customers': False,
                    'can_view_balances': False,
                    'can_view_reports': False,
                }
            )