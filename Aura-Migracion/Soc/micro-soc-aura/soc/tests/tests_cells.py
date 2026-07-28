"""Soc cells tests"""
from unittest.mock import patch
from rest_framework.test import APIClient, APITestCase


class CellsTest(APITestCase):
    """Casos de prueba para el ep de obtener datos de celdas"""
    def setUp(self):
        """Inicializa db y cliente"""
        self.client = APIClient()
        self.response_voice_ex = [{
                "cell_id": 84481618,
                "CINUM": None,
                "Cellname": "Cell ID: 5091652",
                "Accesstype": "4G",
                "Cantidad": 1,
                "Total": 2
            },
            {
                "cell_id": 84481644,
                "CINUM": None,
                "Cellname": "Cell ID: 509166C",
                "Accesstype": "4G",
                "Cantidad": 1,
                "Total": 2
            }]
        self.response_data_ex = [{
                "cell_id": 176911923,
                "CINUM": None,
                "Cellname": "Cell ID: A8B7633",
                "Accesstype": "4G",
                "Cantidad": 21,
                "Total": 42
            },
            {
                "cell_id": 145978883,
                "CINUM": "MLR_TPER_570230_003",
                "Cellname": "MLR_TPER_570230_003 - EL TIGRE PEREIRA",
                "Accesstype": "4G",
                "Cantidad": 15,
                "Total": 42
            }]
        return super().setUp()

    @patch('soc.api.get_results')
    def test_get_cells_200_scene_data(self, mock_get_results):
        """Prueba de obtener datos de celdas respuesta correcta con escenario de datos"""
        # mockea los datos para emular una respuesta correcta
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "4"
        }
        mock_get_results.return_value = self.response_data_ex
        response = self.client.post('/soc/api/cells/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertGreater(len(response_data), 0)
        self.assertIn('cell_id', response_data[0])
        self.assertIn('Cellname', response_data[0])
        self.assertIn('Accesstype', response_data[0])
        self.assertIn('Cantidad', response_data[0])
        self.assertIn('Total', response_data[0])

    @patch('soc.api.get_results')
    def test_get_cells_200_scene_voice(self, mock_get_results):
        """Prueba de obtener datos de celdas respuesta correcta con escenario de voz"""
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "1"
        }
        mock_get_results.return_value = self.response_voice_ex
        response = self.client.post('/soc/api/cells/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertGreater(len(response_data), 0)
        self.assertIn('cell_id', response_data[0])
        self.assertIn('Cellname', response_data[0])
        self.assertIn('Accesstype', response_data[0])
        self.assertIn('Cantidad', response_data[0])
        self.assertIn('Total', response_data[0])

    def test_get_cells_404_no_data(self):
        """Prueba de obtener datos de celdas sin datos"""
        data = {
            "msisdn": "3140000000",
            "complaint_scene": "4"
        }
        response = self.client.post('/soc/api/cells/', data)
        self.assertEqual(response.status_code, 404)
        self.assertIsNotNone(response.json())

    def test_get_cells_400_bad_input(self):
        """Prueba de obtener datos de celdas con filtros erroneos"""
        data = {
            "msisdn": "3990000000123123",
            "complaint_scene": "99"
        }
        response = self.client.post('/soc/api/cells/', data)
        self.assertEqual(response.status_code, 400)
        response_data = response.json()
        self.assertIn('complaint_scene', response_data)
        self.assertIn('msisdn', response_data)
