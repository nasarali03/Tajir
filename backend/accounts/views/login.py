from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from ..serializers import LoginSerializer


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

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        user = serializer.validated_data['user']

        return Response(
            {
                'refresh': serializer.validated_data['refresh'],
                'access': serializer.validated_data['access'],
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'role': user.role,
                    'tenant_id': user.tenant_id,
                }
            },
            status=status.HTTP_200_OK
        )
