import threading
from django.utils.deprecation import MiddlewareMixin

# Thread-local storage for tenant
_local = threading.local()


def get_current_tenant():
    """
    Get the current tenant from thread-local storage.
    
    Returns:
        Tenant object or None (for superusers or unauthenticated users)
    """
    return getattr(_local, 'tenant', None)


class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to set the current tenant in thread-local storage based on the authenticated user.
    
    - For superusers: tenant is set to None (access all tenants)
    - For regular users: tenant is set to request.user.tenant
    - For unauthenticated users: tenant is set to None
    """
    
    def process_request(self, request):
        """
        Set the tenant in thread-local storage before processing the request.
        """
        if hasattr(request, 'user') and request.user.is_authenticated:
            if request.user.is_superuser:
                # Superusers can access all tenants
                _local.tenant = None
            else:
                # Regular users are scoped to their tenant
                _local.tenant = request.user.tenant
        else:
            # Unauthenticated users have no tenant
            _local.tenant = None

    def process_response(self, request, response):
        _local.tenant = None  # worker threads are reused; don't leak scope into the next request
        return response