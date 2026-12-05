from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from ..serializers import LoginSerializer
from ...use_cases.login_use_case import LoginUseCase


class LoginView(APIView):
    """
    API view for user login.
    Supports super admin, tenant admin, and regular users.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Handle user login.
        Expects email and password in request body.
        Returns access and refresh tokens on successful login.
        """
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = LoginUseCase().execute(serializer.validated_data)
        return Response(data, status=status.HTTP_200_OK)
