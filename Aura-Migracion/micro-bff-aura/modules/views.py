"""BFF views."""
from django.conf import settings
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from modules import api, responses, serializers


class RoutesViewset(viewsets.GenericViewSet):
    """
    Metodo para obtener las rutas de la API de Aura.
    """
    permission_classes = [AllowAny]

    def dispatch(self, request, *args, **kwargs):
        self.soc_api = api.SocAPI('')
        self.login_api = api.LoginAPI('')
        self.remdy_api = api.RemedyAPI('')
        self.maximo_api = api.MaximoAPI('')
        self.ims_api = api.ImsAPI('')
        self.coverage_api = api.CoverageAPI('')
        self.log_api = api.LogAPI('')
        return super().dispatch(request, *args, **kwargs)

    @swagger_auto_schema(
        security=[],
        responses={200: openapi.Response(
            description='Rutas de la API de Aura',
            schema=responses.RoutesResponseSerializer()
        )}
    )
    @action(detail=False, methods=['get'], url_path='routes')
    def get_routes(self, *args, **kwargs):
        """
        Entrega las rutas de los diferentes endpoints de la API de Aura.
        """
        routes = {
            'login': self.login_api.endpoints,
            'soc': self.soc_api.endpoints,
            'remedy': self.remdy_api.endpoints,
            'maximo': self.maximo_api.endpoints,
            'ims': self.ims_api.endpoints,
            'coverage': self.coverage_api.endpoints,
            'log': self.log_api.endpoints,
        }
        return Response(routes)


class SocRoutesViewset(viewsets.GenericViewSet):
    """Define el enrutamiento con la API de soc."""
    serializer_class = serializers.SocSerializer
    __module__ = 'soc'

    def dispatch(self, request, *args, **kwargs):
        self.soc_api = api.SocAPI(settings.MICRO_AURA_API.get("SOC", ""), request.headers)
        return super().dispatch(request, *args, **kwargs)

    def _handle_soc_action(self, request):
        """Enruta las acciones de la API de soc."""
        try:
            return self.soc_api.handle_endpoints(self.action, request.data)
        except ValueError as error:
            return Response({'error': str(error)}, status=400)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Detalles completos de datos',
            schema=responses.SocDetailsSerializer(many=True)
        )}
    )
    @action(detail=False, methods=['post'], url_path='details')
    def get_details(self, request, *args, **kwargs):
        """Obtene el detalle completo de datos."""
        return self._handle_soc_action(request)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Detalles completos de celdas',
            schema=responses.SocCellsSerializer(many=True)
        )}
    )
    @action(detail=False, methods=['post'], url_path='cells')
    def get_cells_data(self, request, *args, **kwargs):
        """Obtiene los nombres de las celdas."""
        return self._handle_soc_action(request)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Detalles completos de resumen',
            schema=responses.SocSummarySerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='summary')
    def get_summary(self, request, *args, **kwargs):
        """Obtiene el resumen completo de fallas."""
        return self._handle_soc_action(request)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Detalles completos de eventos y del dispositivo',
            schema=responses.SocDeviceEventsSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='device_events')
    def get_device_events(self, request, *args, **kwargs):
        """Obtiene el resumen de eventos y datos del dispositivo."""
        return self._handle_soc_action(request)


class LoginRoutesViewset(viewsets.GenericViewSet):
    """
    Define el enrutamiento con la API de login.
    """
    serializer_class = serializers.LoginSerializer
    permission_classes = [AllowAny]

    def dispatch(self, request, *args, **kwargs):
        self.login_api = api.LoginAPI(settings.MICRO_AURA_API.get("LOGIN", ""), request.headers)
        return super().dispatch(request, *args, **kwargs)

    @swagger_auto_schema(
        security=[],
        responses={200: openapi.Response(
            description='Detalle de login',
            schema=responses.LoginResponseSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='token')
    def token(self, request, *args, **kwargs):
        """Autentica el usuario dentro de aura."""
        return self.login_api.handle_endpoints(self.action, request.data)

    @swagger_auto_schema(
        security=[],
        request_body=serializers.RefreshTokenSerializer,
        responses={200: openapi.Response(
            description='Detalle de refresh token',
            schema=responses.RefreshTokenResponseSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='token/refresh')
    def refresh(self, request, *args, **kwargs):
        """Refresca el token de autenticación de un usuario de aura."""
        return self.login_api.handle_endpoints(self.action, request.data)


class RemedyRoutesViewset(viewsets.GenericViewSet):
    """
    Define el enrutamiento con la API de remedy.
    """
    serializer_class = serializers.RemedyGeneralSerializer
    __module__ = 'remedy'

    def dispatch(self, request, *args, **kwargs):
        self.remedy_api = api.RemedyAPI(settings.MICRO_AURA_API.get("REMEDY", ""), request.headers)
        return super().dispatch(request, *args, **kwargs)

    def _handle_remedy_action(self, request):
        """Enruta las acciones de la API de remedy."""
        try:
            return self.remedy_api.handle_endpoints(self.action, request.data)
        except ValueError as error:
            return Response({'error': str(error)}, status=400)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Respuesta de los incidentes de remedy',
            schema=responses.RemedyIncidentSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='info')
    def get_incident_info_view(self, request, *args, **kwargs):
        """Consulta la información completa de un incidente en Remedy."""
        return self._handle_remedy_action(request)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Respuesta de los incidentes de remedy',
            schema=responses.RemedyIncidentSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='summary')
    def summarize_incident_info_view(self, request, *args, **kwargs):
        """Devuelve un resumen procesado de la información de un incidente en Remedy."""
        return self._handle_remedy_action(request)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Respuesta de los incidentes de remedy',
            schema=responses.RemedyIncidentSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='status')
    def get_incident_status_view(self, request, *args, **kwargs):
        """Consulta únicamente el estado actual del incidente."""
        return self._handle_remedy_action(request)

    @swagger_auto_schema(
        request_body=serializers.RemedyAddNoteSerializer,
        responses={200: openapi.Response(
            description='Respuesta de la actualizacion de datos de remedy',
            schema=responses.RemedyAddResolveSerializer()
        )}
    )
    @action(detail=False, methods=['put'], url_path='note')
    def add_note_to_incident_view(self, request, *args, **kwargs):
        """Agrega una nota (Worklog) al incidente especificado en Remedy."""
        return self._handle_remedy_action(request)

    @swagger_auto_schema(
        request_body=serializers.RemedyResolveIncidentSerializer,
        responses={200: openapi.Response(
            description='Respuesta de la actualizacion de datos de remedy',
            schema=responses.RemedyAddResolveSerializer()
        )}
    )
    @action(detail=False, methods=['put'], url_path='resolve')
    def resolve_incident_view(self, request, *args, **kwargs):
        """
        Marca el incidente como resuelto en Remedy, asignando una nota y un motivo de resolución.
        """
        return self._handle_remedy_action(request)


class MaximoRoutesViewset(viewsets.GenericViewSet):
    """
    Define el enrutamiento con la API de maximo.
    """
    serializer_class = serializers.MaximoIncidentSerializer
    __module__ = 'maximo'

    def dispatch(self, request, *args, **kwargs):
        self.maximo_api = api.MaximoAPI(settings.MICRO_AURA_API.get("MAXIMO", ""), request.headers)
        return super().dispatch(request, *args, **kwargs)

    def _handle_maximo_action(self, request):
        """Enruta las acciones de la API de maximo."""
        try:
            return self.maximo_api.handle_endpoints(self.action, request.data)
        except ValueError as error:
            return Response({'error': str(error)}, status=400)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Respuesta de los incidentes de maximo',
            schema=responses.MaximoIncidentResponseSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='incidents')
    def get_maximo_info_inc_view(self, request, *args, **kwargs):
        """
        Consulta los incidentes de tipo "FALLAS \\ PERFORMANCE" y "FALLAS \\ OUTAGE" de
        los ultimos 3 meses en Maximo para un conjunto de celdas (CINUMs).
        """
        return self._handle_maximo_action(request)

    @swagger_auto_schema(
        request_body=serializers.MaximoACBTSerializer,
        responses={200: openapi.Response(
            description='Detalle de alta carga bajo throughput (ABCT) de Maximo',
            schema=responses.MaximoACBTResponseSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='acbt')
    def get_acbt_view(self, request, *args, **kwargs):
        """Consulta la información de alta carga bajo throughput (ABCT) de Maximo."""
        return self._handle_maximo_action(request)


class ImsRoutesViewset(viewsets.GenericViewSet):
    """
    Define el enrutamiento con la API de ims.
    """
    serializer_class = serializers.ImsSerializer
    __module__ = 'ims'

    def dispatch(self, request, *args, **kwargs):
        self.ims_api = api.ImsAPI(settings.MICRO_AURA_API.get("IMS", ""), request.headers)
        return super().dispatch(request, *args, **kwargs)

    def _handle_ims_action(self, request):
        """Enruta las acciones de la API de ims."""
        try:
            return self.ims_api.handle_endpoints(self.action, request.data)
        except ValueError as error:
            return Response({'error': str(error)}, status=400)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Detalle de la linea del ims',
            schema=responses.ImsResponseSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='summary')
    def summary(self, request, *args, **kwargs):
        """Consulta la informacion de IMS para un número celular."""
        return self._handle_ims_action(request)


class CoverageRoutesViewset(viewsets.GenericViewSet):
    """
    Define el enrutamiento con la API de coverage.
    """
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = serializers.CoverageSerializer
    __module__ = 'coverage'

    def dispatch(self, request, *args, **kwargs):
        self.coverage_api = api.CoverageAPI(settings.MICRO_AURA_API.get("COVERAGE", ""), request.headers)
        return super().dispatch(request, *args, **kwargs)

    def _handle_coverage_action(self, request):
        """Enruta las acciones de la API de coverage."""
        try:
            return self.coverage_api.handle_endpoints(self.action, request.data)
        except ValueError as error:
            return Response({'error': str(error)}, status=400)

    @swagger_auto_schema(
        consumes=["multipart/form-data"],
        responses={200: openapi.Response(
            description='Detalle de los datos de cobertura',
            schema=responses.CoverageResponseSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='process')
    def coverage_process(self, request, *args, **kwargs):
        """Consulta los datos de cobertura según una ubicación geográfica."""
        return self._handle_coverage_action(request)

class LogRoutesViewset(viewsets.GenericViewSet):
    """
    Define el enrutamiento con la API de log.
    """
    serializer_class = serializers.LogLoginCreateSerializer
    __module__ = 'log'

    def dispatch(self, request, *args, **kwargs):
        self.log_api = api.LogAPI(settings.MICRO_AURA_API.get("LOGIN", ""), request.headers)
        return super().dispatch(request, *args, **kwargs)

    def _handle_log_action(self, request):
        """Enruta las acciones de la API de log."""
        try:
            print("entro al handle log action")
            return self.log_api.handle_endpoints(self.action, request.data)
        except ValueError as error:
            return Response({'error': str(error)}, status=400)

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description='Detalle de la linea del log',
            schema=responses.UseLogInSerializer()
        )}
    )
    @action(detail=False, methods=['post'], url_path='log')
    def create_log(self, request, *args, **kwargs):
        """Consulta la informacion de log para un número celular."""
        print("entro al log viewset")
        return self._handle_log_action(request)