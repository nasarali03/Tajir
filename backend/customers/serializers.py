from rest_framework import serializers
from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    """Serializer for Customer model with calculated fields"""
    
    outstanding_balance = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    available_credit = serializers.SerializerMethodField()
    
    def get_available_credit(self, obj):
        return obj.available_credit
    
    class Meta:
        model = Customer
        fields = [
            'id', 'name', 'phone', 'area', 'credit_limit',
            'outstanding_balance', 'available_credit', 'is_active',
            'created_at', 'tenant'
        ]
        read_only_fields = ['id', 'created_at', 'tenant', 'outstanding_balance', 'available_credit']
    
    def create(self, validated_data):
        """Set tenant from current user"""
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)