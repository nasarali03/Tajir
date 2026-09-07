from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction
from ..models import User, Tenant
from ..serializers import SignupSerializer
from accounts.helpers.user_helpers import generate_username
from core.permissions import IsTenantAdmin

class SignupView(APIView):
    """
    API view for user registration.
    Currently supports signup for regular users under existing tenants.
    Tenant admin creation will be done through super admin panel.
    """
    permission_classes = [AllowAny, IsTenantAdmin]
    
    def post(self, request):
        """
        Handle user signup.
        Expects email, password, tenant_id, first_name, and last_name in request body.
        Returns access and refresh tokens on successful signup.
        """
        serializer = SignupSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            with transaction.atomic():
                # Create user
                user = User.objects.create_user(
                    email=serializer.validated_data['email'],
                    username=generate_username(serializer.validated_data['email']),
                    password=serializer.validated_data['password'],
                    first_name=serializer.validated_data.get('first_name', ''),
                    last_name=serializer.validated_data.get('last_name', ''),
                    role=User.UserRole.USER,
                    tenant_id=serializer.validated_data['tenant_id'],
                )
                
                # Generate tokens
                refresh = RefreshToken.for_user(user)
                
                return Response(
                    {
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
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
                    status=status.HTTP_201_CREATED
                )
        except Exception as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
