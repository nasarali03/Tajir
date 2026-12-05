from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from ..serializers import SignupSerializer
from ...use_cases.signup_use_case import SignupUseCase
from core.permissions import IsTenantAdmin

class SignupView(APIView):
    """
    API view for user registration.
    Currently supports signup for regular users under existing tenants.
    Tenant admin creation will be done through super admin panel.
    """
    permission_classes = [IsAuthenticated, IsTenantAdmin]  # never open: tenant_id would let anyone join any tenant

    def post(self, request):
        """
        Handle user signup.
        Expects email, password, tenant_id, first_name, and last_name in request body.
        Returns access and refresh tokens on successful signup.
        """
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data['tenant_id'] != request.user.tenant_id:
            return Response({'detail': 'You can only add users to your own tenant.'}, status=status.HTTP_403_FORBIDDEN)

        try:
            data = SignupUseCase().execute(serializer.validated_data)
        except Exception as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(data, status=status.HTTP_201_CREATED)
