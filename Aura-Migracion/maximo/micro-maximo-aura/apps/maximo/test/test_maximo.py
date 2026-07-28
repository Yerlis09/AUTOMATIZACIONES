# Create your tests here.
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from apps.utils.load_file import load_fixture


class GetMaximoInfiIncident(APITestCase):
    """
    Pruebas unitarias para el endpoint `/maximo/api/incidents/`.
    Se validan respuestas exitosas, datos vacíos, listas vacías
    y valores inválidos usando mocks y fixtures.
    """

    ENDPOINT = "/maximo/api/incidents/"

    def setUp(self):
        """Configura el entorno de prueba, incluyendo mocks y cargas útiles."""
        self.mock_response = load_fixture("expected_maximo_incidents_response.json")
        # Mocks
        self.patcher_get_incident = patch(
            "apps.maximo.views.maximo_api.get_info_maximo_inc",
            return_value=self.mock_response,
        )

        self.mock_inc = self.patcher_get_incident.start()

    def tearDown(self):
        """
        Desmonta el entorno de pruebas deteniendo todos los parches activos.
        Este método se llama después de cada método de prueba para asegurar
        que cualquier parche aplicado durante la prueba se limpie correctamente.
        """
        # Detener los mocks al finalizar
        patch.stopall()

    def test_200_get_incident(self):
        """
        Prueba que verifica que la obtención de incidentes mediante el endpoint correspondiente retorna un código de estado HTTP 200.
        Envía un payload con una lista de CINUMS y valida que la respuesta sea exitosa y que el método mock_inc sea llamado una vez con el payload proporcionado.
        """
        self.payload = {
            "cinums": [
                "MLB_TVIC_510925_008",
                "ATL_BQA_OLIV_N501_Q181",
                "MLQ_TCAR_530310",
            ]
        }
        response = self.client.post(self.ENDPOINT, data=self.payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.mock_inc.assert_called_once_with(self.payload)

    def test_400_get_inc_with_empty_data(self):
        """
        Prueba que el endpoint no responde con un código 200 cuando se envía un payload vacío.
        - Configura el mock para que retorne None.
        - Envía una solicitud POST con datos vacíos al endpoint.
        - Verifica que el código de respuesta no sea 200.
        - Verifica que el mock de la función 'inc' no haya sido llamado.
        """
        self.mock_inc.return_value = None
        payload = {}
        response = self.client.post(self.ENDPOINT, data=payload)
        self.assertNotEqual(
            response.status_code, 200, "get_maximo_info no respondió con 200."
        )
        self.mock_inc.assert_not_called()

    def test_400_get_inc_with_empty_data_present_cinums(self):
        """
        Prueba que verifica que la función get_maximo_info no responde con un código 200 cuando se envía una lista vacía en el campo 'cinums'.
        Además, valida que el método mock_inc no sea llamado en este caso.
        """
        self.mock_inc.return_value = None
        response = self.client.post(self.ENDPOINT, data={"cinums": []})
        self.assertNotEqual(
            response.status_code, 200, "get_maximo_info no respondió con 200."
        )
        self.mock_inc.assert_not_called()

    def test_404_get_inc_with_invalid_cinums(self):
        """
        Prueba que verifica que la función get_maximo_info responde correctamente con un error 404
        cuando se envía un CINUM inválido en el payload.
        Se espera que el detalle de la respuesta sea "not found" y que el método mock_inc
        sea llamado una sola vez con el payload proporcionado.
        """
        self.mock_inc.return_value = None
        self.payload = {"cinums": ["MLQ_TCAR_530310____"]}
        response = self.client.post(self.ENDPOINT, data=self.payload)

        self.assertNotEqual(
            response.status_code, 200, "get_maximo_info no respondió con 200."
        )
        response_json = response.json()
        self.assertEqual(
            response_json["detail"],
            "not found",
            msg="El detalle no es el esperado",
        )
        self.mock_inc.assert_called_once_with(self.payload)

    def test_400_get_inc_with_empty_payload(self):
        """
        Prueba que verifica que la API responde correctamente con un error 400 cuando se envía un payload vacío.
        Se asegura de que el campo 'cinums' sea requerido y que el mock del método 'inc' no sea llamado.
        """
        self.mock_inc.return_value = None
        response = self.client.post(self.ENDPOINT, data={})

        self.assertNotEqual(
            response.status_code, 200, "get_maximo_info no respondió con 200."
        )
        response_json = response.json()
        self.assertEqual(
            response_json["cinums"],
            ["This field is required."],
            msg="El detalle no es el esperado",
        )
        self.mock_inc.assert_not_called()
