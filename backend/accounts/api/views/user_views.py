from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsTenantAdmin
from accounts.use_cases.create_worker_use_case import CreateWorkerUseCase
from accounts.use_cases.list_tenant_users_use_case import ListTenantUsersUseCase
from accounts.use_cases.update_tenant_user_use_case import UpdateTenantUserUseCase
from accounts.use_cases.delete_tenant_user_use_case import DeleteTenantUserUseCase


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def create_user(request):
    """Tenant admin creates a new regular user."""
    data = CreateWorkerUseCase().execute(request.data, request.user)
    return Response(data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def list_users(request):
    """Tenant admin lists all users in their tenant"""
    data = ListTenantUsersUseCase().execute(request.user)
    return Response(data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def update_user(request, user_id):
    """Tenant admin updates user details"""
    data = UpdateTenantUserUseCase().execute(user_id, request.data, request.user)
    return Response(data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def delete_user(request, user_id):
    """Tenant admin deactivates user (soft delete)"""
    DeleteTenantUserUseCase().execute(user_id, request.user)
    return Response({"detail": "User deactivated successfully."})
