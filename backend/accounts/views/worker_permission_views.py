from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsTenantAdmin
from ..models import User, WorkerPermission
from ..serializers import WorkerPermissionSerializer, WorkerPermissionUpdateSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def get_worker_permissions(request, user_id):
    """
    Get permissions for a specific regular tenant user.
    
    Only tenant admin can view permissions for users in their tenant.
    """
    if not request.user.role == 'tenant_admin':
        return Response(
            {"detail": "Only tenant admins can view worker permissions."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        # Get the user and ensure they belong to the same tenant
        user = User.objects.get(id=user_id, tenant=request.user.tenant)
        
        # Check if user is a regular tenant user
        if user.role != 'user':
            return Response(
                {"detail": "User is not a regular tenant user."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get or create worker permission (should exist due to signal)
        worker_perm, created = WorkerPermission.objects.get_or_create(
            user=user,
            tenant=user.tenant,
        )
        
        serializer = WorkerPermissionSerializer(worker_perm)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except User.DoesNotExist:
        return Response(
            {"detail": "User not found in your tenant."},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def update_worker_permissions(request, user_id):
    """
    Update permissions for a specific regular tenant user.
    
    Only tenant admin can update permissions for users in their tenant.
    """
    if not request.user.role == 'tenant_admin':
        return Response(
            {"detail": "Only tenant admins can update worker permissions."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        # Get the user and ensure they belong to the same tenant
        user = User.objects.get(id=user_id, tenant=request.user.tenant)
        
        # Check if user is a regular tenant user
        if user.role != 'user':
            return Response(
                {"detail": "Can only update permissions for regular tenant users."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get the worker permission record
        worker_perm = WorkerPermission.objects.get(user=user, tenant=user.tenant)
        
        # Update permissions
        serializer = WorkerPermissionUpdateSerializer(
            worker_perm,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    "detail": "Worker permissions updated successfully.",
                    "permissions": serializer.data
                },
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    except User.DoesNotExist:
        return Response(
            {"detail": "User not found in your tenant."},
            status=status.HTTP_404_NOT_FOUND
        )
    except WorkerPermission.DoesNotExist:
        return Response(
            {"detail": "Worker permission record not found."},
            status=status.HTTP_404_NOT_FOUND
        )