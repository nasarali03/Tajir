from rest_framework import serializers

from .models import Product, StockMovement

PRODUCT_WRITE_FIELDS = [
    'name',
    'category',
    'unit_type',
    'units_per_pack',
    'packs_per_carton',
    'buy_price',
    'sell_price',
    'stock_quantity',
    'low_stock_threshold',
    'is_active',
]


class ProductWriteMixin:
    """Shared validation for create and update serializers."""

    def validate_product_fields(self, attrs):
        unit_type = attrs.get('unit_type')
        if unit_type is not None and unit_type not in dict(Product.UNIT_CHOICES):
            raise serializers.ValidationError({
                'unit_type': 'Only pack and carton are supported for products.',
            })

        units_per_pack = attrs.get('units_per_pack')
        if units_per_pack is not None and units_per_pack <= 0:
            raise serializers.ValidationError({
                'units_per_pack': 'Units per pack must be greater than 0.',
            })

        packs_per_carton = attrs.get('packs_per_carton')
        if packs_per_carton is not None and packs_per_carton <= 0:
            raise serializers.ValidationError({
                'packs_per_carton': 'Packs per carton must be greater than 0.',
            })

        buy_price = attrs.get('buy_price')
        if buy_price is not None and buy_price < 0:
            raise serializers.ValidationError({
                'buy_price': 'Buy price must be greater than or equal to 0.',
            })

        sell_price = attrs.get('sell_price')
        if sell_price is not None and sell_price < 0:
            raise serializers.ValidationError({
                'sell_price': 'Sell price must be greater than or equal to 0.',
            })

        stock_quantity = attrs.get('stock_quantity')
        if stock_quantity is not None and stock_quantity < 0:
            raise serializers.ValidationError({
                'stock_quantity': 'Stock quantity must be greater than or equal to 0 and is stored in cartons.',
            })

        low_stock_threshold = attrs.get('low_stock_threshold')
        if low_stock_threshold is not None and low_stock_threshold < 0:
            raise serializers.ValidationError({
                'low_stock_threshold': 'Low stock threshold must be greater than or equal to 0 and is stored in cartons.',
            })

        return attrs

    def validate(self, attrs):
        return self.validate_product_fields(attrs)


class ProductListSerializer(serializers.ModelSerializer):
    """Read-only serializer for listing and retrieving products."""

    buy_price_per_unit = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    sell_price_per_unit = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    buy_price_per_carton = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    sell_price_per_carton = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'category',
            'unit_type',
            'units_per_pack',
            'packs_per_carton',
            'buy_price',
            'sell_price',
            'buy_price_per_unit',
            'sell_price_per_unit',
            'buy_price_per_carton',
            'sell_price_per_carton',
            'stock_quantity',
            'low_stock_threshold',
            'is_active',
            'created_at',
            'tenant',
        ]
        read_only_fields = fields


class ProductCreateSerializer(ProductWriteMixin, serializers.ModelSerializer):
    """Serializer for creating a product."""

    class Meta:
        model = Product
        fields = PRODUCT_WRITE_FIELDS
        extra_kwargs = {
            'category': {'required': False, 'allow_blank': True},
            'is_active': {'default': True},
            'stock_quantity': {'default': 0},
            'low_stock_threshold': {'default': 10},
        }

    def create(self, validated_data):
        validated_data['tenant'] = self.context['request'].user.tenant
        return Product.objects.create(**validated_data)


class ProductUpdateSerializer(ProductWriteMixin, serializers.ModelSerializer):
    """Serializer for updating a product (supports partial PATCH)."""

    class Meta:
        model = Product
        fields = PRODUCT_WRITE_FIELDS
        extra_kwargs = {
            field: {'required': False}
            for field in PRODUCT_WRITE_FIELDS
        }

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class StockMovementSerializer(serializers.ModelSerializer):
    """Serializer for StockMovement model."""

    product_name = serializers.CharField(source='product.name', read_only=True)
    performed_by_name = serializers.CharField(source='performed_by.username', read_only=True)

    class Meta:
        model = StockMovement
        fields = [
            'id',
            'product',
            'product_name',
            'movement_type',
            'quantity',
            'performed_by',
            'performed_by_name',
            'notes',
            'created_at',
            'tenant',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'tenant',
            'product_name',
            'performed_by_name',
        ]

    def create(self, validated_data):
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['performed_by'] = self.context['request'].user
        return super().create(validated_data)
