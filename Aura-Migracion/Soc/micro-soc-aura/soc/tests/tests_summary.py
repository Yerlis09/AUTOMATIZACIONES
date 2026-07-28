"""Soc summary tests"""
from unittest.mock import patch
from rest_framework.test import APIClient, APITestCase


class SummaryTest(APITestCase):
    """Casos de prueba para el ep de obtener resumen"""
    def setUp(self):
        """Inicializa db y cliente"""
        self.client = APIClient()
        self.response_voice_ex = [
            {
                "Lasthappentime": "2025-06-16 22:38:55",
                "FaultTimes": "9",
                "Causedescription": "1000 Transaction Timeout",
                "IMSI": "12345678901****",
                "Transaction": "DNS_Other",
                "Firsthappentime": "2025-06-16 22:25:22",
                "Failsceneid": "-1,50,1000,1,0",
                "Accesstype": "4G"
            },
            {
                "Lasthappentime": "2025-06-17 03:50:38",
                "FaultTimes": "4",
                "Causedescription": "3 No Such Name",
                "IMSI": "12345678901****",
                "Transaction": "DNS_Other",
                "Firsthappentime": "2025-06-17 03:28:58",
                "Failsceneid": "-1,50,3,1,0",
                "Accesstype": "4G"
            }
        ]
        self.response_data_ex = [
            {
                "Lasthappentime": "2025-06-16 22:38:55",
                "FaultTimes": "9",
                "Causedescription": "1000 Transaction Timeout",
                "IMSI": "12345678901****",
                "Transaction": "DNS_Other",
                "Firsthappentime": "2025-06-16 22:25:22",
                "Failsceneid": "-1,50,1000,1,0",
                "Accesstype": "4G"
            },
            {
                "Lasthappentime": "2025-06-17 03:50:38",
                "FaultTimes": "4",
                "Causedescription": "3 No Such Name",
                "IMSI": "12345678901****",
                "Transaction": "DNS_Other",
                "Firsthappentime": "2025-06-17 03:28:58",
                "Failsceneid": "-1,50,3,1,0",
                "Accesstype": "4G"
            }
        ]
        return super().setUp()

    @patch('soc.api.get_results')
    def test_get_summary_200_scene_data(self, mock_get_results):
        """Prueba de obtener resumen respuesta correcta con escenario de datos"""
        # mockea los datos para emular una respuesta correcta
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "4"
        }
        mock_get_results.return_value = self.response_data_ex
        response = self.client.post('/soc/api/summary/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertGreater(len(response_data), 0)
        self.assertIn('IMSI', response_data[0])
        self.assertIn('Transaction', response_data[0])
        self.assertIn('Causedescription', response_data[0])
        self.assertIn('Failsceneid', response_data[0])

    @patch('soc.api.get_results')
    def test_get_summary_200_scene_voice(self, mock_get_results):
        """Prueba de obtener resumen respuesta correcta con escenario de voz"""
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "1"
        }
        mock_get_results.return_value = self.response_voice_ex
        response = self.client.post('/soc/api/summary/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertGreater(len(response_data), 0)
        self.assertIn('IMSI', response_data[0])
        self.assertIn('Transaction', response_data[0])
        self.assertIn('Causedescription', response_data[0])
        self.assertIn('Failsceneid', response_data[0])

    def test_get_summary_404_no_data(self):
        """Prueba de obtener resumen sin datos"""
        data = {
            "msisdn": "3140000000",
            "complaint_scene": "4"
        }
        response = self.client.post('/soc/api/summary/', data)
        self.assertEqual(response.status_code, 404)
        self.assertIsNotNone(response.json())

    def test_get_summary_400_bad_input(self):
        """Prueba de obtener resumen con filtros erroneos"""
        data = {
            "msisdn": "3990000000123123",
            "complaint_scene": "99"
        }
        response = self.client.post('/soc/api/summary/', data)
        self.assertEqual(response.status_code, 400)
        response_data = response.json()
        self.assertIn('complaint_scene', response_data)
        self.assertIn('msisdn', response_data)
