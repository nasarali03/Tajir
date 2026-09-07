def is_super_admin(user):
    """
    Check if user is a super admin.
    
    Args:
        user: User object to check
        
    Returns:
        bool: True if user is super admin, False otherwise
    """
    return user.is_authenticated and user.is_superuser and user.role == 'super_admin'