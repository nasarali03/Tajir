from ..models import WorkerPermission

WORKER_FLAGS = [
    'can_create_bill', 'can_view_all_bills', 'can_request_correction', 'can_view_stock',
    'can_record_stock_in', 'can_manage_customers', 'can_view_balances', 'can_view_reports',
]


class GetProfileUseCase:
    """Shapes the profile payload (identity, tenant, effective permissions) for the authenticated user."""

    def execute(self, user):
        tenant = user.tenant
        data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "phone_number": user.phone_number,
            "role": user.role,
            "is_active": user.is_active,
            "tenant": {"id": tenant.id, "name": tenant.name, "slug": tenant.slug} if tenant else None,
            "permissions": {},
        }
        if user.role == 'user':
            perm = WorkerPermission.objects.filter(user=user).first()
            data["permissions"] = {f: bool(getattr(perm, f, False)) for f in WORKER_FLAGS}
        elif user.role == 'tenant_admin':
            data["permissions"] = {f: True for f in WORKER_FLAGS}
        return data
