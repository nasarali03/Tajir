from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from ._helpers import get_tenant_or_404
from ..helpers.super_admin import is_super_admin
from ..models.tenant import Permission, TenantPermission


class UpdateTenantPermissionsUseCase:
    """
    Full sync of a tenant's permission grants against `permission_codes`.

    Permissions present in the list are granted (or re-activated); any
    permission previously granted to this tenant but missing from the list
    is revoked. Revocation deactivates the TenantPermission record instead
    of deleting it, preserving the audit trail (who granted it, when). An
    empty list revokes everything.
    """

    def execute(self, tenant_id, permission_codes, requesting_user):
        if not is_super_admin(requesting_user):
            raise PermissionDenied({"detail": "Only super admin can update tenant permissions."})

        tenant = get_tenant_or_404(tenant_id)

        if not isinstance(permission_codes, list):
            raise ValidationError({"detail": "permission_codes must be a list."})

        permissions = Permission.objects.filter(code__in=permission_codes, is_active=True)

        with transaction.atomic():
            for permission in permissions:
                TenantPermission.objects.update_or_create(
                    tenant=tenant,
                    permission=permission,
                    defaults={
                        'granted_by': requesting_user,
                        'is_active': True,
                    },
                )

            TenantPermission.objects.filter(tenant=tenant, is_active=True).exclude(
                permission__in=permissions
            ).update(is_active=False)

        active_permissions = Permission.objects.filter(
            tenant_assignments__tenant=tenant,
            tenant_assignments__is_active=True,
        )

        return {
            "detail": "Tenant permissions updated successfully.",
            "permissions_assigned": list(active_permissions.values('code', 'name')),
        }
