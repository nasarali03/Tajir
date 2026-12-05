from rest_framework import serializers
from ...models import WorkerPermission


class WorkerPermissionSerializer(serializers.ModelSerializer):
    """Serializer for WorkerPermission model"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = WorkerPermission
        fields = [
            'id',
            'user',
            'user_name',
            'user_email',
            'tenant',
            # Billing permissions
            'can_create_bill',
            'can_view_all_bills',
            'can_request_correction',
            # Stock permissions
            'can_view_stock',
            'can_record_stock_in',
            # Customer permissions
            'can_manage_customers',
            'can_view_balances',
            # Report permissions
            'can_view_reports',
            # Timestamps
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'user',
            'user_name',
            'user_email',
            'tenant',
            'created_at',
            'updated_at',
        ]


class WorkerPermissionUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating WorkerPermission flags"""
    
    class Meta:
        model = WorkerPermission
        fields = [
            # Billing permissions
            'can_create_bill',
            'can_view_all_bills',
            'can_request_correction',
            # Stock permissions
            'can_view_stock',
            'can_record_stock_in',
            # Customer permissions
            'can_manage_customers',
            'can_view_balances',
            # Report permissions
            'can_view_reports',
        ]