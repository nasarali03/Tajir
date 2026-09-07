def is_tenant_user(user):
    """
    Check if user is a regular tenant user.
    
    Args:
        user: User object to check
        
    Returns:
        bool: True if user is regular user, False otherwise
    """
    return user.is_authenticated and user.role == 'user' and user.tenant is not None