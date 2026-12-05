from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Product, StockMovement
from .serializers import (
    ProductCreateSerializer,
    ProductListSerializer,
    ProductUpdateSerializer,
    StockMovementSerializer,
)
from .use_cases.list_products_use_case import ListProductsUseCase
from .use_cases.create_product_use_case import CreateProductUseCase
from .use_cases.update_product_use_case import UpdateProductUseCase
from .use_cases.stock_in_use_case import StockInUseCase
from .use_cases.list_stock_movements_use_case import ListStockMovementsUseCase
from core.permissions import HasWorkerPermission
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsTenantAdmin


class ProductViewSet(viewsets.ModelViewSet):
    """CRUD for products: list/create use list & create serializers; update uses update serializer."""

    queryset = Product.objects.all()
    required_permission = 'can_view_stock'
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']  # no DELETE: cascades bill items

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
        return ListProductsUseCase().execute(self.request.user.tenant)

    def get_serializer_class(self):
        if self.action == 'create':
            return ProductCreateSerializer
        if self.action in ('update', 'partial_update'):
            return ProductUpdateSerializer
        return ProductListSerializer

    def create(self, request, *args, **kwargs):
        product = CreateProductUseCase().execute(request.data, request)
        return Response(
            ProductListSerializer(product).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        product = UpdateProductUseCase().execute(instance, request.data, partial, request)
        return Response(ProductListSerializer(product).data)

    @action(detail=True, methods=['post'], url_path='stock-in')
    def stock_in(self, request, pk=None):
        """Add whole cartons of stock to a product."""
        product = self.get_object()
        data = StockInUseCase().execute(
            product,
            request.data.get('quantity'),
            request.data.get('notes'),
            request,
        )
        return Response(data)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for StockMovement (read-only)."""

    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_view_stock'

    def get_queryset(self):
        return ListStockMovementsUseCase().execute(
            self.request.user.tenant,
            self.request.query_params.get('product'),
        )
