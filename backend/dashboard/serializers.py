from rest_framework import serializers

from accounts.models import Tenant, User
from accounts.serializers.tenants import TenantSerializer
from billing.models import Bill
from inventory.models import Product


class TenantAdminSummarySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    email = serializers.EmailField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    phone_number = serializers.CharField(allow_blank=True, allow_null=True)


class DashboardTenantSerializer(TenantSerializer):
    admin = serializers.SerializerMethodField()

    class Meta(TenantSerializer.Meta):
        fields = TenantSerializer.Meta.fields + ['admin']

    def get_admin(self, obj):
        admin = obj.users.filter(role='tenant_admin').first()
        if not admin:
            return None
        return TenantAdminSummarySerializer(admin).data


class LowStockProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'category',
            'stock_quantity',
            'low_stock_threshold',
            'unit_type',
            'sell_price',
        ]


class RecentBillSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Bill
        fields = [
            'id',
            'customer_name',
            'created_by_name',
            'status',
            'total_amount',
            'paid_amount',
            'created_at',
        ]

    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name() or obj.created_by.username
        return ''


class SuperAdminDashboardSerializer(serializers.Serializer):
    stats = serializers.DictField()
    recent_tenants = DashboardTenantSerializer(many=True)


class TenantAdminDashboardSerializer(serializers.Serializer):
    stats = serializers.DictField()
    low_stock_products = LowStockProductSerializer(many=True)
    recent_bills = RecentBillSerializer(many=True)
    sales_feed = RecentBillSerializer(many=True)
