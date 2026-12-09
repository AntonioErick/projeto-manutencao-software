import os

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from users.api.serializers import UserProfileExampleSerializer
from users.models import UserProfileExample


class UserProfileExampleViewSet(ModelViewSet):
    serializer_class = UserProfileExampleSerializer
    permission_classes = [AllowAny]
    queryset = UserProfileExample.objects.all()
    http_method_names = ["get", "put"]


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(_request):
    """Endpoint de verificação de status e versão da aplicação implantada."""
    return Response(
        {
            "status": "ok",
            "service": "projeto-manutencao-software",
            "version": "1.1.0",
        }
    )
