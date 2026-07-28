# Create your tests here.
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from ...utils.load_file import load_fixture


class GetIncidentStatusRemedyTests(APITestCase):
    """Pruebas para el endpoint get_incident_status en la API de Remedy."""

    ENDPOINT = "/remedy/api/incident/status/"

    def setUp(self):
        """Configura el entorno de pruebas, incluyendo mocks y cargas útiles."""

        self.mock_remedy_data = load_fixture("expected_remedy_info_response.json")

        # Patching funciones que se usan dentro de la vista
        self.patcher_get_info = patch(
            "apps.remedy.views.remedy_get_info", return_value=self.mock_remedy_data
        )

        self.patcher_get_status = patch(
            "apps.remedy.views.remedy_get_status",
            return_value={"status": "success", "detail": None, "data": "Assigned"},
        )

        self.patcher_auth = patch(
            "apps.remedy.views.authenticate_with_remedy",
            return_value={"token_key": "fake-token"},
        )
        self.patcher_cred = patch(
            "apps.remedy.views.get_db_credentials",
            return_value={"REMEDY_GETINFO": "http://mocked.url"},
        )

        self.mock_info = self.patcher_get_info.start()
        self.mock_status = self.patcher_get_status.start()
        self.mock_auth = self.patcher_auth.start()
        self.mock_cred = self.patcher_cred.start()

    def tearDown(self):
        """
        Desmonta el entorno de pruebas deteniendo todos los parches activos.
        Este método se llama después de cada método de prueba para asegurar
        que cualquier parche aplicado durante la prueba se limpie correctamente.
        """
        patch.stopall()

    def test_200_get_status_success(self):
        """
        Prueba el endpoint get_incident_status con datos válidos.
        Verifica que el endpoint responde correctamente cuando se envía un incidente válido.
        Se asegura de que el código de estado HTTP sea 200 OK, el campo 'status' en la respuesta sea 'success'
        y que la función mock_status haya sido llamada una vez con los datos simulados de Remedy.
        """
        self.payload = {
            "incident": "INC000008558303",
        }
        response = self.client.post(self.ENDPOINT, data=self.payload)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            msg="get_incident_status did not respond with 200",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["status"], "success")
        self.mock_status.assert_called_once_with(data=self.mock_remedy_data)

    def test_400_get_status_incident_invalid(self):
        """
        Prueba el endpoint get_incident_status con un formato de incidente inválido.
        Verifica que el endpoint responde correctamente cuando se envía un incidente con un formato incorrecto.
        Se asegura de que el código de estado HTTP no sea 200 OK, que el campo 'incident' en la respuesta contenga el mensaje de error esperado
        y que la función mock_status no haya sido llamada, ya que la validación debe fallar antes de intentar obtener el estado del incidente.
        """
        response = self.client.post(
            self.ENDPOINT,
            data={
                "incident": "INC000008558303___",
            },
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["incident"], ["Incidente inválido"])
        self.mock_status.assert_not_called()

    def test_400_get_status_empty_incident(self):
        """
        Prueba el endpoint get_incident_status cuando el campo 'incident' está vacío.
        Verifica que el endpoint responde correctamente cuando se envía un incidente vacío.
        Se asegura de que el código de estado HTTP no sea 200 OK, que el campo 'incident' en la respuesta contenga el mensaje de error esperado
        y que la función mock_status no haya sido llamada, ya que la validación debe fallar antes de intentar obtener el estado del incidente.
        """
        response = self.client.post(
            self.ENDPOINT,
            data={
                "incident": "",
            },
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.json()["incident"], ["You must specify the incident ID."]
        )
        self.mock_status.assert_not_called()

    def test_400_get_status_empty_payload(self):
        """
        Prueba el endpoint get_incident_status cuando no se envía ningún dato en el payload.
        Verifica que el endpoint responde correctamente ante la ausencia total de datos.
        Se asegura de que el código de estado HTTP no sea 200 OK, que el campo 'incident' en la respuesta contenga el mensaje de error esperado
        ("This field is required.") y que la función mock_status no haya sido llamada, ya que la validación debe fallar antes de intentar obtener el estado del incidente.
        """
        response = self.client.post(
            self.ENDPOINT,
            data={},
            content_type="application/json",
        )
        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["incident"], ["This field is required."])
        self.mock_status.assert_not_called()
