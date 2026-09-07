from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.helpers.super_admin import is_super_admin
from core.permissions import IsSuperAdmin, IsTenantAdmin

from .serializers import SuperAdminDashboardSerializer, TenantAdminDashboardSerializer
from .services import get_super_admin_dashboard_data, get_tenant_admin_dashboard_data


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def super_admin_dashboard(request):
    if not is_super_admin(request.user):
        return Response(
            {'detail': 'Only super admin can access dashboard.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    data = get_super_admin_dashboard_data()
    payload = {
        'stats': data['stats'],
        'recent_tenants': data['recent_tenants'],
    }
    serializer = SuperAdminDashboardSerializer(payload)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def tenant_admin_dashboard(request):
    if request.user.role != 'tenant_admin':
        return Response(
            {'detail': 'Only tenant admins can access dashboard.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    tenant = request.user.tenant
    if not tenant:
        return Response(
            {'detail': 'Tenant admin is not associated with a tenant.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    data = get_tenant_admin_dashboard_data(tenant)
    payload = {
        'stats': data['stats'],
        'low_stock_products': data['low_stock_products'],
        'recent_bills': data['recent_bills'],
        'sales_feed': data['recent_bills'][:5],
    }
    serializer = TenantAdminDashboardSerializer(payload)
    return Response(serializer.data, status=status.HTTP_200_OK)
