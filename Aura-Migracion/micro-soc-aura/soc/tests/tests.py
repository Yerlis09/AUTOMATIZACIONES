"""Soc tests"""
from datetime import datetime, timedelta
from django.test import TestCase
import os
from rest_framework.test import APIClient, APITestCase
from unittest.mock import patch

from soc.api import (
    check_xml_response,
    get_today_range,
    get_yesterday_range,
    parse_response)


class FakeResponse:
    """Clase que emula el objeto de respuesta de la api soc"""
    def __init__(self, status_code=200, content=b''):
        self.status_code = status_code
        self.content = content


class SocTest(APITestCase):
    """Pruebas generales de la api soc"""
    def setUp(self):
        self.client = APIClient()
        return super().setUp()

    @patch('soc.api.consume_soc_api')
    def test_api_error(self, mock_consume_soc_api):
        """Prueba de error timeout con la api soc"""
        data = {
            "msisdn": "3173720709",
            "complaint_scene": "4"
        }
        mock_consume_soc_api.return_value = 'timeout'
        response = self.client.post('soc/api/details', data)
        self.assertEqual(response.status_code, 404)


class ReadSocAPITest(TestCase):
    """Prueba que las funciones de lectura de la respuesta del soc funcionen correctamente"""
    def load_xml_sample(self, file_name: str) -> object:
        """Lee los archivos xml"""
        base_path = os.path.join(os.path.dirname(__file__), "xml_samples")
        file_path = os.path.join(base_path, file_name)
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    def test_timeout_response(self):
        """Prueba cuando la api lanza timeout"""
        code, xml = check_xml_response("timeout")
        self.assertEqual(code, "500")
        self.assertIsNone(xml)

    def test_non_200_status_code(self):
        """Prueba cuando la api lanza un codigo diferente a 200"""
        response = FakeResponse(404, b"<xml>Not found</xml>")
        code, xml = check_xml_response(response)
        self.assertEqual(code, 404)
        self.assertIsNone(xml)

    def test_successful_response(self):
        """Prueba que la respuesta sea exitosa"""
        xml = """
        <soapenv:Envelope>
            <return>
                <![CDATA[
                    <root>
                        <Record>
                            <result code="200" />
                        </Record>
                    </root>
                ]]>
            </return>
        </soapenv:Envelope>
        """
        response = FakeResponse(200, xml.encode())
        code, xml_obj = check_xml_response(response)

        self.assertEqual(code, "200")
        self.assertIsNotNone(xml_obj.find("Record"))
        self.assertEqual(xml_obj.find("result")["code"], "200")

    def test_parse_detail_query_from_file(self):
        """Prueba el parseo del xml de detail"""
        soap = self.load_xml_sample("example_Detail.xml")
        response = FakeResponse(200, soap)
        _, xml = check_xml_response(response)
        result = parse_response(xml, "detail")
        self.assertIsInstance(result, list)
        self.assertGreater(len(result), 0)
        self.assertIn("IMSI", result[0])

    def test_parse_summary_analyst_query_from_file(self):
        """Prueba el parseo del xml de summary analyst"""
        soap = self.load_xml_sample("example_SummaryAnalyst.xml")
        response = FakeResponse(200, soap)
        _, xml = check_xml_response(response)
        result = parse_response(xml, "summary_analyst")
        self.assertIsInstance(result, list)
        self.assertGreater(len(result), 0)
        self.assertIn("Transaction", result[0])

    def test_parse_service_quality_query_from_file(self):
        """Prueba el parseo del xml de service quality"""
        soap = self.load_xml_sample("example_SrvQuality.xml")
        response = FakeResponse(200, soap)
        _, xml = check_xml_response(response)
        result = parse_response(xml, "service_quality")
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)
        primary, secondary = result[0]
        self.assertIsInstance(primary, list)
        self.assertIsInstance(secondary, list)


class DateRangeTest(TestCase):
    """Prueba que los rangos de fechas cumplan para hacer las consultas"""
    def setUp(self):
        """Inicializa la fecha actual sin hora, minuto ni segundo"""
        self.now = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        self.datetime_fmt = '%Y-%m-%d %H:%M:%S'
        return super().setUp()

    def test_get_yesterday_range(self):
        """Fecha del dia de ayer"""
        start, end = get_yesterday_range()
        expected_start = self.now - timedelta(days=1)
        self.assertEqual(start, str(expected_start))
        self.assertEqual(
            (datetime.strptime(end, self.datetime_fmt)
             - datetime.strptime(start, self.datetime_fmt)).days, 0)

    def test_get_today_range(self):
        """Fecha del dia de hoy"""
        start, end = get_today_range()
        self.assertEqual(start, str(self.now))
        self.assertEqual(
            (datetime.strptime(end, self.datetime_fmt)
             - datetime.strptime(start, self.datetime_fmt)).days, 0)
