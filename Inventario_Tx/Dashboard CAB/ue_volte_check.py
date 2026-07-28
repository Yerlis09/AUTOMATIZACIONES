import re
from http import HTTPStatus
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import requests
import warnings

import config as cfg  # importamos las variables de config
# importamos la función para desencriptar las credenciales
from decrypt import decrypt
import microservices as ms


COMPLAINT_SCENE = {
    1: 'Voice',
    2: 'Network Registration',
    3: 'SMS',
    4: 'Data',
    8: 'Facebook',
    21: 'YouTube',
    23: 'Instagram',
    24: 'WhatsApp',
    25: 'Netflix'
}

COMPLAINT_DIMENSION = {
    0: 'Failure Analysis',
    1: 'Network Analysis',
    2: 'Device Analysis',
    3: 'OTT Analysis'
}

query_file = {'Detail': './soc_requests/getUserComplaintHandlingScenarioDetail.txt',
              'SrvQuality': './soc_requests/getUserComplaintHandlingSrvQuality.txt',
              'Suggestion': './soc_requests/getUserComplaintHandlingSuggestion.txt',
              'SummaryAnalyst': './soc_requests/getUserComplaintHandlingSummaryAnalyst.txt'}

auth_info = {'user': decrypt(cfg.SOC_USER),
             'password': decrypt(cfg.SOC_PASS)}


def get_dates(num_days):
    dates = []
    for i in range(num_days-1, 0, -1):
        # Start time for the day
        day_start = datetime.now().replace(microsecond=0, second=0,
                                           minute=0, hour=0) - timedelta(days=i)
        # End time for the day (just before the start of the next day)
        day_end = datetime.now().replace(microsecond=0, second=0, minute=0,
                                         hour=0) - timedelta(days=i-1, minutes=1)

        dates.append((day_start, day_end))

    # Add today's range
    today_start = datetime.now().replace(microsecond=0, second=0, minute=0, hour=0)
    today_end = datetime.now().replace(microsecond=0, second=0)
    dates.append((today_start, today_end))

    return dates


def ws_query(query, info, auth, msisdn):
    """
    A function to generate a POST request with a structured XML payload based on the query type.

    Parameters:
    query (str): The type of query to be executed.
    info (dict): A dictionary containing additional information for the query.
    auth (dict): A dictionary containing authentication information.
    msisdn (str): The MSISDN number for the query.

    Returns:
    requests.Response or None: The response object from the POST request or None in case of a timeout error.
    """
    # Calculate the TimeStamp for the query
    date = datetime.today() + timedelta(minutes=1)
    timestamp = int(datetime.timestamp(date))

    with open(query_file[query], 'r', encoding='utf-8') as filehandle:
        xml_query = filehandle.read()

    # structured XML
    payload = ''
    if (query == 'Detail') or (query == 'SrvQuality'):
        payload = xml_query.format(auth['user'], auth['password'], timestamp,
                                   msisdn, info['startTime'], info['endTime'], info['complaintScene'])
    elif query == 'Suggestion':
        payload = xml_query.format(auth['user'], auth['password'], timestamp, msisdn,
                                   info['startTime'], info['endTime'], COMPLAINT_SCENE[info['complaintScene']])
    elif query == 'SummaryAnalyst':
        payload = xml_query.format(auth['user'], auth['password'], timestamp, msisdn,
                                   info['startTime'], info['endTime'], info['complaintScene'],
                                   info['complaintDimension'])

    # headers
    headers = {
        'Content-Type': 'text/xml; charset=utf-8'
    }
    # POST request
    try:
        response = requests.request(
            "POST", info['url'], headers=headers, data=payload, verify=False, timeout=30)
        return response
    except requests.exceptions.Timeout:
        response = 'timeout'
        return response


def read_response(xml_resp, query):
    if query in ('Detail', 'SummaryAnalyst'):
        # Create a list with the attribute dictionaries for each "data" tag
        attrs = []
        for elem in xml_resp.find('dataset').find_all('data'):
            attrs.append(elem.attrs)
        # Create a new dataframe with the dictionary list
        df = pd.DataFrame.from_records(attrs)
        return df
    if query == 'SrvQuality':
        # Get all dataset tags
        datasets = xml_resp.find_all('dataset')

        # Get dictionary with the attributes for first "dataset/data" tag
        attrs = datasets[0].find('data').attrs

        # Get the text value from for first "dataset/data" tag
        data_txt = datasets[0].find('data').text
        attr_list = re.findall(r'"([^"]*)"', data_txt)
        other_atrr = ['Type', 'Customer Grade',
                      'Prepaid', 'PRIMARY OFFERING', 'CEI']
        for x in range(5):
            attrs[other_atrr[x]] = attr_list[x]

        # Create a new dataframe with the dictionary list
        df1 = pd.DataFrame.from_records([attrs])

        # Create a list with the attribute dictionaries for each "data" tag
        attrs = []
        for elem in datasets[1].find_all('data'):
            attrs.append(elem.attrs)

        # Create a new dataframe with the dictionary list
        df2 = pd.DataFrame.from_records(attrs)
        return df1, df2
    if query == 'Suggestion':
        # Create a list with the attribute dictionaries for each "data" tag
        sugg = ['SceneDescription', 'Suggestion', 'FutureAnalysis']
        attrs = []

        for item in sugg:
            attrs.append(xml_resp.find(item).attrs)
        # Create a new dataframe with the dictionary list
        df = pd.DataFrame.from_records(attrs)
        return df
    return pd.DataFrame()


def get_results(subscriber, complaint_scene, complaint_dimension, days, queries=None):
    if not queries:
        queries = ['Detail', 'SrvQuality']
    dates = get_dates(days)

    # Dictionary with info for the SOAP request
    query_info = {'url': cfg.API_SOC_URL,  # SOAP request URL
                  'complaintScene': complaint_scene,  # Voice complaint scene
                  'complaintDimension': complaint_dimension}  # Failure analysis complaint dimension

    # Initialize dataframes for each type of query
    df_detail = pd.DataFrame()
    df_srvquality = pd.DataFrame()
    voice_analysis = {}

    for date in dates:  # Iterate over start and end times for each day
        # Set start and end time for the SOAP request
        query_info['startTime'] = date[0]
        query_info['endTime'] = date[1]
        # Iterate over query types
        for query_type in queries:
            result = ws_query(query_type, query_info, auth_info,
                              subscriber)  # Send SOAP request
            # resp_code, xml_resp = check_response(result)
            if result == 'timeout':
                voice_analysis['data'] = 'timeout'
                return voice_analysis
            if result.status_code == HTTPStatus.OK:
                # Parse xml responde from WS
                xml_init = BeautifulSoup(result.content, 'xml')

                # Get the response xml that comes inside the envelope
                return_xml = xml_init.find('return').text
                xml_resp = BeautifulSoup(return_xml, 'xml')  # Parse xml

                # Get result code and message from WS response
                return_attr = xml_resp.find('Record').find('result').attrs

                resp_code = return_attr['code']
                if resp_code and resp_code == '0':
                    if query_type == 'SummaryAnalyst':  # If it is a SummaryAnalyst query
                        df_result = read_response(xml_resp, query_type)
                        if df_result is None:
                            return None
                        if not df_result.empty:
                            df_result['FaultTimes'] = df_result['FaultTimes'].astype(
                                int)
                            df_summary = pd.concat([df_summary, df_result])
                    elif query_type == 'Suggestion':  # If it is a Suggestion query
                        df_result = read_response(xml_resp, query_type)
                        df_suggestion = pd.concat([df_suggestion, df_result])
                    elif query_type == 'Detail':  # If it is a Detail query
                        df_result = read_response(xml_resp, query_type)
                        df_detail = pd.concat([df_detail, df_result])
                    elif query_type == 'SrvQuality':  # If it is a SrvQuality query
                        df1, _ = read_response(xml_resp, query_type)
                        df1 = df1.replace('--', np.nan)
                        df1['CEI'] = df1['CEI'].astype('Int64')
                        df_srvquality = pd.concat([df_srvquality, df1])

    if not df_detail.empty:
        df_detail.reset_index(inplace=True, drop=True)
        df_detail = df_detail.sort_values(by='Begintime', ascending=False)
        voice_analysis['data'] = True
        voice_analysis['Subscriber'] = subscriber
        voice_analysis['Device'] = df_detail.loc[0, 'Devicebrand']
        voice_analysis['Model'] = df_detail.loc[0, 'Devicemodel']
        voice_analysis['Accesstype'] = df_detail.Accesstype.unique()
        if complaint_scene == 1:
            voice_analysis['Transaction'] = df_detail.Transaction.unique()
        df_detail = df_detail.replace('--', np.nan)

        if not df_srvquality.empty:
            df_srvquality = df_srvquality[['DeviceModel',
                                          'DeviceBrand', 'DeviceOS', 'DeviceMode', 'CEI', 'VoLTE']]
            voice_analysis['cei'] = df_srvquality['CEI'].max()
            try:
                voice_analysis['device_mode'] = df_srvquality['DeviceMode'].mode()[
                    0]
            except KeyError:
                voice_analysis['device_mode'] = None
            try:
                voice_analysis['voltesupp'] = df_srvquality['VoLTE'].mode()[0]
            except KeyError:
                voice_analysis['voltesupp'] = None
        else:
            voice_analysis['cei'] = None
            voice_analysis['device_mode'] = None
            voice_analysis['volte_support'] = None
    else:
        voice_analysis['data'] = False

    return voice_analysis


if __name__ == '__main__':
    # Settings the warnings to be ignored
    warnings.filterwarnings('ignore')
    start_time = datetime.now()
    print('Start time: ', start_time)

    # complaintScene:
    # 1: 'Voice'
    # 2: 'Network Registration'
    # 3: 'SMS'
    # 4: 'Data'
    # 8: 'Facebook'
    # 21: 'YouTube'
    # 23: 'Instagram'
    # 24: 'WhatsApp'
    # 25: 'Netflix'

    # complaintDimension:
    # 0: 'Failure Analysis'
    # 1: 'Network Analysis'
    # 2: 'Device Analysis'
    # 3: 'OTT Analysis'

    # Define variables and query options
    LINEA = 3137584218
    COMPLAINT_DIMENSION = 0
    DAYS = 3

    # COMPLAINT_SCENE = 1
    # va_voz = get_results(LINEA, COMPLAINT_SCENE, COMPLAINT_DIMENSION, DAYS)
    # print(va_voz)

    lineas = pd.read_excel(
        './datasets/volte/Lineas_Pospago_Rentabilidad_20_11_2024_totalsms.xlsx')

    # Iterate over each line in lineas
    for index, row in lineas.iterrows():
        try:
            LINEA = row['MSISDN']
            print(f'{index+1}. LINEA: {LINEA}')
            volte_info = ms.get_volte_data(str(LINEA))

            if volte_info['timeout']:
                lineas.loc[index, 'revision'] = 'VoLTE service timeout'
                continue
            if not volte_info['valid_user']:
                lineas.loc[index, 'revision'] = 'Número no pertenece a Movistar'
                continue
            if volte_info['cardtype'] == 'SIM':
                lineas.loc[index, 'revision'] = 'Cambio de SIM'
                continue
            if volte_info['voltetag'] == 'FALSE':
                lineas.loc[index, 'revision'] = 'Aprovisionamiento'
                continue
            if volte_info['UE-Register-AtIMS'] == 'TRUE':
                lineas.loc[index, 'revision'] = 'OK'
                continue

            COMPLAINT_SCENE = 1
            va_voz = get_results(LINEA, COMPLAINT_SCENE,
                                    COMPLAINT_DIMENSION, DAYS)

            if va_voz['data'] == 'timeout':
                lineas.loc[index, 'revision'] = 'SOC service timeout'
                # lineas.loc[index, 'cei'] = None
                continue
            if va_voz['data']:
                if any('volte' in item for item in va_voz['Accesstype']):
                    lineas.loc[index, 'revision'] = 'OK'
                    # lineas.loc[index, 'cei'] = va_voz['cei']
                    continue
                if not va_voz['voltesupp'] == 'Support':
                    lineas.loc[index,
                                'revision'] = 'VoLTE Support no disponible'
                    # lineas.loc[index, 'cei'] = va_voz['cei']
                    continue
                if any('csfb' in item for item in va_voz['Accesstype']):
                    lineas.loc[index, 'revision'] = 'SMS Activar VoLTE'
                    # lineas.loc[index, 'cei'] = va_voz['cei']
                    continue

            COMPLAINT_SCENE = 4
            va_datos = get_results(LINEA, COMPLAINT_SCENE,
                                    COMPLAINT_DIMENSION, DAYS, ['Detail'])

            if va_datos['data']:
                if '4G' in va_datos['Accesstype']:
                    lineas.loc[index, 'revision'] = 'SMS Activar VoLTE'
                    # lineas.loc[index, 'cei'] = va_voz['cei']
                    continue
            if not va_datos['data'] and not va_voz['data']:
                lineas.loc[index, 'revision'] = 'No hay registros en SOC'
                # lineas.loc[index, 'cei'] = None
                continue
            lineas.loc[index, 'revision'] = 'Revision trafico 3G'
            # lineas.loc[index, 'cei'] = va_voz['cei']
        except Exception as e:
            lineas.loc[index, 'revision'] = e
            pass
    lineas.to_excel('./datasets/volte/Lineas_Pospago_Rentabilidad_20_11_2024_totalsms_revisado.xlsx', index=False)
    end_time = datetime.now()
    print('End time: ', end_time)
    print(f'Duration: {end_time - start_time}')
