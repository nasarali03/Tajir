from ..serializers_create import BillCreateSerializer
from .list_bills_use_case import ListBillsUseCase


class CreateBillUseCase:
    """Validates and creates a bill (stock deduction + movement logging happens in the serializer)."""

    def execute(self, data, request):
        serializer = BillCreateSerializer(data=data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        bill = serializer.save()
        return ListBillsUseCase().execute(request).get(pk=bill.pk)
