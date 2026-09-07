from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class ProfileView(APIView):
    def get(self, request):
        user = request.user
        if not user or not user.is_authenticated:
            return Response(
                {"detail": "Authentication credentials were not provided."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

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

        return Response(profile_data, status=status.HTTP_200_OK)
