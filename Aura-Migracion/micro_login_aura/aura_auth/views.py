"""Auth views."""
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

from aura_auth.api import get_api_token
from aura_auth.serializers import CustomTokenObtainPairSerializer
from config.credentials.models import get_db_credentials


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Metodo customizado para la obtencion de los token JWT.
    """
    serializer_class = CustomTokenObtainPairSerializer

    def dispatch(self, request, *args, **kwargs):
        """
        Se obteinen las variables necesarias para consumir las apis de autenticacion.
        """
        self.auth_credentials = get_db_credentials('aura_auth')
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        """
        Endpoint: POST /api/token/

        Autentica el usuario dentro de aura.
        Antes del post se consumen las apis de autenticacion.

        Request Body:
            {
                "username": str,
                "password": str
            }
        Response:
            200 OK: {
                "access": str,
                "refresh": str,
                "access_token_type": str,
                "access_token_expires_in": int,
                "access_token_expires_at": datetime,
                "scopes": list
            }
            401 Unauthorized: {"error": str}
        """
        token = get_api_token(self.auth_credentials)
        context = {
            'token': token,
            'auth_credentials': self.auth_credentials
        }
        serializer = self.get_serializer(data=request.data, context=context)

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as error:
            raise InvalidToken(error.args[0])

        return Response(serializer.validated_data, status=200)
