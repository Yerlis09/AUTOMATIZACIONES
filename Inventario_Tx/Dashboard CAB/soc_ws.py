import re
import sqlite3
from http import HTTPStatus
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import requests

import config as cfg  # importamos las variables de config
import database as db
# importamos la función para desencriptar las credenciales
from decrypt import decrypt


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

techs = {'2G': 'GSM', '3G': 'UMTS', '4G': 'LTE'}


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

    proxies = {"http": None, "https": None}  # Desactiva el proxy

    # POST request
    try:
        response = requests.request(
            "POST", info['url'], headers=headers, data=payload, verify=False, timeout=30, proxies=proxies)
        return response
    except requests.exceptions.Timeout:
        print("soc service timeout error")
        response = 'timeout'
        return response


def check_response(response):
    if response == 'timeout':
        return None, None
    if response.status_code == HTTPStatus.OK:
        # Parse xml responde from WS
        xml_init = BeautifulSoup(response.content, 'xml')

        # Get the response xml that comes inside the envelope
        return_xml = xml_init.find('return').text
        xml_resp = BeautifulSoup(return_xml, 'xml')  # Parse xml

        # Get result code and message from WS response
        return_attr = xml_resp.find('Record').find('result').attrs

        return return_attr['code'], xml_resp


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
        print(df2)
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


def get_results(subscriber, complaint_scene, complaint_dimension, querys=None):
    if querys is None:
        querys = ['Detail', 'SrvQuality', 'SummaryAnalyst']
    # Previous day and actual day start and end times
    previous_day_st = datetime.now().replace(microsecond=0, second=0,
                                             minute=0, hour=0)-timedelta(days=1)
    previous_day_et = datetime.now().replace(microsecond=0, second=0,
                                             minute=0, hour=0)-timedelta(minutes=1)
    actual_day_st = datetime.now().replace(
        microsecond=0, second=0, minute=0, hour=0)
    actual_day_et = datetime.now().replace(microsecond=0, second=0)

    # List of tuples with start and end time for each day
    dates = [(previous_day_st, previous_day_et),
             (actual_day_st, actual_day_et)]

    # Dictionary with info for the SOAP request
    query_info = {'url': cfg.API_SOC_URL,  # SOAP request URL
                  'complaintScene': complaint_scene,  # Voice complaint scene
                  'complaintDimension': complaint_dimension}  # Failure analysis complaint dimension

    # Initialize dataframes for each type of query
    df_detail = pd.DataFrame()
    df_srvquality = pd.DataFrame()
    df_srvquality2 = pd.DataFrame()
    df_suggestion = pd.DataFrame()
    df_summary = pd.DataFrame()
    voice_analysis = {}

    for date in dates:  # Iterate over start and end times for each day
        # Set start and end time for the SOAP request
        query_info['startTime'] = date[0]
        query_info['endTime'] = date[1]
        # Iterate over query types
        for query_type in querys:
            result = ws_query(query_type, query_info, auth_info,
                              subscriber)  # Send SOAP request
            resp_code, xml_resp = check_response(result)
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
                    df1, df2 = read_response(xml_resp, query_type)
                    df1 = df1.replace('--', np.nan)
                    df1['CEI'] = df1['CEI'].astype('Int64')
                    df2['Value'] = df2['Value'].astype(int)
                    df_srvquality = pd.concat([df_srvquality, df1])
                    df_srvquality2 = pd.concat([df_srvquality2, df2])
            elif not resp_code or resp_code == '2':
                return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), voice_analysis

    voice_analysis['init_date'] = previous_day_st.strftime('%Y-%m-%d %H:%M:%S')
    voice_analysis['end_date'] = actual_day_et.strftime('%Y-%m-%d %H:%M:%S')
    if not df_summary.empty:
        df_summary = df_summary[['Lasthappentime', 'FaultTimes',
                                 'Causedescription', 'Transaction', 'Firsthappentime', 'Accesstype']]
        df_summary = df_summary.sort_values(
            by='Firsthappentime', ascending=False)

    if not df_detail.empty:
        df_detail.reset_index(inplace=True, drop=True)
        df_detail = df_detail.sort_values(by='Begintime', ascending=False)
        voice_analysis['data'] = True
        voice_analysis['Subscriber'] = subscriber
        voice_analysis['Device'] = df_detail.loc[0, 'Devicebrand']
        voice_analysis['Model'] = df_detail.loc[0, 'Devicemodel']
        voice_analysis['Accesstype'] = df_detail.Accesstype.unique()
        df_detail = df_detail.replace('--', np.nan)

        # Get the (CI, Accesstype) tuples where 'Cellname' is missing
        cell_ids = df_detail[(df_detail['Cellname'].isnull()) & (
            df_detail['Roamingstatus'] == 'No Roaming')][['CI', 'Accesstype']].drop_duplicates()

        cell_ids = cell_ids.dropna(subset=['CI'])
        if not cell_ids.empty:
            # Apply tech dict to the Accesstype values
            cell_ids['Accesstype'] = cell_ids['Accesstype'].map(techs)
            # Convert the 'CI' values from hex to int and form tuples with 'Accesstype'
            cell_ids = [(hex_to_int(row['CI']), row['Accesstype'])
                        for _, row in cell_ids.iterrows()]
            # cinums_df = get_cinums(cell_ids)
            cinums_df = db.get_cinums(cell_ids)

            cinums_df = cinums_df.rename(columns={'cellname': 'Cellname'})

            # Find duplicate Ids
            duplicate_ids = cinums_df[cinums_df.duplicated(
                'int_cellid', keep=False)]

            # Create a new DataFrame for results
            result = pd.DataFrame(columns=['int_cellid', 'Cellname'])

            # Process duplicates
            for cell_id in duplicate_ids['int_cellid'].unique():
                result = result.append(
                    {'int_cellid': cell_id, 'Cellname': f'Cell ID: {int(cell_id)}'}, ignore_index=True)

            # Process non-duplicates
            non_duplicates = cinums_df.drop_duplicates(
                'int_cellid', keep=False)
            cinums_df = result.append(non_duplicates, ignore_index=True)
            cinums_df['int_cellid'] = cinums_df['int_cellid'].astype('int')

            serving_cells_df = df_detail[[
                'CI', 'Cellname', 'Accesstype', 'Roamingstatus', 'Roamingoperator', 'IMSI']].copy()
            serving_cells_df['int_cellid'] = serving_cells_df['CI'].apply(
                hex_to_int)

            # Merge the original dataframe with the query result on 'cod' to fill missing 'name' values
            serving_cells_df = pd.merge(serving_cells_df, cinums_df,
                                        on='int_cellid', how='left', suffixes=('', '_new'))
            # Use 'name' where it is not None, otherwise use 'name_new'
            serving_cells_df['Cellname'] = serving_cells_df['Cellname'].combine_first(
                serving_cells_df['Cellname_new'])

            # Drop the 'name_new' column
            serving_cells_df.drop(
                columns=['Cellname_new', 'int_cellid', 'CI'], inplace=True)
        else:
            serving_cells_df = df_detail[[
                'Cellname', 'Accesstype', 'Roamingstatus', 'Roamingoperator', 'IMSI']].copy()

        serving_cells_df = serving_cells_df \
            .groupby(['Cellname', 'Accesstype', 'Roamingstatus', 'Roamingoperator'], dropna=False)['IMSI'] \
            .count() \
            .reset_index(name='Cantidad') \
            .sort_values(by='Cantidad', ascending=False)

        #CELDAS SERVIDORAS DE VOZ
        serving_cells_df.rename(columns={'Cellname': 'CINUM'}, inplace=True)
        cinums = serving_cells_df[serving_cells_df.Roamingstatus ==
                                  'No Roaming']['CINUM'].unique()
        # cell_names_df = get_cellnames(cinums)
        cell_names_df = db.get_cellnames(cinums)

        cell_names_df = cell_names_df.rename(columns={'cinum': 'CINUM', 'cellname': 'Cellname'})

        # CINUM REPETIDO TERMINADO EN 001
        serving_cells_df = pd.merge(
            serving_cells_df, cell_names_df, on='CINUM', how='left')

        # Apply the lambda function to add '*' to non-NaN values to the Roamingoperator column
        serving_cells_df['Roamingoperator'] = serving_cells_df['Roamingoperator'].apply(
            lambda x: x + ' - Roaming' if pd.notna(x) else x)

        # Replace NaN values in 'Cellname' column with values from the second dataframe
        serving_cells_df['Cellname'] = serving_cells_df['Cellname'].fillna(
            serving_cells_df['Roamingoperator'])

        # Drop the additional 'Cellname' column from the merge
        serving_cells_df.drop(
            columns=['Roamingstatus', 'Roamingoperator'], inplace=True)

        # Fill NaN values in 'Cellname' with corresponding 'CINUM' values where available
        serving_cells_df['Cellname'] = serving_cells_df['Cellname'].fillna(
            serving_cells_df['CINUM'])

        # Replace any remaining NaN values in 'Cellname' with 'Celda no identificada''
        serving_cells_df['Cellname'] = serving_cells_df['Cellname'].fillna(
            'Celda no identificada')

        voice_analysis['Srv Cell'] = serving_cells_df
    else:
        voice_analysis['data'] = False

    # If all values in CEI Column are NaN, take the first row
    if not df_srvquality.empty:
        df_srvquality = df_srvquality.replace('--', np.nan)
        df_srvquality = df_srvquality.dropna(how='all')
        if df_srvquality['CEI'].isnull().all():
            df_srvquality = df_srvquality.head(1)
        else:
            # Find the row with the highest CEI value
            df_srvquality = df_srvquality.nlargest(1, 'CEI')
        if not df_srvquality.empty:
            df_srvquality = df_srvquality.reset_index(drop=True)
            voice_analysis['voltesupp'] = df_srvquality.loc[0, 'VoLTE']

    # Group by 'Counter' and sum 'Value'
    if not df_srvquality2.empty:
        df_srvquality2 = df_srvquality2.groupby('Counter', as_index=False).agg({
            'Value': 'sum', 'unit': 'first'})

    # voice_analysis = CELDAS SERVIDORAS DE VOZ
    print("CELDAS SERVIDORAS DE VOZ: ", voice_analysis)
    return df_detail, df_srvquality, df_srvquality2, df_summary, voice_analysis


def get_cinums(cellids_list):
    """
    Get CINUMs based on a list of cell IDs. 
    """
    # Construct the SQL query
    query_template = "SELECT cell_id as int_cellid, cinum as Cellname FROM mapper_nacional WHERE "
    conditions = " OR ".join(
        [f"(cell_id = {ci} AND tecnologia = '{tech}')" for ci, tech in cellids_list])
    sql_query = query_template + conditions

    # Open connection to DB SQLite
    conn = sqlite3.connect(cfg.DB_NAME + '.sqlite', check_same_thread=False)

    sql_query = pd.read_sql_query(sql_query, conn)

    return sql_query


def get_cellnames(cinums_list):
    """
    Get cell names based on a list of cell IDs.

    Parameters:
    - cellids_list: a list of cell IDs to retrieve names for

    Returns:
    - cell_name: a list of tuples containing cell_id and cinum for the given cell IDs
    """
    sql_query = f"""
    SELECT cinum as CINUM, mtx_site_id || ' - ' || nombre AS Cellname
    FROM mapper_nacional
    WHERE cinum in ('{"', '".join(str(element) for element in cinums_list)}');"""

    # Open connection to DB SQLite
    conn = sqlite3.connect(cfg.DB_NAME + '.sqlite', check_same_thread=False)

    sql_query = pd.read_sql_query(sql_query, conn)

    return sql_query


def get_data_traffic(subs):
    """
    A function to retrieve data traffic information based on the given subscription.
    :param subs: Subscription information to filter the data traffic.
    :return: True if 4G technology is present in the data, False otherwise.
    """
    query_info = {
        'url': cfg.API_SOC_URL,  # SOAP request URL
        'startTime': datetime.now().replace(microsecond=0, second=0, minute=0, hour=0)-timedelta(days=1),
        'endTime': datetime.now().replace(microsecond=0, second=0, minute=0, hour=0)-timedelta(minutes=1),
        'complaintScene': 2,
        'complaintDimension': 1
    }
    result = ws_query('SummaryAnalyst', query_info, auth_info, subs)
    df = read_response(result, 'SummaryAnalyst')
    if not df.empty:
        tech = df.Accesstype.dropna().unique()
        if '4G' in tech:
            return True
        return False
    return False


if __name__ == '__main__':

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
    LINEA = 3174048137
    COMPLAINT_SCENE = 4
    COMPLAINT_DIMENSION = 0
    #df_1, df_2, df_3, df_4, overview_dict = get_results(
    #    LINEA, COMPLAINT_SCENE, COMPLAINT_DIMENSION, ['Detail'])
    df_1, df_2, df_3, df_4, overview_dict = get_results(
        3164956456, COMPLAINT_SCENE, COMPLAINT_DIMENSION, ['SrvQuality'])
        
    # df_1.to_csv('C:/Users/richy/downloads/data.csv', index=False)
    print(df_1)
    # print(df_2)
    # print(df_3)
    # print(df_4)
    print(overview_dict)
