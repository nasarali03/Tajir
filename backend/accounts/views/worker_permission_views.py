from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsTenantAdmin
from accounts.use_cases.get_worker_permissions_use_case import GetWorkerPermissionsUseCase
from accounts.use_cases.update_worker_permissions_use_case import UpdateWorkerPermissionsUseCase


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def get_worker_permissions(request, user_id):
    """
    Get permissions for a specific regular tenant user.

    Only tenant admin can view permissions for users in their tenant.
    """
    data = GetWorkerPermissionsUseCase().execute(user_id, request.user)
    return Response(data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def update_worker_permissions(request, user_id):
    """
    Update permissions for a specific regular tenant user.

    Only tenant admin can update permissions for users in their tenant.
    """
    data = UpdateWorkerPermissionsUseCase().execute(user_id, request.data, request.user)
    return Response({
        "detail": "Worker permissions updated successfully.",
        "permissions": data,
    })
