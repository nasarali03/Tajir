from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Customer
from .serializers import CustomerSerializer
from .use_cases.list_customers_use_case import ListCustomersUseCase
from .use_cases.get_customer_ledger_use_case import GetCustomerLedgerUseCase
from .use_cases.record_customer_payment_use_case import RecordCustomerPaymentUseCase
from rest_framework.permissions import IsAuthenticated
from core.permissions import HasWorkerPermission


class CustomerViewSet(viewsets.ModelViewSet):
    """ViewSet for Customer management"""

    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated, HasWorkerPermission]
    required_permission = 'can_manage_customers'
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']  # no DELETE: cascades bills

    def initial(self, request, *args, **kwargs):
        if self.action in ('list', 'retrieve'):
            self.required_permission = 'can_create_bill'
        else:
            self.required_permission = 'can_manage_customers'
        super().initial(request, *args, **kwargs)

    def get_queryset(self):
        """Filter customers by tenant"""
        return ListCustomersUseCase().execute(self.request.user.tenant)

    @action(detail=True, methods=['get'], url_path='ledger')
    def ledger(self, request, pk=None):
        """Get customer's transaction ledger"""
        customer = self.get_object()
        ledger_entries = GetCustomerLedgerUseCase().execute(customer)
        return Response({
            'customer': CustomerSerializer(customer).data,
            'ledger': ledger_entries
        })

    @action(detail=True, methods=['post'], url_path='payment')
    def record_payment(self, request, pk=None):
        """Record a payment from customer"""
        customer = self.get_object()
        data = RecordCustomerPaymentUseCase().execute(
            customer,
            request.data.get('amount'),
            request.data.get('bill_id'),
            request.data.get('notes', ''),
            request,
        )
        return Response(data)
