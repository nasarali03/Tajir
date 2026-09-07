from accounts.models.user import User
from django.db.models import Q

def get_user_by_identifier(identifier):
    """
    Find a user by email OR username.
    Returns the User object or None.
    """
    try:
        return User.objects.get(
            Q(email=identifier) | Q(username=identifier)
        )
    except User.DoesNotExist:
        return None
    except User.MultipleObjectsReturned:
        # Edge case: email of one user = username of another
        # Prefer email match in this case
        try:
            return User.objects.get(email=identifier)
        except User.DoesNotExist:
            return None