from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from accounts.models.user import User
from accounts.serializers.user import CreateUserSerializer
from core.permissions import IsTenantAdmin
from django.contrib.auth import get_user_model

User = get_user_model()

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def create_user(request):
    """
    Tenant admin creates a new regular user.
    """
    # 1. Quick role guard (Note: If IsTenantAdmin permission class is properly 
    # implemented, this check might even be redundant, but keeping it safe!)
    if request.user.role != 'tenant_admin':
        return Response(
            {"detail": "Only tenant admins can create users."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # 2. Let the serializer parse and validate incoming data
    serializer = CreateUserSerializer(data=request.data)
    
    # 3. Trigger validation (This runs your unique email/username checks automatically)
    if serializer.is_valid():
        # Extra rule check: Ensure the role provided is strictly 'user'
        if serializer.validated_data.get('role') != 'user':
            return Response(
                {"detail": "Role must be 'user'."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 4. Save the user. Pass the tenant_id from the admin making the request
        # so the new user is linked to the correct tenant.
        user = serializer.save(tenant_id=request.user.tenant_id)
        
        # Return the serialized data of the newly created user
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    # If validation fails, return the specific errors (e.g. "Email already exists")
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def list_users(request):
    """Tenant admin lists all users in their tenant"""
    if not request.user.role == 'tenant_admin':
        return Response(
            {"detail": "Only tenant admins can list users."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    users = User.objects.filter(tenant=request.user.tenant).values(
        'id', 'username', 'first_name', 'last_name', 'role', 'phone_number', 'is_active'
    )
    
    return Response({"users": list(users)})


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def update_user(request, user_id):
    """Tenant admin updates user details"""
    if not request.user.role == 'tenant_admin':
        return Response(
            {"detail": "Only tenant admins can update users."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        user = User.objects.get(id=user_id, tenant=request.user.tenant)
    except User.DoesNotExist:
        return Response(
            {"detail": "User not found."},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Update allowed fields
    allowed_fields = ['first_name', 'last_name', 'phone', 'is_active']
    for field in allowed_fields:
        if field in request.data:
            setattr(user, field, request.data[field])
    
    user.save()
    
    return Response({
        "message": "User updated successfully.",
        "user": {
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "phone": user.phone,
            "is_active": user.is_active
        }
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsTenantAdmin])
def delete_user(request, user_id):
    """Tenant admin deactivates user (soft delete)"""
    if not request.user.role == 'tenant_admin':
        return Response(
            {"detail": "Only tenant admins can delete users."},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        user = User.objects.get(id=user_id, tenant=request.user.tenant)
    except User.DoesNotExist:
        return Response(
            {"detail": "User not found."},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Prevent deleting self
    if user == request.user:
        return Response(
            {"detail": "Cannot delete your own account."},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Soft delete
    user.is_active = False
    user.save()
    
    return Response({"detail": "User deactivated successfully."})