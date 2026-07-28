# Create your tests here.
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from ...utils.load_file import load_fixture


class GetInfoRemedyTests(APITestCase):
    """Pruebas para el endpoint get_info en la API de Remedy."""

    ENDPOINT = "/remedy/api/incident/info/"

    def setUp(self):
        """Configura el entorno de pruebas, incluyendo mocks y cargas útiles."""

        self.mock_response = load_fixture("expected_remedy_info_response.json")

        # Activar los mocks globales
        self.patcher_get_info = patch(
            "apps.remedy.views.remedy_get_info", return_value=self.mock_response
        )
        self.mock_get_info = self.patcher_get_info.start()

        self.patcher_auth = patch(
            "apps.remedy.views.authenticate_with_remedy",
            return_value={"token_key": "fake-token"},
        )
        self.patcher_cred = patch(
            "apps.remedy.views.get_db_credentials",
            return_value={"REMEDY_GETINFO": "http://mocked.url"},
        )

        self.mock_auth = self.patcher_auth.start()
        self.mock_cred = self.patcher_cred.start()

    def tearDown(self):
        """
        Desmonta el entorno de pruebas deteniendo todos los parches activos.
        Este método se llama después de cada método de prueba para asegurar
        que cualquier parche aplicado durante la prueba se limpie correctamente.
        """
        patch.stopall()

    def test_get_info_returns_200(self):
        """Prueba unitaria para el endpoint `get_info` del API de incidentes de Remedy.
        Este test verifica que, al enviar una solicitud POST con un incidente válido y un token válido,
        el endpoint responde correctamente con un código de estado HTTP 200 y con la respuesta esperada.
        Pasos que realiza la prueba:
        1. Define un payload con un número de incidente válido.
        2. Realiza una solicitud POST al endpoint `/remedy/api/incident/info/` con el payload.
        3. Verifica que el código de estado de la respuesta sea 200 (OK).
        4. Compara la respuesta real del endpoint con una respuesta simulada (`mock_response`) para asegurar que ambas coincidan exactamente.
        5. Verifica que el método `mock_get_info` haya sido llamado una sola vez con los parámetros esperados: el número de incidente, el token y las credenciales simuladas.
        Esta prueba asegura que el endpoint funcione correctamente bajo condiciones ideales y que la integración con el método de obtención de información esté correctamente implementada.
        """
        response = self.client.post(
            self.ENDPOINT,
            data={
                "incident": "INC000008558303",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            msg="get_info no respondió con 200",
        )

        actual_response = response.json()

        # Validar que ambas respuestas sean exactamente iguales
        self.assertDictEqual(
            actual_response,
            self.mock_response,
            msg="La respuesta no coincide exactamente con lo esperado",
        )

        self.mock_get_info.assert_called_once_with(
            incident="INC000008558303",
            token={"token_key": "fake-token"},
            cred={"REMEDY_GETINFO": "http://mocked.url"},
        )

    def test_get_info_returns_400_for_invalid_incident(self):
        """
        Prueba el endpoint get_info con un formato de incidente inválido.
        Esta prueba verifica que, al enviar un incidente con un formato incorrecto,
        el endpoint responde con un error adecuado y no llama al método de obtención de información.
        """
        response = self.client.post(
            self.ENDPOINT,
            data={
                "incident": "INC000008558303___",
            },
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["incident"], ["Incidente inválido"])
        self.mock_get_info.assert_not_called()

    def test_get_info_returns_400_for_empty_incident(self):
        """
        Prueba el endpoint get_info con un campo de incidente vacío.
        Esta prueba verifica que, al enviar un incidente vacío,
        el endpoint responde con un mensaje de error adecuado y no llama al método de obtención de información.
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
        self.mock_get_info.assert_not_called()

    def test_get_info_returns_400_for_empty_payload(self):
        """
        Prueba el endpoint get_info con un payload vacío.
        Esta prueba verifica que, al enviar un payload vacío,
        el endpoint responde con un mensaje de error adecuado indicando que el campo 'incident' es requerido,
        y que no se llama al método de obtención de información.
        """
        response = self.client.post(
            self.ENDPOINT,
            data={},
            content_type="application/json",
        )
        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["incident"], ["This field is required."])
        self.mock_get_info.assert_not_called()
