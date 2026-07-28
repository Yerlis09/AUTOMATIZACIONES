from datetime import datetime
import pandas as pd
import requests

import config as cfg
# importamos la función para desencriptar las credenciales
from decrypt import decrypt


def query_perfomance(cinum):
    oslc_where = f'REP_MULTIASSETLOCCI.CINUM="{cinum}"'

    query_params = {
        'savedQuery': 'INCIDENT:RESTQCINUM',
        'oslc.select': 'ticketid,description,status,cinum,hierarchypath,affectedstart,affectedfinish,\
            rel.classstructure{description},rel.incidentmultiassetloci_afec{multiid,duration,cinum}',
        'opmodeor': 1,
        'oslc.where': oslc_where}

    url = cfg.BASE_URL_DEV

    for key, value in query_params.items():
        url += f'{key}={value}&'

    try:
        response = requests.request(
            "GET", url, headers={}, data={}, auth=(decrypt(cfg.MAXIMO_USER), decrypt(cfg.MAXIMO_PASS)), timeout=60)
        response_data = response.json()
        if response_data:
            if response_data["rdfs:member"]:
                # Convert the list of dictionaries to a DataFrame
                data_df = pd.DataFrame(response_data["rdfs:member"])
                # Extract description value from the list in classstructure column
                data_df['classstructure'] = data_df['classstructure'].apply(
                    lambda x: x[0]['description'])
                # Convert the 'date' column to datetime type with timezone information
                data_df['spi:affectedstart'] = pd.to_datetime(
                    data_df['spi:affectedstart']).dt.tz_convert(None)
                return data_df
        return pd.DataFrame()
    except requests.exceptions.Timeout:
        print("Maximo endpoint timeout error")
        return pd.DataFrame()
    except requests.exceptions.ProxyError:
        print("Maximo endpoint proxy error")
        return pd.DataFrame()


def filter_incidents(incidents_df, num_months=3):
    if not incidents_df.empty:
        # Calculate the start date of the last month
        last_month = datetime.now() - pd.DateOffset(months=num_months)

        # Filter the DataFrame based on the date range
        filtered_df = incidents_df[(incidents_df['spi:affectedstart'] >= last_month) & (
            incidents_df['classstructure'].str.contains('PERFORMANCE'))]
        print(filtered_df)
        return filtered_df
    return pd.DataFrame()


if __name__ == '__main__':

    # CINUM = 'UE1586_TIBABUYES_6'
    # query_result = query_perfomance(CINUM)
    # df = filter_incidents(query_result)
    # print(query_result)
    # print(df)

    maximo_df = pd.DataFrame()
#, 'MLB_TIBA_510356_004'
    cinums = ['MLE_TBOG_520345_005', 'MLE_TBOG_520345_008', 'MLE_TBOG_520345_021']
    #cinums = ['MLB_TVIC_510925_008', 'MLC_TVIC_500925_009', 'MLB_TBOG_510739_008']
    for cell in cinums:
        query_result = query_perfomance(cell)
        print(f"DF query_perfomance: ", query_result)
        df = filter_incidents(query_result)
        print(f"DF filter_incidents: ", df)
        maximo_df = pd.concat([maximo_df, df])
        print(f"maximo_df concat: ", maximo_df)

    maximo_df = maximo_df[['spi:ticketid', 'spi:status', 'spi:description', 'spi:affectedstart',
                           'classstructure', 'spi:cinum']]
    print(f"maximo_df  2: ", maximo_df)
    maximo_df = maximo_df.rename(columns={'spi:ticketid': 'Ticket', 'spi:status': 'Estado',
                                          'spi:description': 'Descripción', 'spi:affectedstart': 'Fecha Inicio',
                                          'classstructure': 'Tipo', 'spi:cinum': 'Articulo'})
    print(f"maximo_df  rename: ", maximo_df)
