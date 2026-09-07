from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from accounts.serializers.tenants import CreateTenantSerializer, TenantSerializer, PermissionSerializer
from accounts.models.tenant import Permission, Tenant, TenantPermission
from accounts.helpers.super_admin import is_super_admin
from core.permissions import IsSuperAdmin


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def list_permissions(request):
    """
    List the global permission catalogue (super admin only).
    Used by the frontend to populate the tenant permissions editor.
    """
    permissions = Permission.objects.filter(is_active=True)
    serializer = PermissionSerializer(permissions, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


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
    # Check if user is super admin
    if not is_super_admin(request.user):
        return Response(
            {"detail": "Only super admin can create tenants."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = CreateTenantSerializer(data=request.data)
    if serializer.is_valid():
        result = serializer.save()
        
        # Prepare response
        tenant_data = TenantSerializer(result['tenant']).data
        response_data = {
            "message": "Tenant created successfully.",
            "tenant": tenant_data,
            "tenant_admin": {
                "id": result['tenant_admin'].id,
                "username": result['tenant_admin'].username,
                "email": result['tenant_admin'].email,
                "first_name": result['tenant_admin'].first_name,
                "last_name": result['tenant_admin'].last_name,
                "role": result['tenant_admin'].role,
            },
            "permissions_assigned": result['permissions']
        }
        return Response(response_data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def list_tenants(request):
    """
    List all tenants (super admin only).
    """
    if not is_super_admin(request.user):
        return Response(
            {"detail": "Only super admin can view all tenants."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    tenants = Tenant.objects.all()
    serializer = TenantSerializer(tenants, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def get_tenant_detail(request, tenant_id):
    """
    Get detailed information about a specific tenant (super admin only).
    """
    if not is_super_admin(request.user):
        return Response(
            {"detail": "Only super admin can view tenant details."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        tenant = Tenant.objects.get(id=tenant_id)
        serializer = TenantSerializer(tenant)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Tenant.DoesNotExist:
        return Response(
            {"detail": "Tenant not found."},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def update_tenant(request, tenant_id):
    """Super admin updates tenant details"""    
    try:
        tenant = Tenant.objects.get(id=tenant_id)
    except Tenant.DoesNotExist:
        return Response(
            {"detail": "Tenant not found."},
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = TenantSerializer(tenant, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def deactivate_tenant(request, tenant_id):
    """Super admin deactivates tenant (soft delete)"""
    if not is_super_admin(request.user):
        return Response(
            {"detail": "Only super admin can delete tenants."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        tenant = Tenant.objects.get(id=tenant_id)
    except Tenant.DoesNotExist:
        return Response(
            {"detail": "Tenant not found."},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Soft delete - just deactivate
    tenant.is_active = False
    tenant.status = 'inactive'
    tenant.save()
    
    return Response({"detail": "Tenant deactivated successfully."})


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsSuperAdmin])
def update_tenant_permissions(request, tenant_id):
    """Super admin updates tenant permissions"""
    if not is_super_admin(request.user):
        return Response(
            {"detail": "Only super admin can update tenant permissions."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        tenant = Tenant.objects.get(id=tenant_id)
    except Tenant.DoesNotExist:
        return Response(
            {"detail": "Tenant not found."},
            status=status.HTTP_404_NOT_FOUND
        )
    
    permission_codes = request.data.get('permission_codes', [])
    if not permission_codes:
        return Response(
            {"detail": "permission_codes is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    permissions = Permission.objects.filter(code__in=permission_codes, is_active=True)

    for permission in permissions:
        TenantPermission.objects.get_or_create(
            tenant=tenant,
            permission=permission,
            defaults={
                'granted_by': request.user,
                'is_active': True,
            },
        )

    return Response({
        "detail": "Tenant permissions updated successfully.",
        "permissions_assigned": list(permissions.values('code', 'name'))
    })

