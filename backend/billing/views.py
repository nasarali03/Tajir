from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import F
from django.utils import timezone

from .models import Bill, Payment
from .serializers import BillSerializer, PaymentSerializer
from .serializers_create import BillCreateSerializer
from rest_framework.permissions import IsAuthenticated
from core.permissions import HasWorkerPermission


class BillViewSet(viewsets.ModelViewSet):
    """ViewSet for Bill management."""

    queryset = Bill.objects.all()
    serializer_class = BillSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_create_bill'

    def get_queryset(self):
        qs = Bill.objects.filter(tenant=self.request.user.tenant).prefetch_related(
            'items__product', 'payments', 'customer', 'created_by'
        )
        user = self.request.user
        if user.role in ('tenant_admin',) or user.is_superuser:
            return qs
        try:
            if not user.worker_permission.can_view_all_bills:
                qs = qs.filter(created_by=user)
        except AttributeError:
            qs = qs.filter(created_by=user)
        return qs

    def get_serializer_class(self):
        if self.action == 'create':
            return BillCreateSerializer
        return BillSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        bill = serializer.save()
        bill = self.get_queryset().get(pk=bill.pk)
        return Response(
            BillSerializer(bill).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'], url_path='correction-request')
    def correction_request(self, request, pk=None):
        bill = self.get_object()

        if bill.status != 'confirmed':
            return Response(
                {'error': 'Can only request correction for confirmed bills'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if bill.created_by != request.user:
            return Response(
                {'error': 'Only the bill creator can request correction'},
                status=status.HTTP_403_FORBIDDEN,
            )

        notes = request.data.get('notes', '')
        correction_data = request.data.get('correction_data', {})

        bill.notes += (
            f'\n[CORRECTION REQUEST by {request.user.username} at '
            f'{timezone.now().isoformat()}]: {notes}\nData: {correction_data}'
        )
        bill.save(update_fields=['notes'])

        return Response({
            'message': 'Correction request submitted',
            'bill': BillSerializer(bill).data,
        })

    @action(detail=True, methods=['patch'], url_path='approve-correction')
    def approve_correction(self, request, pk=None):
        bill = self.get_object()

        if request.user.role != 'tenant_admin':
            return Response(
                {'error': 'Only tenant admins can approve corrections'},
                status=status.HTTP_403_FORBIDDEN,
            )

        approved = request.data.get('approved', False)
        if approved:
            bill.status = 'corrected'
            bill.notes += f'\n[CORRECTION APPROVED by {request.user.username}]'
        else:
            bill.status = 'confirmed'
            bill.notes += f'\n[CORRECTION REJECTED by {request.user.username}]'
        bill.save(update_fields=['status', 'notes'])

        return Response({
            'message': f'Correction {"approved" if approved else "rejected"}',
            'bill': BillSerializer(bill).data,
        })

    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        bill = self.get_object()

        if bill.outstanding_amount > 0:
            return Response(
                {'error': f'Cannot mark as paid. Outstanding amount: {bill.outstanding_amount}'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        bill.status = 'confirmed'
        bill.save(update_fields=['status'])

        return Response({'status': 'Bill marked as paid'})


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_create_bill'

    def get_queryset(self):
        return Payment.objects.filter(
            tenant=self.request.user.tenant
        ).select_related('customer', 'bill', 'received_by')
