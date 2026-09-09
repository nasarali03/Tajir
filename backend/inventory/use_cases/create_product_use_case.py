from ..serializers import ProductCreateSerializer


class CreateProductUseCase:
    """Validates and creates a new product for the requesting user's tenant."""

    def execute(self, data, request):
        serializer = ProductCreateSerializer(data=data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        return serializer.save()
