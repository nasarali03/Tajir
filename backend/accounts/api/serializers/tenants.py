from rest_framework import serializers
from ...models.tenant import Permission, Tenant, TenantPermission
from ...models.user import User
from django.db import transaction
from ...helpers.user_helpers import generate_username



class PermissionSerializer(serializers.ModelSerializer):
    """Serializer for the global permission catalogue."""

    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = Permission
        fields = ['id', 'code', 'name', 'description', 'category', 'category_display', 'is_active']
        read_only_fields = fields


class TenantPermissionSerializer(serializers.ModelSerializer):
    """Serializer for tenant permission assignments."""

    permission_code = serializers.CharField(source='permission.code', read_only=True)
    permission_name = serializers.CharField(source='permission.name', read_only=True)
    description = serializers.CharField(source='permission.description', read_only=True)

    class Meta:
        model = TenantPermission
        fields = [
            'id',
            'permission',
            'permission_code',
            'permission_name',
            'description',
            'is_active',
            'granted_at',
            'expires_at',
        ]


class TenantSerializer(serializers.ModelSerializer):
    """Serializer for Tenant model"""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    user_count = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Tenant
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'status',
            'status_display',
            'monthly_revenue',
            'is_active',
            'user_count',
            'permissions',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'slug',
            'created_at',
            'updated_at',
            'status_display',
            'user_count',
            'permissions',
        ]
    
    def get_user_count(self, obj):
        """Get count of users in the tenant"""
        return obj.users.filter(is_active=True).count()

    def get_permissions(self, obj):
        """Only return currently-active permission grants (revoked ones are hidden)."""
        active = obj.permissions.filter(is_active=True)
        return TenantPermissionSerializer(active, many=True).data


class TenantAdminUserSerializer(serializers.ModelSerializer):
    """Serializer for creating tenant admin user details."""
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password', 'phone_number']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate_email(self, value):
        """Validate that email is unique."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already in use.")
        return value


class CreateTenantSerializer(serializers.Serializer):
    """Serializer for creating a tenant with tenant admin and permissions."""
    
    # Tenant Details
    tenant_name = serializers.CharField(max_length=255, required=True)
    tenant_slug = serializers.SlugField(required=True)
    tenant_description = serializers.CharField(max_length=1000, required=False, allow_blank=True)
    
    # Tenant Admin Details
    admin_email = serializers.EmailField(required=True)
    admin_first_name = serializers.CharField(max_length=150, required=True)
    admin_last_name = serializers.CharField(max_length=150, required=True)
    admin_password = serializers.CharField(write_only=True, min_length=8, required=True)
    admin_phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    
    # Permissions
    permission_codes = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True
    )
    
    def validate_tenant_name(self, value):
        """Validate that tenant name is unique."""
        if Tenant.objects.filter(name=value).exists():
            raise serializers.ValidationError("A tenant with this name already exists.")
        return value
    
    def validate_tenant_slug(self, value):
        """Validate that tenant slug is unique."""
        if Tenant.objects.filter(slug=value).exists():
            raise serializers.ValidationError("A tenant with this slug already exists.")
        return value
    
    def validate_admin_email(self, value):
        """Validate that email is unique."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def validate(self, attrs):
        """Validate that generated username is unique."""
        admin_email = attrs.get('admin_email')
        if admin_email:
            username = generate_username(admin_email)
            if User.objects.filter(username=username).exists():
                raise serializers.ValidationError("Generated username already exists. Please try a different email.")
        return attrs
    
    def validate_admin_password(self, value):
        """Validate password strength."""
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        return value
    
    @transaction.atomic()
    def create(self, validated_data):
        """Create tenant, tenant admin, and assign permissions."""
        # Extract data
        tenant_name = validated_data['tenant_name']
        tenant_slug = validated_data['tenant_slug']
        tenant_description = validated_data.get('tenant_description', '')
        
        admin_email = validated_data['admin_email']
        admin_first_name = validated_data['admin_first_name']
        admin_last_name = validated_data['admin_last_name']
        admin_password = validated_data['admin_password']
        admin_phone_number = validated_data.get('admin_phone_number', '')
        permission_codes = validated_data.get('permission_codes', [])
        
        # Generate username from email
        username = generate_username(admin_email)
        
        # Create tenant
        tenant = Tenant.objects.create(
            name=tenant_name,
            slug=tenant_slug,
            description=tenant_description,
        )
        
        # Create tenant admin user
        admin_user = User.objects.create_user(
            email=admin_email,
            first_name=admin_first_name,
            last_name=admin_last_name,
            password=admin_password,
            phone_number=admin_phone_number,
            role='tenant_admin',
            tenant=tenant,
            username=username,
            is_tenant_admin=True
        )
        
        # Assign permissions if provided
        permissions_assigned = []
        if permission_codes:
            permissions = Permission.objects.filter(code__in=permission_codes, is_active=True)
            for permission in permissions:
                TenantPermission.objects.get_or_create(
                    tenant=tenant,
                    permission=permission,
                    defaults={
                        'granted_by': admin_user,
                        'is_active': True,
                    },
                )
            permissions_assigned = list(permissions.values('code', 'name'))
        
        return {
            'tenant': tenant,
            'tenant_admin': admin_user,
            'permissions': permissions_assigned
        }