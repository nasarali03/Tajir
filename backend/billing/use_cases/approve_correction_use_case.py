from rest_framework.exceptions import PermissionDenied, ValidationError


class ApproveCorrectionUseCase:
    """Tenant admin approves or rejects a pending correction request."""

    def execute(self, bill, approved, request):
        if request.user.role != 'tenant_admin':
            raise PermissionDenied({'error': 'Only tenant admins can approve corrections'})

        if bill.status != 'pending':
            raise ValidationError({'error': 'No pending correction request on this bill'})

        if approved:
            bill.status = 'corrected'
            bill.notes += f'\n[CORRECTION APPROVED by {request.user.username}]'
        else:
            bill.status = 'confirmed'
            bill.notes += f'\n[CORRECTION REJECTED by {request.user.username}]'
        bill.save(update_fields=['status', 'notes'])
        return bill
