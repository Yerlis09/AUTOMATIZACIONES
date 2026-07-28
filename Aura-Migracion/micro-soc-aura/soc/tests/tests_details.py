"""Soc details tests"""
from unittest.mock import patch
from rest_framework.test import APIClient, APITestCase


class DetailsTest(APITestCase):
    """Casos de prueba para el ep de obtener detalles"""
    def setUp(self):
        """Inicializa db y cliente"""
        self.client = APIClient()
        self.response_voice_ex = [{
                "MNC": "123",
                "Roamingstatus": "No Roaming",
                "Devicemodel": "IPHONE 15 PRO MAX(A3106)",
                "Devicebrand": "APPLE",
                "CauseDescription": "--",
                "Roamingoperator": "--",
                "IMSI": "12345678901****",
                "Begintime": "2025-05-15 17:03:29",
                "Roamingdirection": "--",
                "Cell": "732123A8B7633",
                "Status": "Success",
                "Failsceneid": "105,1,255,255,14",
                "PeerNumber": "316000****",
                "CI": "A8B7633",
                "Deviceswversion": "08",
                "IMEI": "12345678901****",
                "MCC": "732",
                "CallDuration": "0",
                "SAI_CGI_ECGI_DEC": "--",
                "DeviceOS": "iOS",
                "LAC": "2203",
                "Accesstype": "4G",
                "Endtime": "2025-05-15 17:03:40",
                "Transaction": "volte moc",
                "Cellname": "--",
                "statusforsrv": "0",
                "Roamingcountry": "--",
                "Apn": "--"
            }]
        self.response_data_ex = [{
            "MNC": "123",
            "Roamingstatus": "No Roaming",
            "Devicemodel": "IPHONE 15 PRO MAX(A3106)",
            "Serverip": "17.57.144.149",
            "Devicebrand": "APPLE",
            "CauseDescription": "--",
            "AppName": "--",
            "ServerSideRoundTripTime": "0",
            "Roamingoperator": "--",
            "IMSI": "12345678901****",
            "Begintime": "2025-06-16 22:54:44",
            "Roamingdirection": "--",
            "Cell": "732123509166C",
            "ClientSideRoundTripTime": "0",
            "Status": "--",
            "Failsceneid": "-1,50,99999,99999,0",
            "Uploadvolume": "0.07",
            "CI": "509166C",
            "Downloadthroughput": "0",
            "Downloadvolume": "0",
            "Host": "--",
            "Deviceswversion": "08",
            "IMEI": "12345678901****",
            "Duration": "931",
            "MCC": "732",
            "SAI_CGI_ECGI_DEC": "732-123-330006-108",
            "DeviceOS": "iOS",
            "Uploadthroughput": "0",
            "LAC": "2203",
            "Accesstype": "4G",
            "Endtime": "2025-06-16 23:10:15",
            "Transaction": "unknown",
            "Cellname": "L_PER-330006_108",
            "Totalvolume": "0.07",
            "Roamingcountry": "--",
            "Apn": "INTERNET.MOVISTAR.COM.CO"
        }]
        return super().setUp()

    @patch('soc.api.get_results')
    def test_get_details_200_scene_data(self, mock_get_results):
        """Prueba de obtener detalles respuesta correcta con escenario de datos"""
        # mockea los datos para emular una respuesta correcta
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "4"
        }
        mock_get_results.return_value = self.response_data_ex
        response = self.client.post('/soc/api/details/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertGreater(len(response_data), 0)
        self.assertIn('Cell', response_data[0])
        self.assertIn('Cellname', response_data[0])
        self.assertIn('IMSI', response_data[0])
        self.assertIn('Serverip', response_data[0])
        self.assertIn('Downloadthroughput', response_data[0])
        self.assertIn('Uploadthroughput', response_data[0])

    @patch('soc.api.get_results')
    def test_get_details_200_scene_voice(self, mock_get_results):
        """Prueba de obtener detalles respuesta correcta con escenario de voz"""
        data = {
            "msisdn": "3160001234",
            "complaint_scene": "1"
        }
        mock_get_results.return_value = self.response_voice_ex
        response = self.client.post('/soc/api/details/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertGreater(len(response_data), 0)
        self.assertIn('Cell', response_data[0])
        self.assertIn('Cellname', response_data[0])
        self.assertIn('IMSI', response_data[0])
        self.assertIn('PeerNumber', response_data[0])
        self.assertIn('volte', response_data[0].get('Transaction', ''))

    def test_get_details_404_no_data(self):
        """Prueba de obtener detalles sin datos"""
        data = {
            "msisdn": "3140000000",
            "complaint_scene": "4"
        }
        response = self.client.post('/soc/api/details/', data)
        self.assertEqual(response.status_code, 404)
        self.assertIsNotNone(response.json())

    def test_get_details_400_bad_input(self):
        """Prueba de obtener detalles con filtros erroneos"""
        data = {
            "msisdn": "3990000000123123",
            "complaint_scene": "99"
        }
        response = self.client.post('/soc/api/details/', data)
        self.assertEqual(response.status_code, 400)
        response_data = response.json()
        self.assertIn('complaint_scene', response_data)
        self.assertIn('msisdn', response_data)
