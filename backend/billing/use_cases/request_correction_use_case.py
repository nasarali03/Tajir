from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError


class RequestCorrectionUseCase:
    """Bill creator requests a correction on a confirmed bill."""

    def execute(self, bill, notes, correction_data, request):
        if bill.status != 'confirmed':
            raise ValidationError({'error': 'Can only request correction for confirmed bills'})

        if bill.created_by != request.user:
            raise PermissionDenied({'error': 'Only the bill creator can request correction'})

        bill.notes += (
            f'\n[CORRECTION REQUEST by {request.user.username} at '
            f'{timezone.now().isoformat()}]: {notes}\nData: {correction_data}'
        )
        bill.save(update_fields=['notes'])
        return bill
