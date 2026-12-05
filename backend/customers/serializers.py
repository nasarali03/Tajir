from django.utils import timezone
from rest_framework import serializers
from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    """Serializer for Customer model with calculated fields"""
    
    outstanding_balance = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    available_credit = serializers.SerializerMethodField()
    days_overdue = serializers.SerializerMethodField()
    
    def get_available_credit(self, obj):
        return obj.available_credit

    def get_days_overdue(self, obj):
        oldest = getattr(obj, 'oldest_unpaid_at', None)  # annotated by ListCustomersUseCase
        return (timezone.now() - oldest).days if oldest else 0
    
    class Meta:
        model = Customer
        fields = [
            'id', 'name', 'phone', 'area', 'credit_limit',
            'outstanding_balance', 'available_credit', 'days_overdue', 'is_active',
            'created_at', 'tenant'
        ]
        read_only_fields = ['id', 'created_at', 'tenant', 'outstanding_balance', 'available_credit', 'days_overdue']
    
    def validate_phone(self, value):
        tenant = self.context['request'].user.tenant
        qs = Customer.objects.filter(tenant=tenant, phone=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError('A customer with this phone number already exists.')
        return value

    def create(self, validated_data):
        """Set tenant from current user"""
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)