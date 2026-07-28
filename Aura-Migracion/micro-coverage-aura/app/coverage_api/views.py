from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from app.coverage_api.serializers import CoverageInputSerializer
from app.coverage_api.services.coverage_api import (
    build_dict_coords_file,
    generar_mapa_geoJson,
    process_site_by_and_coverage,
)


class CoverageProcessView(APIView):
    """
    Endpoint POST para procesar cobertura.
    """

    serializer_class = CoverageInputSerializer

    def post(self, request):
        try:
            serializer = CoverageInputSerializer(data=request.data)
            try:
                serializer.is_valid(raise_exception=True)
            except DRFValidationError as e:
                return Response(e.detail, status=status.HTTP_400_BAD_REQUEST)

            data = serializer.validated_data
            if data.get("file"):
                result = process_site_by_and_coverage(
                    build_dict_coords_file(data["file"], data["tech_list"])
                )
                return Response(result, status=200)
            else:
                geo_json = generar_mapa_geoJson(data["latitude"], data["longitude"])
                return Response(geo_json, status=200)

        except ValueError as ve:
            return Response({"error": str(ve)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
