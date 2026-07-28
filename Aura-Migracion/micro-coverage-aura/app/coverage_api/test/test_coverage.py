# app/coverage_api/tests/test_views.py
import json
from unittest.mock import ANY, patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase


class CoverageProcessViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse("coverage_process")

    def test_invalid_tech_list_returns_400(self):
        """Si tech_list no contiene al menos una tecnología válida devolvemos 400."""
        payload = {"tech_list": ["N"]}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # Esperamos que el error venga en la clave 'tech_list'
        self.assertIn("tech_list", response.data)

    @patch("app.coverage_api.views.build_dict_coords_file")
    @patch("app.coverage_api.views.process_coordinates")
    def test_file_path_success(self, mock_process, mock_build_dict):
        """
        Cuando se envía un archivo válido + tech_list, se llama a build_dict_coords_file
        y luego a process_coordinates, devolviendo su resultado con 200.
        """
        # Preparar mocks
        dummy_dict = {
            "coords": {"item1": {"latitude": 1, "longitude": 2}},
            "tech_list": ["LTE"],
        }
        dummy_result = [{"key": "item1", "LTE_coverage": "OK"}]
        mock_build_dict.return_value = dummy_dict
        mock_process.return_value = dummy_result

        # Montamos un CSV de prueba en memoria
        csv_content = b"Lat,Long\n1,2\n"
        fake_file = SimpleUploadedFile("test.csv", csv_content, content_type="text/csv")
        data = {"file": fake_file, "tech_list": json.dumps(["LTE"])}
        response = self.client.post(self.url, data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, dummy_result)

        mock_build_dict.assert_called_once_with(ANY, ["LTE"])
        mock_process.assert_called_once_with(dummy_dict)

    @patch("app.coverage_api.views.generar_mapa_geoJson")
    def test_coords_path_success(self, mock_geojson):
        """
        Cuando no se envía archivo, pero sí lat/lon, se llama a generar_mapa_geoJson.
        """
        dummy_geojson = {
            "type": "FeatureCollection",
            "features": [],
            "coverage_message": None,
        }
        mock_geojson.return_value = dummy_geojson

        payload = {"latitude": 3.5, "longitude": -73.7}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, dummy_geojson)
        mock_geojson.assert_called_once_with(3.5, -73.7)

    @patch("app.coverage_api.views.build_dict_coords_file")
    def test_build_dict_raises_value_error(self, mock_build_dict):
        """
        Si build_dict_coords_file lanza ValueError, devolvemos 400 con el mensaje.
        """
        mock_build_dict.side_effect = ValueError("El archivo no contiene coordenadas")
        file_content = b"header1,header2\n"  # CSV con headers pero sin coordenadas
        fake_file = SimpleUploadedFile(
            "test.csv", file_content, content_type="text/csv"
        )
        data = {"tech_list": json.dumps(["LTE"]), "file": fake_file}
        response = self.client.post(self.url, data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data, {"error": "El archivo no contiene coordenadas"})

    @patch("app.coverage_api.views.generar_mapa_geoJson")
    def test_unexpected_exception_returns_500(self, mock_geojson):
        """
        Cualquier excepción no esperada debe traducirse en un 500 genérico.
        """
        mock_geojson.side_effect = RuntimeError("boom")
        payload = {"latitude": 1.0, "longitude": 1.0}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        # Aquí devolvemos el mensaje crudo de la excepción según tu vista
        self.assertEqual(response.data, {"error": "boom"})

    def test_input_empty_returns_400(self):
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # Verifica mensaje según tu view/serializer
        self.assertIn("Debe enviar coordenadas", str(response.data))

    def test_input_invalid_returns_400(self):
        payload = {"latitude": "no_es_float", "longitude": -73.7}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("latitude", response.data)

    def test_tech_list_empty_returns_400(self):
        payload = {"tech_list": json.dumps([])}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("tech_list", response.data)
