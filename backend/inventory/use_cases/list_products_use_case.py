from ..models import Product


class ListProductsUseCase:
    """Queryset of products scoped to the given tenant."""

    def execute(self, tenant):
        return Product.objects.filter(tenant=tenant).order_by('name', 'id')
