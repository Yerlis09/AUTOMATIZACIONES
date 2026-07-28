from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.maximo.serializers import CINUMABListSerializer, CINUMListSerializer
from apps.maximo.services import maximo_api


class MaximoViewSet(viewsets.GenericViewSet):
    """
    Vista para gestionar endpoints de incidentes y ACBT en Maximo.
    Permite consultar incidentes recientes por CINUM y obtener información ACBT/BCBT.
    """

    def get_serializer_class(self):
        if self.action == "get_maximo_info_inc_view":
            return CINUMListSerializer
        else:
            # Caso por defecto para otras acciones
            return CINUMABListSerializer

    @action(detail=False, methods=["post"], url_path="incidents")
    def get_maximo_info_inc_view(self, request):
        """
        Endpoint: POST /maximo/api/incidents/

        Consulta los incidentes de tipo "FALLAS \\ PERFORMANCE" y "FALLAS \\ OUTAGE" de
        los ultimos 3 meses en Maximo para un conjunto de celdas (CINUMs).

        Request Body: {
            "cinums": [
                "CINUM_1_0_1",
                "CINUM_1_0_2"
            ]
        }

        Response:
            200 OK: [
            {
                "Articulo": str,          # Identificador de la celda (CINUM)
                "Ticket": str,            # ID del incidente en Maximo
                "Estado": str,            # Estado del ticket (ej. "ESCALADE")
                "Descripción": str,       # Descripción del incidente
                "Fecha Inicio": str,      # Fecha de afectación
                "Tipo": str,              # Tipo de incidente (ej. "FALLAS \\ PERFORMANCE"))
            },
        ]
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        response = maximo_api.get_info_maximo_inc(serializer.validated_data)
        if response is None:
            return Response({"detail": "not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(response, status=status.HTTP_200_OK)

    @action(detail=False, methods=["post"], url_path="acbt")
    def get_acbt_view(self, request):
        """
        Endpoint: POST /maximo/api/acbt/


        Request Body: {
            "cinums_voz": [
                "CINUM_1_0_1",
                "CINUM_1_0_2",
            ],
            "cinums_datos": [
                "CINUM_1_0_1",
                "CINUM_1_0_2",
            ]
        }
        Response:
            200 OK: [
            {
                "Semana": 18.0,
                "Celda": "TEST-1",
                "Servidora": "Datos",
                "Users RRC Conn (Avg)": 110.6,
                "Tph Cell DL (Mbps)": 13.9,
                "PRB DL Avail": 50.0,
                "PRB DL Used": 49.6,
                "CQI": 9.0,
                "Banda-BW": "850_10",
                "AC-BT": true,
                "BC-BT": false
            }
        ],
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        response = maximo_api.get_acbt_bcbt_info(serializer.validated_data)
        if response is None:
            return Response({"detail": "not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(response, status=status.HTTP_200_OK)
