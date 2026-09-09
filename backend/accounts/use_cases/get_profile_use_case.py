class GetProfileUseCase:
    """Shapes the profile payload for the authenticated user."""

    def execute(self, user):
        profile_data = {
            "id": getattr(user, "id", None),
            "username": getattr(user, "username", ""),
            "email": getattr(user, "email", ""),
            "first_name": getattr(user, "first_name", ""),
            "last_name": getattr(user, "last_name", ""),
            "is_active": getattr(user, "is_active", False),
            "is_staff": getattr(user, "is_staff", False),
        }

        for attr in ("phone", "bio", "date_of_birth", "avatar", "address", "company"):
            if hasattr(user, attr):
                profile_data[attr] = getattr(user, attr)

        profile = getattr(user, "profile", None)
        if profile is not None:
            profile_data["profile"] = {
                "id": getattr(profile, "id", None),
                "phone": getattr(profile, "phone", None),
                "bio": getattr(profile, "bio", None),
                "avatar": getattr(profile, "avatar", None),
            }

        return profile_data
