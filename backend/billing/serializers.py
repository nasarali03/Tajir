from rest_framework import serializers

from .models import Bill, BillItem, Payment


class BillItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = BillItem
        fields = [
            'id',
            'product',
            'product_name',
            'quantity',
            'unit_type',
            'unit_price',
            'total_price',
        ]
        read_only_fields = fields


class PaymentSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    received_by_name = serializers.CharField(source='received_by.username', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id',
            'bill',
            'customer_name',
            'amount',
            'received_by',
            'received_by_name',
            'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'customer_name', 'received_by_name']


class BillSerializer(serializers.ModelSerializer):
    items = BillItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    outstanding_amount = serializers.SerializerMethodField()

    class Meta:
        model = Bill
        fields = [
            'id',
            'customer',
            'customer_name',
            'items',
            'total_amount',
            'paid_amount',
            'outstanding_amount',
            'payments',
            'status',
            'whatsapp_sent',
            'notes',
            'created_by',
            'created_by_name',
            'created_at',
            'tenant',
        ]
        read_only_fields = fields

    def get_outstanding_amount(self, obj):
        return obj.outstanding_amount
