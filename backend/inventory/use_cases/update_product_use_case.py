from ..serializers import ProductUpdateSerializer


class UpdateProductUseCase:
    """Validates and updates an existing product (supports partial PATCH)."""

    def execute(self, instance, data, partial, request):
        serializer = ProductUpdateSerializer(
            instance, data=data, partial=partial, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        return serializer.save()
