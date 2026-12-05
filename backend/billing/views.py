from rest_framework import mixins, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Bill, Payment
from .serializers import BillSerializer, PaymentSerializer
from .serializers_create import BillCreateSerializer
from .use_cases.list_bills_use_case import ListBillsUseCase
from .use_cases.create_bill_use_case import CreateBillUseCase
from .use_cases.request_correction_use_case import RequestCorrectionUseCase
from .use_cases.approve_correction_use_case import ApproveCorrectionUseCase
from .use_cases.mark_paid_use_case import MarkPaidUseCase
from .use_cases.list_payments_use_case import ListPaymentsUseCase
from rest_framework.permissions import IsAuthenticated
from core.permissions import HasWorkerPermission


class BillViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    """ViewSet for Bill management."""

    queryset = Bill.objects.all()
    serializer_class = BillSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_create_bill'
    # Bills are immutable (no PUT/PATCH/DELETE on the resource): changes go through correction requests.

    def get_queryset(self):
        return ListBillsUseCase().execute(self.request)

    def get_serializer_class(self):
        if self.action == 'create':
            return BillCreateSerializer
        return BillSerializer

    def create(self, request, *args, **kwargs):
        bill = CreateBillUseCase().execute(request.data, request)
        return Response(
            BillSerializer(bill).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'], url_path='correction-request')
    def correction_request(self, request, pk=None):
        bill = self.get_object()
        bill = RequestCorrectionUseCase().execute(
            bill,
            request.data.get('notes', ''),
            request.data.get('correction_data', {}),
            request,
        )
        return Response({
            'message': 'Correction request submitted',
            'bill': BillSerializer(bill).data,
        })

    @action(detail=True, methods=['patch'], url_path='approve-correction')
    def approve_correction(self, request, pk=None):
        bill = self.get_object()
        approved = request.data.get('approved', False)
        bill = ApproveCorrectionUseCase().execute(bill, approved, request)
        return Response({
            'message': f'Correction {"approved" if approved else "rejected"}',
            'bill': BillSerializer(bill).data,
        })

    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        bill = self.get_object()
        MarkPaidUseCase().execute(bill)
        return Response({'status': 'Bill marked as paid'})


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_create_bill'

    def get_queryset(self):
        return ListPaymentsUseCase().execute(self.request.user.tenant)
