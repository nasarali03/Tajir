from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from ...use_cases.get_profile_use_case import GetProfileUseCase


class ProfileView(APIView):
    def get(self, request):
        user = request.user
        if not user or not user.is_authenticated:
            return Response(
                {"detail": "Authentication credentials were not provided."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        data = GetProfileUseCase().execute(user)
        return Response(data, status=status.HTTP_200_OK)
