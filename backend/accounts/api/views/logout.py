from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from ...use_cases.logout_use_case import LogoutUseCase


class LogoutView(APIView):
    """
    API view for user logout.
    Blacklists the refresh token to prevent further use.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle user logout.
        Expects refresh token in request body.
        """
        LogoutUseCase().execute(request.data.get('refresh'))
        return Response(
            {'detail': 'Successfully logged out.'},
            status=status.HTTP_200_OK
        )
