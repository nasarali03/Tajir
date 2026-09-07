from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """
    Permission class for super admin users only.
    Only users with is_superuser=True can access.
    """
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_superuser
        )


class IsTenantAdmin(BasePermission):
    """
    Permission class for tenant admin users only.
    Only users with role='tenant_admin' can access.
    """
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'tenant_admin'
        )



class HasWorkerPermission(BasePermission):
    """
    Permission class that checks for specific worker permissions.
    Set required_permission on the view to specify which permission to check.
    
    Usage:
        class MyView(APIView):
            permission_classes = [HasWorkerPermission]
            required_permission = 'can_create_bill'
    """
    
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        
        # Superusers and tenant admins bypass permission checks
        if request.user.is_superuser or request.user.role == 'tenant_admin':
            return True
        
        # Check if the view has a required_permission attribute
        required_permission = getattr(view, 'required_permission', None)
        if not required_permission:
            return False
        
        # Check if user has the worker permission
        try:
            worker_perm = request.user.worker_permission
            return getattr(worker_perm, required_permission, False)
        except AttributeError:
            # User doesn't have worker_permission record
            return False