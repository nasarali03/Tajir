"""
Small lookup helpers shared by several use case classes in this app.
Not a use case itself - just avoids repeating the same tenant/user
lookup-or-404 logic in every file that needs it.
"""
from rest_framework.exceptions import NotFound

from ..models.tenant import Tenant
from ..models.user import User


def get_tenant_or_404(tenant_id):
    try:
        return Tenant.objects.get(id=tenant_id)
    except Tenant.DoesNotExist:
        raise NotFound({"detail": "Tenant not found."})


def get_tenant_scoped_user_or_404(user_id, requesting_user, not_found_detail="User not found."):
    try:
        return User.objects.get(id=user_id, tenant=requesting_user.tenant)
    except User.DoesNotExist:
        raise NotFound({"detail": not_found_detail})
