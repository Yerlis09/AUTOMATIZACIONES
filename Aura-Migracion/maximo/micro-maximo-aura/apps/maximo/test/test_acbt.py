# Create your tests here.
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from apps.utils.load_file import load_fixture


class GetACBTMaximo(APITestCase):
    """
    Pruebas unitarias para el endpoint `/maximo/api/acbt/`.
    Se validan respuestas exitosas, datos vacíos, listas vacías
    y valores inválidos usando mocks y fixtures.
    """

    ENDPOINT = "/maximo/api/acbt/"

    def setUp(self):
        """Configura el entorno de prueba, incluyendo mocks y cargas útiles."""

        self.mock_response = load_fixture("expected_get_acbt_response.json")
        # Mocks
        self.patcher_get_acbt = patch(
            "apps.maximo.views.maximo_api.get_acbt_bcbt_info",
            return_value=self.mock_response,
        )

        self.mock_acbt = self.patcher_get_acbt.start()

    def tearDown(self):
        """
        Desmonta el entorno de pruebas deteniendo todos los parches activos.
        Este método se llama después de cada método de prueba para asegurar
        que cualquier parche aplicado durante la prueba se limpie correctamente.
        """
        # Detener los mocks al finalizar
        patch.stopall()

    def test_200_get_acbt(self):
        """
        Prueba que una solicitud POST al endpoint con un payload válido retorna un estado 200 OK,
        y verifica que el método mock_acbt sea llamado una vez con el payload proporcionado.
        """

        self.payload = {
            "cinums_datos": [
                "MLL_TPAS_540094_005",
                "L_PAS-420034_002",
                "L_PAS-420034_109",
            ]
        }
        response = self.client.post(self.ENDPOINT, data=self.payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.mock_acbt.assert_called_once_with(self.payload)

    def test_400_get_acbt_with_empty_data(self):
        """
        Prueba que verifica que la función get_maximo_info no responde con un código 200
        cuando se envían datos vacíos en la solicitud POST al endpoint correspondiente.
        Se asegura que el mock de acbt es llamado una sola vez con el payload vacío.
        """

        self.mock_acbt.return_value = None
        self.payload = {}
        response = self.client.post(self.ENDPOINT, data=self.payload)
        self.assertNotEqual(
            response.status_code, 200, "get_maximo_info no respondió con 200."
        )
        self.mock_acbt.assert_called_once_with(self.payload)

    def test_400_get_acbt_with_empty_cinums(self):
        """
        Prueba que verifica que la función get_acbt retorna un código de estado diferente de 200
        cuando se envía una lista vacía en el campo 'cinums_datos' del payload.
        Asegura que el método mock_acbt se llama una sola vez con el payload proporcionado.
        """

        self.mock_acbt.return_value = None
        self.payload = {"cinums_datos": []}
        response = self.client.post(self.ENDPOINT, data=self.payload, format="json")
        self.assertNotEqual(
            response.status_code, 200, "get_maximo_info no respondió con 200."
        )
        self.mock_acbt.assert_called_once_with(self.payload)

    def test_400_get_acbt_with_invalid_cinums(self):
        """
        Prueba que verifica que la función get_acbt responde correctamente cuando se envía un CINUM inválido.
        Este test simula una petición POST al endpoint correspondiente con un payload que contiene un CINUM inválido.
        Se espera que la respuesta no tenga un código de estado 200, indicando que la solicitud no fue exitosa.
        Además, se verifica que el mock del método acbt haya sido llamado una sola vez con el payload proporcionado.
        """

        self.mock_acbt.return_value = None
        self.payload = {"cinums_datos": ["MLL_TPAS_540094_005__________"]}
        response = self.client.post(self.ENDPOINT, data=self.payload)

        self.assertNotEqual(
            response.status_code, 200, "get_maximo_info no respondió con 200."
        )
        self.mock_acbt.assert_called_once_with(self.payload)
