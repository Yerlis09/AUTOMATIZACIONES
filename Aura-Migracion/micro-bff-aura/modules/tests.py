"""BFF tests"""
import os
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.response import Response
from rest_framework.test import APIClient, APITestCase


class BffTest(APITestCase):
    """Pruebas generales de la api aura de autenticacion"""
    def setUp(self):
        """Iniciaiza los grupos de autenticacion"""
        self.client = APIClient()
        return super().setUp()

    def test_get_routes(self):
        """Prueba de obtener las rutas exitosamente"""
        response = self.client.get('/bff/api/routes/')
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertIn('login', response_data)
        self.assertIn('soc', response_data)
        self.assertIn('remedy', response_data)
        self.assertIn('maximo', response_data)
        self.assertIn('ims', response_data)
        self.assertIn('coverage', response_data)

    @patch('modules.api.AuraAPI.post')
    def test_api_error(self, mock_create_response):
        """Prueba de error en la api de soc"""
        data = {
            "msisdn": "3173720709",
            "complaint_scene": "4"
        }
        mock_create_response.return_value = Response({"code": 408, "data": "Error de conexión"})
        response = self.client.post('/soc/api/cells/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertEqual(response_data.get('code'), 408)
        self.assertIn('data', response_data)

    @patch('modules.api.AuraAPI.post')
    def test_api_ok(self, mock_create_response):
        """Prueba de respuesta exitosa de la api de remedy"""
        data = {
            "incident": "INC000008759290"
        }
        response_data = {
            "code": 200, 
            "data": {
                "status": "success",
                "detail": None,
                "data": {
                    "Request ID": "INC000008759290",
                    "Submitter": "Remedy Application Service",
                    "Submit Date": "2024-12-10T06:25:05.000+0000",
                }
            }
        }
        mock_create_response.return_value = Response(response_data)
        response = self.client.post('/remedy/api/incident/info/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertEqual(response_data.get('code'), 200)
        self.assertIn('data', response_data)

    @patch('modules.api.AuraAPI.post')
    def test_api_ims_ok(self, mock_create_response):
        """Prueba de respuesta exitosa de la api de ims"""
        data = {
            "cel_number": "3008201403"
        }
        response_data = {
            "code": 200, 
            "data": {
                "estado_volte": "Activo",
                "valido": True,
                "imsi": "732123679268604",
                "card_type": "USIM",
                "ue_register_at_ims": "TRUE",
                "error": None
            }
        }
        mock_create_response.return_value = Response(response_data)
        response = self.client.post('/ims/api/summary/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertEqual(response_data.get('code'), 200)
        self.assertIn('data', response_data)

    @patch('modules.api.AuraAPI.post')
    def test_coverage_process_upload(self, mock_create_response):
        file_path = os.path.join(os.path.dirname(__file__), 'test_files', 'template.xlsx')
        with open(file_path, 'rb') as f:
            test_file = SimpleUploadedFile('template.xlsx', f.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        data = {
            'file': test_file,
            'tech_list': '["NR", "UNIRED", "LTE", "UMTS"]',  # Cadena JSON igual que en curl
        }
        response_data = {
            "code": 200, 
            "data": [
                {
                    "key": "item1",
                    "latitude": 4.62683,
                    "longitude": -74.1378,
                    "NR_coverage": "Regular",
                    "NR_signal_level": "-110 <= RSRP(dBm) < -100",
                    "NR_site_code": "MNB_TBOG_710299",
                    "NR_site_name": "MUNDO AVENTURA",
                    "NR_site_distance": 0,
                    "UNIRED_coverage": "Excelente",
                    "UNIRED_signal_level": "RSRP(dBm) >= -90",
                    "UNIRED_site_code": "BOG-002196",
                    "UNIRED_site_name": "BOGOTA, D.C., BOGOTA, D.C.",
                    "UNIRED_site_distance": 0.24,
                    "UNIRED_deployment_month": "mar-25",
                    "LTE_coverage": "Excelente",
                    "LTE_signal_level": "RSRP(dBm) >= -90",
                    "LTE_site_code": "MLB_TBOG_510299",
                    "LTE_site_name": "MUNDO AVENTURA",
                    "LTE_site_distance": 0,
                    "UMTS_coverage": "Excelente",
                    "UMTS_signal_level": "RSCP(dBm) >= -85",
                    "UMTS_site_code": "UB299",
                    "UMTS_site_name": "MUNDO AVENTURA",
                    "UMTS_site_distance": 0
                }
            ]
        }
        mock_create_response.return_value = Response(response_data)
        response = self.client.post('/coverage/api/process/', data, format='multipart')
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertIn('data', response_data)


    @patch('modules.api.AuraAPI.post')
    def test_api_log_ok(self, mock_create_response):
        """Prueba de respuesta exitosa de la api de log"""
        data = {
            "service_id": 1,
            "records": 1,
            "username": "ycastella",
            "incident": "LOGIN_SUCCESS",
            "fullname": "Yerlys Castellar",
            "email": "yerlysmaria.castellarjulio@amaris.com"
        }
        response_data = {
            "id": "572d243e-e60e-4ec8-81f5-cfdaf6fa87ff",
            "status": "accepted",
            "username": "ycastella"
        }
        mock_create_response.return_value = Response(response_data)
        response = self.client.post('/api/log/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertEqual(response_data.get('code'), 200)
        self.assertIn('data', response_data)