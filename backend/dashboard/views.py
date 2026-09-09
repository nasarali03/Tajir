from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsSuperAdmin, IsTenantAdmin

from .serializers import SuperAdminDashboardSerializer, TenantAdminDashboardSerializer
from .use_cases.get_super_admin_dashboard_use_case import GetSuperAdminDashboardUseCase
from .use_cases.get_tenant_admin_dashboard_use_case import GetTenantAdminDashboardUseCase


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def super_admin_dashboard(request):
    payload = GetSuperAdminDashboardUseCase().execute(request.user)
    serializer = SuperAdminDashboardSerializer(payload)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def tenant_admin_dashboard(request):
    payload = GetTenantAdminDashboardUseCase().execute(request.user)
    serializer = TenantAdminDashboardSerializer(payload)
    return Response(serializer.data)
