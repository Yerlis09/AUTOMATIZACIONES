"""Soc device events tests"""
from unittest.mock import patch
from rest_framework.test import APIClient, APITestCase


class DeviceEventsTest(APITestCase):
    """Casos de prueba para el ep de obtener eventos de dispositivo"""
    def setUp(self):
        """Inicializa db y cliente"""
        self.client = APIClient()
        self.response_voice_ex = [([
            {
                "MSISDN": "316000****",
                "IMSI": "12345678901****",
                "Roaming": "Local",
                "IMEI": "12345678901****",
                "DeviceModel": "IPHONE 15 PRO MAX(A3106)",
                "DeviceBrand": "APPLE",
                "DeviceOS": "iOS",
                "DeviceMode": "2G/3G/LTE/NR",
                "VoLTE": "Support",
                "DeviceReplaceTime": "--",
                "DeviceReplace": "--",
                "OSChangeTime": "--",
                "OSChange": "--",
                "Type": "--",
                "Customer Grade": "--",
                "Prepaid": "--",
                "PRIMARY OFFERING": "--",
                "CEI": "--"
            }],
            [
                {
                    "Counter": "Voice Success",
                    "Value": "2",
                    "unit": "times"
                },
                {
                    "Counter": "Voice Failures",
                    "Value": "0",
                    "unit": "times"
                }
            ]
        )]
        self.response_data_ex = [([
            {
                "MSISDN": "316000****",
                "IMSI": "12345678901****",
                "Roaming": "Local",
                "IMEI": "12345678901****",
                "DeviceModel": "IPHONE 15 PRO MAX(A3106)",
                "DeviceBrand": "APPLE",
                "DeviceOS": "iOS",
                "DeviceMode": "2G/3G/LTE/NR",
                "VoLTE": "Support",
                "DeviceReplaceTime": "--",
                "DeviceReplace": "--",
                "OSChangeTime": "--",
                "OSChange": "--",
                "Type": "--",
                "Customer Grade": "--",
                "Prepaid": "--",
                "PRIMARY OFFERING": "--",
                "CEI": "--"
            }],
            [
                {
                    "Counter": "Data User Success",
                    "Value": "16",
                    "unit": "times"
                },
                {
                    "Counter": "Data User Failures",
                    "Value": "11",
                    "unit": "times"
                }
            ]
        )]
        return super().setUp()

    @patch('soc.api.get_results')
    def test_get_device_events_200_scene_data(self, mock_get_results):
        """Prueba de obtener eventos con respuesta correcta en escenario de datos"""
        # mockea los datos para emular una respuesta correcta
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "4",
            "complaint_dimension": "0"
        }
        mock_get_results.return_value = self.response_data_ex
        response = self.client.post('/soc/api/device_events/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertIn('device', response_data)
        self.assertIn('events', response_data)
        self.assertIn('IMEI', response_data['device'])
        self.assertIn('DeviceMode', response_data['device'])
        self.assertIn('IMSI', response_data['device'])
        self.assertGreater(len(response_data['events']), 1)
        self.assertIn(True, ['Data' in event.get('Counter') for event in response_data['events']])

    @patch('soc.api.get_results')
    def test_get_device_events_200_scene_voice(self, mock_get_results):
        """Prueba de obtener eventos con respuesta correcta en escenario de voz"""
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "1",
            "complaint_dimension": "0"
        }
        mock_get_results.return_value = self.response_voice_ex
        response = self.client.post('/soc/api/device_events/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertIn('device', response_data)
        self.assertIn('events', response_data)
        self.assertIn('IMEI', response_data['device'])
        self.assertIn('DeviceMode', response_data['device'])
        self.assertIn('IMSI', response_data['device'])
        self.assertGreater(len(response_data['events']), 1)
        self.assertIn(True, ['Voice' in event.get('Counter') for event in response_data['events']])

    def test_get_device_events_404_no_data(self):
        """Prueba de obtener eventos sin datos"""
        data = {
            "msisdn": "3140000000",
            "complaint_scene": "4",
            "complaint_dimension": "0"
        }
        response = self.client.post('/soc/api/device_events/', data)
        self.assertEqual(response.status_code, 404)
        self.assertIsNotNone(response.json())

    def test_get_device_events_400_bad_input(self):
        """Prueba de obtener eventos con filtros erroneos"""
        data = {
            "msisdn": "3990000000123123",
            "complaint_scene": "99",
            "complaint_dimension": "99"
        }
        response = self.client.post('/soc/api/device_events/', data)
        self.assertEqual(response.status_code, 400)
        response_data = response.json()
        self.assertIn('complaint_scene', response_data)
        self.assertIn('msisdn', response_data)
        self.assertIn('complaint_dimension', response_data)
