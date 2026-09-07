def is_tenant_admin(user):
    """
    Check if user is a tenant admin.
    
    Args:
        user: User object to check
        
    Returns:
        bool: True if user is tenant admin, False otherwise
    """
    return user.is_authenticated and user.is_tenant_admin and user.role == 'tenant_admin'
