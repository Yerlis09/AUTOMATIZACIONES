# Create your tests here.
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from ...utils.load_file import load_fixture


class SummarizeIncidentInfoRemedyTests(APITestCase):
    """Pruebas para el endpoint de resumen de incidentes Remedy."""

    ENDPOINT = "/remedy/api/incident/summary/"

    def setUp(self):
        """
        Configura el entorno de pruebas antes de cada test.
        - Carga datos simulados desde archivos de fixtures para las respuestas esperadas de información y resumen de Remedy.
        - Aplica parches (mocks) a las funciones externas utilizadas en la vista de Remedy:
            * remedy_get_info: Devuelve datos simulados de información.
            * summarize_incident_info: Devuelve datos simulados de resumen.
            * authenticate_with_remedy: Devuelve un token de autenticación simulado.
            * get_db_credentials: Devuelve credenciales simuladas para la base de datos.
        - Inicia los parches y almacena las referencias a los mocks para su uso en las pruebas.
        """

        self.mock_data_cruda = load_fixture("expected_remedy_info_response.json")
        self.mock_summarize_resp = load_fixture(
            "expected_remedy_summarize_response.json"
        )
        self.patcher_get_info = patch(
            "apps.remedy.views.remedy_get_info", return_value=self.mock_data_cruda
        )
        self.patcher_summarize = patch(
            "apps.remedy.views.summarize_incident_info",
            return_value=self.mock_summarize_resp,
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
        self.mock_summarize_info = self.patcher_summarize.start()
        self.mock_auth = self.patcher_auth.start()
        self.mock_cred = self.patcher_cred.start()

    def tearDown(self):
        """
        Desmonta el entorno de pruebas deteniendo todos los parches activos.
        Este método se llama después de cada método de prueba para asegurar
        que cualquier parche aplicado durante la prueba se limpie correctamente.
        """
        patch.stopall()

    def test_summary_200(self):
        """
        Prueba que verifica el comportamiento exitoso del endpoint de resumen de incidentes.
        Este test realiza una petición POST al endpoint especificado con un número de incidente,
        y valida que la respuesta tenga un código de estado HTTP 200, que el campo "status" en la
        respuesta sea "success", y que el método mock_summarize_info haya sido llamado una sola vez
        con los datos esperados.
        Escenario cubierto:
            - Resumen exitoso de la información de un incidente existente.
        """

        resp = self.client.post(self.ENDPOINT, data={"incident": "INC000008558303"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()["status"], "success")
        self.mock_summarize_info.assert_called_once_with(data=self.mock_data_cruda)

    def test_summary_400_invalid_incident(self):
        """
        Prueba que verifica el comportamiento del endpoint al recibir un incidente inválido.

        Este test envía una solicitud POST con un identificador de incidente inválido y comprueba que:
        - El código de estado de la respuesta no sea 200 OK.
        - El mensaje de error en la respuesta indique "Incidente inválido".
        - El método mock_summarize_info no sea llamado.
        """
        resp = self.client.post(self.ENDPOINT, data={"incident": "INC000008558303___"})
        self.assertNotEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()["incident"], ["Incidente inválido"])
        self.mock_summarize_info.assert_not_called()

    def test_summary_400_empty_incident(self):
        """
        Prueba que verifica el comportamiento del endpoint cuando se envía un incidente vacío.

        Este test realiza una petición POST al endpoint especificado con un campo "incident" vacío.
        Se espera que la respuesta no tenga un código de estado HTTP 200 OK, que el mensaje de error
        indique que se debe especificar el ID del incidente y que el método mock_summarize_info no sea llamado.
        """
        resp = self.client.post(self.ENDPOINT, data={"incident": ""})
        self.assertNotEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()["incident"], ["You must specify the incident ID."])
        self.mock_summarize_info.assert_not_called()

    def test_summary_400_empty_payload(self):
        """
        Prueba que verifica el comportamiento del endpoint cuando se envía un payload vacío.

        Asegura que la respuesta no sea exitosa (código de estado diferente a 200),
        que se retorne un mensaje de error indicando que el campo 'incident' es requerido,
        y que la función mock_summarize_info no sea llamada.
        """
        resp = self.client.post(self.ENDPOINT, data={})
        self.assertNotEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()["incident"], ["This field is required."])
        self.mock_summarize_info.assert_not_called()
