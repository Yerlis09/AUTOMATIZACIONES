"""SOC api."""
from bs4 import BeautifulSoup
from collections import defaultdict
from datetime import datetime as timezone
import datetime
from datetime import timedelta
import logging
import re
import requests

MapperInventory = object()
QUERY_PAYLOAD = {
    'detail': './soc/xml/query_detail.txt',
    'service_quality': './soc/xml/query_srv_quality.txt',
    'summary_analyst': './soc/xml/query_summary_analyst.txt',
}


def consume_soc_api(request: dict, auth: dict, query: str) -> requests.Response | None:
    """
    Funcion para consumir la API de SOC.
    Esta función realiza una solicitud POST a la API de SOC con un payload XML

    Args:
        request (dict): Diccionario con la informacion del request a enviar.
        auth (dict): Diccionario con los datos de autenticacion necesarios en la api.

    Returns:
        requests.Response or None: Respuesta de la peticion.
    """
    # Calcula el timestamp actual
    now = timezone.now() + timedelta(minutes=1)
    timestamp = int(now.timestamp())

    with open(QUERY_PAYLOAD[query], 'r', encoding='utf-8') as filehandle:
        xml_query = filehandle.read()

    # Arma el payload XML según el tipo de consulta
    if query in ['detail', 'service_quality']:
        payload = xml_query.format(
            auth['SOC_USER'], auth['SOC_PASS'], timestamp, request['msisdn'],
            request['start_time'], request['end_time'], request['complaint_scene'])
    elif query == 'summary_analyst':
        payload = xml_query.format(
            auth['SOC_USER'], auth['SOC_PASS'], timestamp, request['msisdn'],
            request['start_time'], request['end_time'], request['complaint_scene'],
            request['complaint_dimension'])
    # headers
    headers = {
        'Content-Type': 'text/xml; charset=utf-8'
    }

    proxies = {"http": None, "https": None}
    # POST request
    try:
        response = requests.request(
            "POST", auth['SOC_API'], headers=headers, data=payload, verify=False, timeout=30, proxies=proxies)
        return response
    except requests.exceptions.Timeout:
        logging.info("soc service timeout error")
        response = 'timeout'
        return response

def check_xml_response(response: object) -> tuple | None:
    """Comprueba la respuesta de la API y devuelve el código de resultado y el XML.

    Args:
        response (object): Respuesta de la API.

    Returns:
        tuple | None: Devuelve una tupla con el código de resultado y el XML,
            o None si la respuesta es un timeout o un código diferente de 200.
    """
    if response == 'timeout' or response.status_code != 200:
        return getattr(response, 'status_code', '500'), None
    xml_init = BeautifulSoup(response.content, 'xml')

    # Extrae el contenido de la etiqueta <return>
    return_xml = xml_init.find('return')
    if return_xml is None or not return_xml.text:
        raise ValueError("No se encontró la etiqueta <return> o está vacía")

    # Parseo del contenido XML anidado
    xml_resp = BeautifulSoup(return_xml.text, 'xml')

    # Extrae el atributo 'code' desde <Record>/<result>
    result_tag = xml_resp.find('Record')
    if not result_tag:
        raise ValueError("No se encontró la etiqueta <Record>")

    result_attrs = result_tag.find('result')
    if not result_attrs or 'code' not in result_attrs.attrs:
        raise ValueError("No se encontró la etiqueta <result> con atributo 'code'")

    return result_attrs['code'], xml_resp

def check_response(content):

    xml_init = BeautifulSoup(content, 'xml')

    # Extrae el contenido de la etiqueta <return>
    return_xml = xml_init.find('return')
    if return_xml is None or not return_xml.text:
        raise ValueError("No se encontró la etiqueta <return> o está vacía")

    # Parseo del contenido XML anidado
    xml_resp = BeautifulSoup(return_xml.text, 'xml')

    # Extrae el atributo 'code' desde <Record>/<result>
    result_tag = xml_resp.find('Record')
    if not result_tag:
        raise ValueError("No se encontró la etiqueta <Record>")

    result_attrs = result_tag.find('result')
    if not result_attrs or 'code' not in result_attrs.attrs:
        raise ValueError("No se encontró la etiqueta <result> con atributo 'code'")

    return result_attrs['code'], xml_resp

def parse_response(xml_resp: BeautifulSoup, query: str) -> list:
    """Convierte la respuesta XML en un diccionario.

    Args:
        xml_resp (BeautifulSoup): objeto BeautifulSoup que contiene la respuesta XML.
        query (str): tipo de consulta a realizar. Puede ser 'detail', 'summary_analyst',
            'service_quality.

    Returns:
        list: response list de diccionarios con los datos extraídos de la respuesta XML.
    """
    if query in ('detail', 'summary_analyst'):
        # Extrae los atributos de cada etiqueta <data> en <dataset>
        data_elements = xml_resp.find('dataset').find_all('data')
        records = [elem.attrs for elem in data_elements]
        return records

    elif query == 'service_quality':
        datasets = xml_resp.find_all('dataset')

        # Extrae atributos del primer <data> en el primer <dataset>
        primary_data = datasets[0].find('data')
        attrs = primary_data.attrs.copy()

        # Extrae valores adicionales del texto dentro del primer <data>
        data_text = primary_data.text or ""
        extracted_values = re.findall(r'"([^"]*)"', data_text)
        extra_keys = ['Type', 'Customer Grade', 'Prepaid', 'PRIMARY OFFERING', 'CEI']

        for key, value in zip(extra_keys, extracted_values):
            attrs[key] = value

        primary_record = [attrs]

        # Extrae todos los atributos de los <data> en el segundo <dataset>
        secondary_data = datasets[1].find_all('data')
        secondary_records = [elem.attrs for elem in secondary_data]

        return primary_record, secondary_records

    return []

def get_yesterday_range() -> tuple:
    """Obtiene el rango de tiempo de ayer.

    Returns:
        timezone: Rango de tiempo de ayer.
    """
    today = timezone.now()
    start_time = (today - timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0)
    end_time = (today - timedelta(days=1)).replace(
        hour=23, minute=59, second=59, microsecond=0)
    return start_time, end_time

def get_today_range() -> tuple:
    """Obtiene el rango de tiempo de hoy.

    Returns:
        timezone: Rango de tiempo de hoy.
    """
    today = timezone.now()
    start_time = today.replace(hour=0, minute=0, second=0, microsecond=0)
    end_time = today.replace(microsecond=0)
    return start_time, end_time

def hex_to_int(hex_str):
    """
    Convert a hexadecimal string to an integer.

    Args:
        hex_str (str): The input hexadecimal string to be converted.

    Returns:
        int or None: The integer value of the hexadecimal string, or None if the conversion fails.
    """
    try:
        return int(hex_str, 16)
    except (ValueError, TypeError):
        return None

def get_results(request: dict, credentials: dict, query: str) -> list:
    """
    Funcion para obtener los datos convertidos de la API de SOC.

    Args:
        request (dict): Diccionario con la informacion del request a enviar.
        credentials (dict): Diccionario con los datos de autenticacion necesarios en la api.
        query (str): Tipo de consulta a realizar. Puede ser 'detail', 'summary_analyst',
                'service_quality'.

    Returns:
        requests.Response or None: Respuesta de la peticion.
    """
    dates = (get_yesterday_range(), get_today_range())
    data = []
    for start_date, end_date in dates:
        request['start_time'] = start_date
        request['end_time'] = end_date
        response = consume_soc_api(request, credentials, query)
        code, xml_resp = check_xml_response(response)
        if code == "0":
            data += parse_response(xml_resp, query)
    return data

def get_soc_complete_events(request: dict, credentials: dict) -> list:
    """Obtiene los datos de SOC getUserComplaintHandlingScenarioDetailFromSEQ.

    Args:
        request (dict): Datos de la solicitud.

    Returns:
        list: Datos de SOC.
    """
    query = 'detail'
    data = get_results(request, credentials, query)
    # TODO: Quitar validacion
    if data:
        return data
    with open('./soc/xml/example_Detail.xml', 'r') as f:
        content = f.read()
        code, xml_resp = check_response(content)
        return parse_response(xml_resp, query)

def get_soc_cells(request: dict, credentials: dict) -> list:
    """Obtiene los datos de SOC getUserComplaintHandlingScenarioDetailFromSEQ.

    Args:
        request (dict): Datos de la solicitud.

    Returns:
        list: Datos de SOC.
    """
    techs = {'2G': 'GSM', '3G': 'UMTS', '4G': 'LTE'}
    query = 'detail'
    data = get_results(request, credentials, query)
    with open('./soc/xml/example_Detail.xml', 'r') as f:
        content = f.read()
        code, xml_resp = check_response(content)
        # TODO: Quitar validacion
        if not data:
            data = parse_response(xml_resp, query)
    # Filtra data por Cellname nulo y Roamingstatus == 'No Roaming'
    filtered = {(row.get('CI'), row['Accesstype']) for row in data}
    # Convierte CI a entero y lo guarda junto con el tipo de acceso
    cell_ids = []
    for row in filtered:
        accesstype = techs.get(row[1])
        if accesstype is not None:
            cell_ids.append((hex_to_int(row[0]), accesstype))

    if cell_ids:
        # Obtiene datos de CINUMs
        query = Q()
        for cell_id, tech in cell_ids:
            query |= Q(cell_id=cell_id, tecnologia=tech)
        mapper_inventory = MapperInventory.objects.filter(query).values(
            'cinum', 'cell_id', 'mtx_site_id', 'nombre', 'tecnologia')
    else:
        mapper_inventory = []
    # Formatea los datos de las celdas
    serving_cells_data = []
    for cell in mapper_inventory:
        # Calcula la cantidad de celdas por CI
        cell_data = tuple(
            row for row in data if hex_to_int(row.get('CI')) == int(cell['cell_id']))
        if len(cell_data):
            access_type = cell_data[0]['Accesstype']
        else:
            access_type = cell['tecnologia']
        serving_cells = {
            'cell_id': int(cell['cell_id']),
            'CINUM': cell['cinum'],
            'Cellname': f"{cell['mtx_site_id']} - {cell['nombre']}",
            'Accesstype': access_type,
            'Cantidad': len(cell_data),
            'Total': len(data),
        }
        serving_cells_data.append(serving_cells)
    return serving_cells_data

def get_soc_general_device_events(request: dict, credentials: dict) -> list:
    """Obtiene los datos de SOC getUserComplaintHandlingSrvQualityFromSEQ.

    Args:
        request (dict): Datos de la solicitud.

    Returns:
        list: Datos de SOC.
    """
    query = 'service_quality'
    data = get_results(request, credentials, query)
    # TODO: Quitar validacion
    if data:
        return data
    with open('./soc/xml/example_SrvQuality.xml', 'r') as f:
        content = f.read()
        code, xml_resp = check_response(content)
        device_data, events = parse_response(xml_resp, query)
        return {
            'devices': device_data,
            'events': events
        }

def get_soc_summary_events(request: dict, credentials: dict) -> list:
    """Obtiene los datos de SOC getUserComplaintHandlingSummaryAnalystSEQ.

    Args:
        request (dict): Datos de la solicitud.

    Returns:
        list: Datos de SOC.
    """
    query = 'summary_analyst'
    data = get_results(request, credentials, query)
    # TODO: Quitar validacion
    if data:
        return data
    with open('./soc/xml/example_SummaryAnalyst.xml', 'r') as f:
        content = f.read()
        code, xml_resp = check_response(content)
        return parse_response(xml_resp, query)
