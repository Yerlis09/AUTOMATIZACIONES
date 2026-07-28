from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.remedy.models import get_db_credentials
from apps.remedy.serializers import (
    AddNoteSerializer,
    RemedyGeneralSerializer,
    ResolveIncidentSerializer,
)
from apps.remedy.services.app_status import *
from apps.remedy.services.remedy_api import *


class RemedyViewSet(viewsets.GenericViewSet):

    def get_serializer_class(self):
        """
        Returns the appropriate serializer class based on the current action.

        This method checks the value of `self.action` and returns the corresponding serializer class for each supported action:
            - "get_auth_token_view": Returns `RemedyAuthSerializer`
            - "get_incident_info_view": Returns `RemedyGeneralSerializer`
            - "add_note_to_incident_view": Returns `AddNoteSerializer`
            - "resolve_incident_view": Returns `ResolveIncidentSerializer`
            - "get_status_view": Returns `RemedyGeneralSerializer`
            - "parse_incident_info_view": Returns `RemedyGeneralSerializer`

        Raises:
            AssertionError: If no serializer is defined for the given action.
        """
        if self.action == "add_note_to_incident_view":
            return AddNoteSerializer
        elif self.action == "resolve_incident_view":
            return ResolveIncidentSerializer
        else:
            # Default case for other actions
            return RemedyGeneralSerializer

    def dispatch(self, request, *args, **kwargs):
        """
        Sobrescribe el método dispatch para autenticar con Remedy antes de manejar la solicitud.

        Intenta obtener las credenciales de Remedy y autenticarse, guardando el token y las credenciales
        como variables de instancia. Si la autenticación falla, almacena el mensaje de excepción y establece
        credenciales y token en None. Luego continúa con el proceso estándar de dispatch.

        Args:
            request: El objeto de solicitud HTTP.
            *args: Lista de argumentos de longitud variable.
            **kwargs: Argumentos de palabra clave arbitrarios.

        Returns:
            HttpResponse: La respuesta generada por el método dispatch del padre.
        """
        try:
            self.remedy_credentials = get_db_credentials("remedy")
            self.remedy_token = authenticate_with_remedy(self.remedy_credentials)
        except Exception as e:
            self.remedy_credentials = None
            self.remedy_token = None
            self.dispatch_exception = str(e)
        return super().dispatch(request, *args, **kwargs)

    @action(detail=False, methods=["post"], url_path="incident/info")
    def get_incident_info_view(self, request):
        """
        Endpoint: POST /remedy/api/incident/info/

        Consulta la información completa de un incidente en Remedy.

        Request Body:
            {
                "incident": str
            }
        Response:
            200 OK: {"data": dict}
            400 Bad Request: {"error": str}
            500 Internal Server Error: {"error": str}
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Si hubo un error durante la inicialización, retorna el error
        if hasattr(self, "dispatch_exception"):
            return Response(
                {"status": "init error", "detail": self.dispatch_exception}, status=500
            )
        response = remedy_get_info(
            **serializer.validated_data,
            token=self.remedy_token,
            cred=self.remedy_credentials,
        )
        if response.get("status") != "success":
            http_status = HTTP_MAP.get(response["status"], 500)
            return Response(response, status=http_status)

        return Response(response, 200)

    @action(detail=False, methods=["put"], url_path="incident/note")
    def add_note_to_incident_view(self, request):
        """
        Endpoint: PUT /remedy/api/incident/note/

        Agrega una nota (Worklog) al incidente especificado en Remedy.

        Request Body:
            {
                "incident": str,
                "note": str
            }
        Response:
            200 OK: {"message": str}
            400 Bad Request: {"error": str}
            500 Internal Server Error: {"error": str}
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Si hubo un error durante la inicialización, retorna el error
        if hasattr(self, "dispatch_exception"):
            return Response(
                {"status": "init error", "detail": self.dispatch_exception}, status=500
            )
        response = remedy_add_note(
            serializer.validated_data,
            token=self.remedy_token,
            cred=self.remedy_credentials,
        )
        if response.get("status") != "success":
            http_status = HTTP_MAP.get(response["status"], 500)
            return Response(response, status=http_status)

        return Response(response, 200)

    @action(detail=False, methods=["put"], url_path="incident/resolve")
    def resolve_incident_view(self, request):
        """
        Endpoint: PUT /remedy/api/incident/resolve/

        Marca el incidente como resuelto en Remedy, asignando una nota y un motivo de resolución.

        Request Body:
            {
                "incident": str,
                "resolution_note": str,
                "reason": str
            }
        Response:
            200 OK: {"message": str}
            400 Bad Request: {"error": str}
            500 Internal Server Error: {"error": str}
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Si hubo un error durante la inicialización, retorna el error
        if hasattr(self, "dispatch_exception"):
            return Response(
                {"status": "init error", "detail": self.dispatch_exception}, status=500
            )
        response = remedy_resolve_inc(
            serializer.validated_data,
            token=self.remedy_token,
            cred=self.remedy_credentials,
        )
        if response.get("status") != "success":
            http_status = HTTP_MAP.get(response["status"])
            return Response(response, status=http_status)

        return Response(response, 200)

    @action(detail=False, methods=["post"], url_path="incident/status")
    def get_incident_status_view(self, request):
        """
        Endpoint: POST /remedy/api/incident/status/

        Consulta únicamente el estado actual del incidente.

        Request Body:
            {
                "incident": str
            }
        Response:
            200 OK: {"status": str}
            400 Bad Request: {"error": str}
            500 Internal Server Error: {"error": str}
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Si hubo un error durante la inicialización, retorna el error
        if hasattr(self, "dispatch_exception"):
            return Response(
                {"status": "init error", "detail": self.dispatch_exception}, status=500
            )
        data = remedy_get_info(
            **serializer.validated_data,
            token=self.remedy_token,
            cred=self.remedy_credentials,
        )
        response = remedy_get_status(data=data)
        if response.get("status") != "success":
            http_status = HTTP_MAP.get(response["status"], 500)
            return Response(response, status=http_status)

        return Response(response, 200)

    @action(detail=False, methods=["post"], url_path="incident/summary")
    def summarize_incident_info_view(self, request):
        """
        Endpoint: POST /remedy/api/incident/summary/

        Devuelve un resumen procesado de la información de un incidente en Remedy.

        Request Body:
            {
            "incident": str
            }
        Response:
            200 OK: {"data": dict}         # Resumen del incidente
            400 Bad Request: {"error": str}
            500 Internal Server Error: {"error": str}
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Si hubo un error durante la inicialización, retorna el error
        if hasattr(self, "dispatch_exception"):
            return Response(
                {"status": "init error", "detail": self.dispatch_exception}, status=500
            )
        data = remedy_get_info(
            **serializer.validated_data,
            token=self.remedy_token,
            cred=self.remedy_credentials,
        )
        # Parsea el resultado de remedy_get_info
        response = summarize_incident_info(data=data)
        if response.get("status") != "success":
            http_status = HTTP_MAP.get(response["status"], 500)
            return Response(response, status=http_status)

        return Response(response, 200)
