from ..models import Bill


class ListBillsUseCase:
    """Bills scoped to the tenant; workers see only their own unless permitted to view all."""

    def execute(self, request):
        qs = Bill.objects.filter(tenant=request.user.tenant).prefetch_related(
            'items__product', 'payments', 'customer', 'created_by'
        )
        qs = qs.order_by('-created_at', '-id')
        user = request.user
        if user.role in ('tenant_admin',) or user.is_superuser:
            return qs
        try:
            if not user.worker_permission.can_view_all_bills:
                qs = qs.filter(created_by=user)
        except AttributeError:
            qs = qs.filter(created_by=user)
        return qs
