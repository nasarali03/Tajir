from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError


class RequestCorrectionUseCase:
    """Bill creator requests a correction on a confirmed bill."""

    def execute(self, bill, notes, correction_data, request):
        if bill.status != 'confirmed':
            raise ValidationError({'error': 'Can only request correction for confirmed bills'})

        perm = getattr(request.user, 'worker_permission', None)
        if request.user.role == 'user' and not (perm and perm.can_request_correction):
            raise PermissionDenied({'error': 'You are not allowed to request corrections'})

        if bill.created_by != request.user:
            raise PermissionDenied({'error': 'Only the bill creator can request correction'})

        bill.notes += (
            f'\n[CORRECTION REQUEST by {request.user.username} at '
            f'{timezone.now().isoformat()}]: {notes}\nData: {correction_data}'
        )
        bill.status = 'pending'  # awaiting the tenant admin's decision
        bill.save(update_fields=['notes', 'status'])
        return bill
