from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.permissions import IsSuperAdmin
from accounts.use_cases.create_tenant_use_case import CreateTenantUseCase
from accounts.use_cases.list_tenants_use_case import ListTenantsUseCase
from accounts.use_cases.get_tenant_detail_use_case import GetTenantDetailUseCase
from accounts.use_cases.update_tenant_use_case import UpdateTenantUseCase
from accounts.use_cases.deactivate_tenant_use_case import DeactivateTenantUseCase
from accounts.use_cases.update_tenant_permissions_use_case import UpdateTenantPermissionsUseCase
from accounts.use_cases.update_tenant_admin_email_use_case import UpdateTenantAdminEmailUseCase
from accounts.use_cases.list_permission_catalogue_use_case import ListPermissionCatalogueUseCase


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def create_tenant(request):
    """
    Super admin creates a new tenant with tenant admin and permissions.

    Expected JSON:
    {
        "tenant_name": "Acme Corp",
        "tenant_slug": "acme-corp",
        "tenant_description": "A great company",
        "admin_email": "admin@acmecorp.com",
        "admin_first_name": "John",
        "admin_last_name": "Doe",
        "admin_password": "SecurePass123",
        "admin_phone_number": "+1234567890",
        "permission_codes": ["can_create_users", "can_view_reports"]
    }
    """
    data = CreateTenantUseCase().execute(request.data, request.user)
    return Response(data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def list_tenants(request):
    """List all tenants (super admin only)."""
    data = ListTenantsUseCase().execute(request.user)
    return Response(data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def get_tenant_detail(request, tenant_id):
    """Get detailed information about a specific tenant (super admin only)."""
    data = GetTenantDetailUseCase().execute(tenant_id, request.user)
    return Response(data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def update_tenant(request, tenant_id):
    """Super admin updates tenant details"""
    data = UpdateTenantUseCase().execute(tenant_id, request.data)
    return Response(data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def deactivate_tenant(request, tenant_id):
    """Super admin deactivates tenant (soft delete)"""
    DeactivateTenantUseCase().execute(tenant_id, request.user)
    return Response({"detail": "Tenant deactivated successfully."})


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def update_tenant_permissions(request, tenant_id):
    """Super admin updates tenant permissions"""
    permission_codes = request.data.get('permission_codes', [])
    data = UpdateTenantPermissionsUseCase().execute(tenant_id, permission_codes, request.user)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def list_permissions(request):
    """
    List the global permission catalogue (super admin only).
    Used by the frontend to populate the tenant permissions editor.
    """
    data = ListPermissionCatalogueUseCase().execute()
    return Response(data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def update_tenant_admin_email(request, tenant_id):
    """Super admin changes the tenant admin's login email."""
    data = UpdateTenantAdminEmailUseCase().execute(tenant_id, request.data.get('admin_email'))
    return Response(data)
