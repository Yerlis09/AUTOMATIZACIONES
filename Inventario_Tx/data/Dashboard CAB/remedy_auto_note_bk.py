import json
import re
import sys
import requests
import pandas as pd

import config as cfg
import soc_ws as soc
import microservices as ms
import maximo as mx
import remedy as rmdy
import database as db


def check_coordinates_format(latitude, longitude):
    # Regular expressions for latitude and longitude validation
    latitude_pattern = r"^[-+]?([1-8]?\d(\.\d+)?|90(\.0+)?)"
    longitude_pattern = r"^[-+]?(180(\.0+)?|((1[0-7]\d)|([1-9]?\d))(\.\d+)?)$"

    # Convert latitude and longitude to string format for validation
    lat_str = str(latitude)
    lon_str = str(longitude)

    # Check if the latitude and longitude are within valid ranges
    if re.match(latitude_pattern, lat_str) and re.match(longitude_pattern, lon_str):
        return latitude, longitude
    return 9999, 9999


def get_coverage(inc_df):
    df_filtered = inc_df[['latitud', 'longitud']].copy()
    df_filtered = df_filtered.rename(
        columns={'latitud': 'latitude', 'longitud': 'longitude'})

    df_filtered[['latitude', 'longitude']] = df_filtered.apply(lambda row: check_coordinates_format(
        row['latitude'], row['longitude']), axis=1, result_type='expand')
    coords_dict = df_filtered.to_dict('index')

    headers = {"Content-Type": "application/json"}
    query_dict = {"coords": coords_dict,
                  "tech": ['LTE', 'UMTS']}

    try:
        api_response = requests.post(
            cfg.API_COV_ENDPOINT, data=json.dumps(query_dict), headers=headers, timeout=600)
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
        return None

    if api_response is None:
        inc_df[['LTE_coverage', 'UMTS_coverage']
               ] = "Error al consultar la cobertura"
        return inc_df
    if api_response.status_code == 200 and not api_response is None:
        # Load JSON and extract json_data
        api_data = json.loads(api_response.text)
        json_data = api_data.get('json_data', [])

        # Convert API response JSON to DataFrame
        api_df = pd.DataFrame(json_data)
        api_df = api_df[api_df.columns.difference(
            ['key', 'latitude', 'longitude'])]

        api_df['LTE_coverage'] = api_df['LTE_coverage'] + \
            ': ' + api_df['LTE_signal_level']
        api_df['UMTS_coverage'] = api_df['UMTS_coverage'] + \
            ': ' + api_df['UMTS_signal_level']

        api_df[['LTE_coverage', 'UMTS_coverage']] = api_df[['LTE_coverage', 'UMTS_coverage']]\
            .replace('Coordenada inválida: ', 'Coordenada inválida', regex=True)
        api_df[['LTE_coverage', 'UMTS_coverage']] = api_df[['LTE_coverage', 'UMTS_coverage']]\
            .replace('Sin cobertura: ', 'Sin cobertura', regex=True)

        # Merge DataFrames based on the "key" column
        merged_df = pd.merge(
            inc_df, api_df[['LTE_coverage', 'UMTS_coverage']], left_index=True, right_index=True, how='left')

        return merged_df

    coverage_msg = "Error al consultar la cobertura"
    return coverage_msg


def get_soc_info(linea, comp_scene, comp_dimension, querys):
    soc_msg = None
    device_info = "No fue posible consultar información del dispositivo"
    serving_cells = None
    query_dates = None

    try:
        linea = int(linea)
    except (ValueError, TypeError):
        print('Numero de linea invalido, no se consulta SOC')
        soc_msg = "Número de línea inválido"
        return soc_msg, '', device_info + ". " + soc_msg, query_dates

    scene = 'Voz' if comp_scene == 1 else 'Datos'
    print(f'Consultando SOC {scene} para línea {linea}...')
    volte_support = 'N/D'
    df_detail, df_srvquality, _, _, voice_analysis = soc.get_results(
        linea, comp_scene, comp_dimension, querys)
    if not voice_analysis:
        soc_msg = "Consulta de SOC no disponible"
        return soc_msg, '', device_info + ". " + soc_msg, query_dates
    if voice_analysis['data']:
        query_dates = [voice_analysis['init_date'], voice_analysis['end_date']]
        if not df_srvquality.empty:
            cei = df_srvquality.iloc[0]['CEI']
            device_mode = df_srvquality.iloc[0]['DeviceMode']
            roaming = df_srvquality.iloc[0]['Roaming']
            volte_support = df_srvquality.iloc[0]['VoLTE']
        else:
            cei = None
            device_mode = None
            roaming = None
            volte_support = None

        if not df_detail.empty:
            # Create dict for storage Device Info
            device_info = {"Marca Dispositivo": df_detail.iloc[0]['Devicebrand'],
                           "Modelo Dispositivo": df_detail.iloc[0]['Devicemodel'],
                           "OS Dispositivo": df_detail.iloc[0]['DeviceOS'],
                           "Modos Soportados": device_mode,
                           "Soporte VoLTE": volte_support,
                           "Roaming": roaming,
                           "CEI (Customer Experience Indicator)": cei}

            # Serving Cells
            serving_cells = voice_analysis['Srv Cell'].dropna().head(5)
        print(f'Consulta SOC {scene} finalizada!')
        return soc_msg, serving_cells, device_info, query_dates

    soc_msg = f"La línea no registra actividad de {scene}."
    print(f'Consulta SOC {scene} finalizada!')
    return soc_msg, '', device_info + ". La línea no registra actividad", query_dates


def get_acbt_info(serv_data_cells, serv_voice_cells):
    if not isinstance(serv_voice_cells, str):
        serv_voice_cells = pd.DataFrame(serv_voice_cells)
    else:
        voice_cells = []
    if not isinstance(serv_data_cells, str):
        serv_data_cells = pd.DataFrame(serv_data_cells)
    else:
        data_cells = []

    if not isinstance(serv_voice_cells, pd.DataFrame) and not isinstance(serv_data_cells, pd.DataFrame):
        acbt_msg = 'No hay celdas servidoras para consultar'
        print(acbt_msg)
        return acbt_msg
    if not isinstance(serv_voice_cells, pd.DataFrame):
        data_cells = serv_data_cells['CINUM'].to_list()
        cells = data_cells
    elif not isinstance(serv_data_cells, pd.DataFrame):
        voice_cells = serv_voice_cells['CINUM'].to_list()
        cells = voice_cells
    else:
        voice_cells = serv_voice_cells['CINUM'].to_list()
        data_cells = serv_data_cells['CINUM'].to_list()
        cells = voice_cells + data_cells

    # Consulta ACBT Voz y Datos
    print('Consultando Incidentes en ACBT...')

    acbt_df = db.get_acbt_info(cells)
    # acbt_df = db.get_acbt_info_sqlite(cells)
    if not acbt_df.empty:
        acbt_df['alta_carga'] = acbt_df['alta_carga'].astype(int)
        acbt_df['bajo_throughput'] = acbt_df['bajo_throughput'].astype(int)
        acbt_df['BC-BT'] = acbt_df.apply(lambda row: 1 if row['alta_carga']
                                         == 0 and row['bajo_throughput'] == 1 else 0, axis=1)
        # Agregar columna "Servidora" para identificar el tipo de celda
        acbt_df['Servidora'] = acbt_df['eutrancellfdd'].apply(
            lambda x: 'Voz' if x in voice_cells else ('Datos' if x in data_cells else None))
        acbt_df = acbt_df[['week', 'eutrancellfdd', 'Servidora', 'users_rrconnected_avg',
                           'throughputcell_dl_mbps', 'prb_dl_avail', 'prb_dl_used', 'cqi', 'banda_bw',
                           'alta_carga__bajo_th', 'BC-BT']]
        acbt_df = acbt_df.rename(columns={'week': 'Semana', 'eutrancellfdd': 'Celda',
                                          'users_rrconnected_avg': 'Users RRC Conn (Avg)',
                                          'throughputcell_dl_mbps': 'Tph Cell DL (Mbps)',
                                          'prb_dl_avail': 'PRB DL Avail', 'prb_dl_used': 'PRB DL Used', 'cqi': 'CQI',
                                          'banda_bw': 'Banda-BW', 'alta_carga__bajo_th': 'AC-BT'})
        acbt_df = acbt_df[(acbt_df['AC-BT'] == 1) |
                          (acbt_df['BC-BT'] == 1)]
        if not acbt_df.empty:
            print('Consulta ACBT finalizada!')
            return acbt_df[['Celda', 'Servidora', 'AC-BT', 'BC-BT']]
    acbt_msg = 'No se encontraron registros de ACBT en celdas servidoras'
    print(acbt_msg)
    print('Consulta ACBT finalizada!')
    return acbt_msg


def get_maximo_info(serv_voice_cells):
    # Consulta Maximo
    print('Consultando Incidentes en Maximo...')
    if not isinstance(serv_voice_cells, str):
        serv_voice_cells = pd.DataFrame(serv_voice_cells)

    if isinstance(serv_voice_cells, pd.DataFrame):
        voice_cells = serv_voice_cells.CINUM.to_list()
        maximo_df = pd.DataFrame()
        for cinum in voice_cells:
            query_result = mx.query_perfomance(cinum)
            df = mx.filter_incidents(query_result)
            maximo_df = pd.concat([maximo_df, df])

        if not maximo_df.empty:
            maximo_df = maximo_df[['spi:ticketid', 'spi:status', 'spi:description', 'spi:affectedstart',
                                   'classstructure', 'spi:cinum']]
            maximo_df = maximo_df.rename(columns={'spi:ticketid': 'Ticket', 'spi:status': 'Estado',
                                                  'spi:description': 'Descripción', 'spi:affectedstart': 'Fecha Inicio',
                                                  'classstructure': 'Tipo', 'spi:cinum': 'Articulo'})
            maximo_msg = maximo_df[['Articulo', 'Ticket', 'Fecha Inicio']]
        else:
            maximo_msg = 'No se encontraron incidentes en celdas servidoras'
    else:
        maximo_msg = 'No hay celdas servidoras para consultar'
        print(maximo_msg)
    print('Consulta Maximo finalizada!')
    return maximo_msg


def get_provisioning_info(linea):
    try:
        linea = int(linea)
    except (ValueError, TypeError):
        return "Número de línea inválido"

    # Consulta Aprovisionamiento
    volte_info = ms.get_volte_data(str(linea))
    if volte_info['timeout']:
        return 'No fue posible consultar la línea en este momento'
    if not volte_info['valid_user']:
        return 'Número no pertenece a Movistar'

    return volte_info


def format_resume(coverage, device_info_voz, device_info_datos, query_dates, serv_voice_cells, serv_data_cells,
                  provisioning, acbt, maximo):
    print('Generando resumen...')
    if not isinstance(serv_voice_cells, str):
        serv_voice_cells = pd.DataFrame(serv_voice_cells)
    if not isinstance(serv_data_cells, str):
        serv_data_cells = pd.DataFrame(serv_data_cells)
    if not isinstance(acbt, str):
        acbt = pd.DataFrame(acbt)
    if not isinstance(maximo, str):
        maximo = pd.DataFrame(maximo)

    # Device info
    dev_text = 'Información de Dispositivo 📱\n\n'
    if isinstance(device_info_voz, dict):
        for key in device_info_voz:
            dev_text += f'{key}: {device_info_voz[key]}\n'
    elif isinstance(device_info_datos, dict):
        for key in device_info_datos:
            dev_text += f'{key}: {device_info_datos[key]}\n'
    else:
        dev_text += "No es posible obtener la informacón del dispositivo\n" + \
            device_info_voz + "\n"
    dev_text += '___________________________________________________\n\n'

    # Provisioning info
    volte_text = 'Información de Aprovisionamiento 🔧\n\n'
    if not isinstance(provisioning, str):
        volte_text += f"IMSI: {provisioning['imsi']}\n"
        volte_text += f"Tipo SIM: {provisioning['cardtype']}\n"
        volte_text += f"VoLTE Tag: {provisioning['voltetag']}\n"
        volte_text += f"Registrado en IMS: {provisioning['UE-Register-AtIMS']}\n"
    else:
        volte_text += provisioning + '\n'
    volte_text += '___________________________________________________\n\n'

    # Coverge info
    cov_text = 'Información de Cobertura 📶\n\n'
    if not coverage is None:
        cov_text += f"Cobertura LTE: {coverage.split(',')[0]}\n"
        try:
            cov_text += f"Cobertura UMTS: {coverage.split(',')[1]}\n"
        except IndexError:
            cov_text += f"Cobertura UMTS: {coverage}\n"
    cov_text += '___________________________________________________\n\n'

    # Voice serving cells info
    scells_voz_text = 'Celdas Servidoras Voz 📞*\n\n'
    if isinstance(serv_voice_cells, pd.DataFrame):
        df_serv_voice_cells = pd.DataFrame(serv_voice_cells)
        total_voice_events = df_serv_voice_cells['Cantidad'].sum()
        for index_x, row_x in df_serv_voice_cells.iterrows():
            scells_voz_text += f'{index_x+1}. '
            scells_voz_text += f'{row_x.Cellname} ({row_x.Cantidad}/{total_voice_events})\n'
    else:
        scells_voz_text += serv_voice_cells + '\n'
    scells_voz_text += '___________________________________________________\n\n'

    # Data serving cells info
    scells_datos_text = 'Celdas Servidoras Datos 📄*\n\n'
    if isinstance(serv_data_cells, pd.DataFrame):
        df_serv_data_cells = pd.DataFrame(serv_data_cells)
        total_data_events = df_serv_data_cells['Cantidad'].sum()
        for index_x, row_x in df_serv_data_cells.iterrows():
            scells_datos_text += f'{index_x+1}. '
            scells_datos_text += f'{row_x.Cellname} ({row_x.Cantidad}/{total_data_events})\n'
    else:
        scells_datos_text += serv_data_cells + '\n'
    scells_datos_text += '___________________________________________________\n\n'

    # ACBT info
    acbt_text = 'Información Alta Carga Bajo Thp (ACBT) 🚦\n\n'
    if isinstance(acbt, pd.DataFrame):
        for index_x, row_x in acbt.iterrows():
            if row_x['AC-BT'] and row_x['BC-BT']:
                acbt_aux = "ACBT: Si - BCBT: Si"
            elif row_x['AC-BT']:
                acbt_aux = "ACBT: Si"
            elif row_x['BC-BT']:
                acbt_aux = "BCBT: Si"
            acbt_text += f'{index_x+1}. {row_x.Celda} ({row_x.Servidora}): {acbt_aux}\n'
    else:
        acbt_text += acbt + '\n'
    acbt_text += '___________________________________________________\n\n'

    # Maximo info
    maximo_text = 'Incidentes de Performance 📉\n\n'
    if isinstance(maximo, pd.DataFrame):
        for index_x, row_x in maximo.iterrows():
            maximo_text += f"{index_x+1}. Articulo: {row_x.Articulo} - Ticket: {row_x.Ticket} - \
                Fecha Inicio: {row_x['Fecha Inicio']}\n"
    else:
        maximo_text += maximo + '\n'
    maximo_text += '___________________________________________________\n\n'

    if query_dates is not None:
        notas = '* Celdas servidoras (Voz y Datos) se calculan por eventos en SOC (num eventos / num total de eventos).'
        notas += f'\nLa consulta SOC se realizó entre {query_dates[0]} y {query_dates[1]}.\n'
    else:
        notas = '* Celdas servidoras (Voz y Datos) se calculan por eventos en SOC (num eventos / num total de eventos).'
    disclaimer = '\n\n Nota: Información generada automáticamente por la herramienta AURA.'

    resume_text = dev_text + volte_text + cov_text + scells_voz_text + scells_datos_text +\
        acbt_text + maximo_text + notas + disclaimer

    return resume_text


if __name__ == "__main__":
    # Get latest incidents
    latest_incidents = db.get_latest_incidents()
    if isinstance(latest_incidents, str):
        print(latest_incidents)
        sys.exit(0)

    # COVERAGE INFO
    latest_incidents = get_coverage(latest_incidents)
    if isinstance(latest_incidents, str):
        print(latest_incidents)
        sys.exit(0)

    for index, row in latest_incidents.iterrows():
        incidente = row['numero_incidente']
        print(f'Analizando incidente {incidente}')

        # REMEDY LOGIN
        token_key, login_msg = rmdy.remedy_login()

        if token_key is None:
            print(login_msg)
            continue

        inc_status = rmdy.remedy_get_status(token_key, incidente)
        if inc_status is None:
            continue
        if inc_status not in ['Assigned', 'In Progress', 'Pending']:
            continue

        cel = row['linea_que_presenta_la_falla']

        # SOC INFO
        for COMPLAINT_SCENE in [1, 4]:
            COMPLAINT_DIMENSION = 0

            if COMPLAINT_SCENE == 1:
                soc_info_voz, serving_cells_info_voz, dev_info_voz, soc_dates = get_soc_info(
                    cel, COMPLAINT_SCENE, COMPLAINT_DIMENSION, ['Detail'])
            else:
                soc_info_datos, serving_cells_info_datos, dev_info_datos, _ = get_soc_info(
                    cel, COMPLAINT_SCENE, COMPLAINT_DIMENSION, ['Detail'])

        # PROVISIONING INFO
        aprovi_info = get_provisioning_info(cel)

        # ACBT INFO
        acbt_info = get_acbt_info(
            serving_cells_info_datos, serving_cells_info_voz)

        # MAXIMO INFO
        maximo_info = get_maximo_info(serving_cells_info_voz)

        # RESUME FORMAT
        cov_info = latest_incidents.loc[index, "LTE_coverage"] + \
            "," + latest_incidents.loc[index, "UMTS_coverage"]
        resumen = format_resume(cov_info, dev_info_voz, dev_info_datos, soc_dates, serving_cells_info_voz,
                                serving_cells_info_datos, aprovi_info, acbt_info, maximo_info)

        # REMEDY ADD Note
        note_response = rmdy.remedy_add_note(
            token_key, incidente, resumen)

        print(note_response)
