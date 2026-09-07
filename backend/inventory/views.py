from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.db.models import F

from .models import Product, StockMovement
from .serializers import (
    ProductListSerializer,
    ProductCreateSerializer,
    ProductUpdateSerializer,
    StockMovementSerializer,
)
from core.permissions import HasWorkerPermission
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsTenantAdmin


class ProductViewSet(viewsets.ModelViewSet):
    """CRUD for products: list/create use list & create serializers; update uses update serializer."""

    queryset = Product.objects.all()
    # permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_view_stock'
    http_method_names = ['get', 'post', 'put', 'patch', 'delete', 'head', 'options']

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsTenantAdmin()]
        return [IsAuthenticated(), HasWorkerPermission()]

    def initial(self, request, *args, **kwargs):
        self.required_permission = 'can_view_stock'
        if self.action == 'stock_in':
            self.required_permission = 'can_record_stock_in'
        super().initial(request, *args, **kwargs)

    def get_queryset(self):
        return Product.objects.filter(tenant=self.request.user.tenant)

    def get_serializer_class(self):
        if self.action == 'create':
            return ProductCreateSerializer
        if self.action in ('update', 'partial_update'):
            return ProductUpdateSerializer
        return ProductListSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        return Response(
            ProductListSerializer(product).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        return Response(ProductListSerializer(product).data)

    @action(detail=True, methods=['post'], url_path='stock-in')
    def stock_in(self, request, pk=None):
        """Add whole cartons of stock to a product."""
        product = self.get_object()
        quantity = request.data.get('quantity')
        notes = request.data.get('notes', 'Stock in')

        if quantity is None:
            return Response({'error': 'quantity is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return Response({'error': 'quantity must be a number'}, status=status.HTTP_400_BAD_REQUEST)

        if quantity <= 0:
            return Response({'error': 'quantity must be positive'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            movement = StockMovement.objects.create(
                product=product,
                movement_type='stock_in',
                quantity=quantity,
                performed_by=request.user,
                tenant=request.user.tenant,
                notes=notes,
            )
            product.stock_quantity = F('stock_quantity') + quantity
            product.save(update_fields=['stock_quantity'])
            product.refresh_from_db()

        return Response({
            'product': ProductListSerializer(product).data,
            'movement': StockMovementSerializer(movement).data,
        })


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for StockMovement (read-only)."""

    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_view_stock'

    def get_queryset(self):
        qs = StockMovement.objects.filter(tenant=self.request.user.tenant).select_related(
            'product', 'performed_by'
        )
        product_id = self.request.query_params.get('product')
        if product_id:
            qs = qs.filter(product_id=product_id)
        return qs
