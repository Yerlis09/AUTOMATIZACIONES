from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

import soc.api as api
from micro_soc_aura.credentials.models import get_db_credentials
from soc.serializers import SocSerializer


class SocViewSet(viewsets.GenericViewSet):
    """
    A simple API view that returns a greeting message.
    """
    serializer_class = SocSerializer

    def dispatch(self, request, *args, **kwargs):
        """
        Override dispatch to handle the request and response.
        """
        self.soc_credentials = get_db_credentials('soc')
        return super().dispatch(request, *args, **kwargs)

    @action(detail=False, methods=['post'], url_path='details')
    def get_details(self, request):
        """
        Obtene el detalle completo de eventos y celdas.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        response = api.get_soc_complete_events(serializer.validated_data, self.soc_credentials)
        if not response:
            return Response({"detail": "No data found"}, status=404)
        return Response(response)

    @action(detail=False, methods=['post'], url_path='device_events')
    def get_device_events(self, request):
        """
        Obtiene el resumen de eventos y datos del dispositivo.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        response = api.get_soc_general_device_events(
            serializer.validated_data, self.soc_credentials)
        if not response or len(response.get('device', {}).keys()) <= 1:
            return Response({"detail": "No data found"}, status=404)
        return Response(response)

    @action(detail=False, methods=['post'], url_path='summary')
    def get_summary(self, request):
        """
        Obtiene el resumen completo de fallas.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        response = api.get_soc_summary_events(serializer.validated_data, self.soc_credentials)
        if not response:
            return Response({"detail": "No data found"}, status=404)
        return Response(response)

    @action(detail=False, methods=['post'], url_path='cells')
    def get_cells_data(self, request):
        """Obtiene los nombres de las celdas."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        response = api.get_soc_cells(serializer.validated_data, self.soc_credentials)
        if not response:
            return Response({"detail": "No data found"}, status=404)
        return Response(response)
