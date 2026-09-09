from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError

from ..models import StockMovement
from ..serializers import ProductListSerializer, StockMovementSerializer


class StockInUseCase:
    """Adds whole cartons of stock to a product and logs the movement."""

    def execute(self, product, quantity, notes, request):
        if quantity is None:
            raise ValidationError({'error': 'quantity is required'})

        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            raise ValidationError({'error': 'quantity must be a number'})

        if quantity <= 0:
            raise ValidationError({'error': 'quantity must be positive'})

        with transaction.atomic():
            movement = StockMovement.objects.create(
                product=product,
                movement_type='stock_in',
                quantity=quantity,
                performed_by=request.user,
                tenant=request.user.tenant,
                notes=notes or 'Stock in',
            )
            product.stock_quantity = F('stock_quantity') + quantity
            product.save(update_fields=['stock_quantity'])
            product.refresh_from_db()

        return {
            'product': ProductListSerializer(product).data,
            'movement': StockMovementSerializer(movement).data,
        }
