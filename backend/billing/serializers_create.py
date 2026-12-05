from decimal import Decimal

from django.db import transaction
from django.db.models import F
from rest_framework import serializers

from customers.models import Customer
from inventory.models import Product, StockMovement
from .models import Bill, BillItem


def _normalize_unit_type(unit_type):
    if not unit_type:
        return 'single'
    value = str(unit_type).lower()
    if value in ('single', 'pack', 'carton'):
        return value
    mapping = {'single': 'single', 'pack': 'pack', 'carton': 'carton'}
    return mapping.get(value, 'single')


def _to_cartons_required(product, quantity, unit_type):
    qty = int(quantity)
    unit_type = _normalize_unit_type(unit_type)
    if unit_type == 'carton':
        return qty
    if unit_type == 'pack':
        return (qty + product.packs_per_carton - 1) // product.packs_per_carton
    return (qty + (product.units_per_pack * product.packs_per_carton) - 1) // (
        product.units_per_pack * product.packs_per_carton
    )


def _default_unit_price(product, unit_type):
    unit_type = _normalize_unit_type(unit_type)
    if unit_type == 'carton':
        return product.sell_price * product.packs_per_carton
    if unit_type == 'pack':
        return product.sell_price
    return product.sell_price / product.units_per_pack


class BillItemCreateSerializer(serializers.Serializer):
    product = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    unit_type = serializers.CharField(required=False, allow_blank=True)
    unit_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, allow_null=True, min_value=0
    )


class BillCreateSerializer(serializers.Serializer):
    customer = serializers.IntegerField()
    items = BillItemCreateSerializer(many=True)
    notes = serializers.CharField(required=False, allow_blank=True, default='')

    def validate_customer(self, value):
        tenant = self.context['request'].user.tenant
        try:
            return Customer.objects.get(id=value, tenant=tenant, is_active=True)
        except Customer.DoesNotExist:
            raise serializers.ValidationError('Customer not found.')

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        customer = validated_data.pop('customer')
        notes = validated_data.get('notes', '')
        request = self.context['request']
        tenant = request.user.tenant

        if not items_data:
            raise serializers.ValidationError({'items': 'At least one item is required.'})

        with transaction.atomic():
            bill = Bill.objects.create(
                customer=customer,
                tenant=tenant,
                created_by=request.user,
                notes=notes,
                status='confirmed',
                total_amount=Decimal('0'),
            )

            total_amount = Decimal('0')
            # Lock products in id order so concurrent bills cannot deadlock or oversell.
            for item_data in sorted(items_data, key=lambda i: i['product']):
                product_id = item_data['product']
                sale_qty = int(item_data['quantity'])
                unit_type = _normalize_unit_type(item_data.get('unit_type'))

                try:
                    product = Product.objects.select_for_update().get(
                        id=product_id, tenant=tenant, is_active=True
                    )
                except Product.DoesNotExist:
                    raise serializers.ValidationError(
                        {'items': f'Product {product_id} not found.'}
                    )

                cartons_required = _to_cartons_required(product, sale_qty, unit_type)
                if product.stock_quantity < cartons_required:
                    raise serializers.ValidationError({
                        'items': (
                            f'Insufficient stock for {product.name}. '
                            f'Available cartons: {product.stock_quantity}, requested cartons: {cartons_required}.'
                        )
                    })

                unit_price = item_data.get('unit_price')
                if unit_price is None:
                    unit_price = _default_unit_price(product, unit_type)
                else:
                    unit_price = Decimal(str(unit_price))

                line_total = Decimal(sale_qty) * unit_price

                BillItem.objects.create(
                    bill=bill,
                    product=product,
                    quantity=sale_qty,
                    unit_type=unit_type,
                    unit_price=unit_price,
                    total_price=line_total,
                )

                product.stock_quantity -= cartons_required
                product.save(update_fields=['stock_quantity'])

                StockMovement.objects.create(
                    product=product,
                    movement_type='sale',
                    quantity=-cartons_required,
                    performed_by=request.user,
                    tenant=tenant,
                    reference_bill=bill,
                    notes=f'Sale via bill #{bill.id}',
                )

                total_amount += line_total

            bill.total_amount = total_amount
            Customer.objects.filter(pk=customer.pk).update(
                outstanding_balance=F('outstanding_balance') + total_amount
            )
            bill.save(update_fields=['total_amount'])

            return bill
