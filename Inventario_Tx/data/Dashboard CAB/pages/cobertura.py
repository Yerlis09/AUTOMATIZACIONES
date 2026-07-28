
import base64
import io
import re
import json
import requests
import pandas as pd
from datetime import datetime, timedelta
from dash.dependencies import Input, Output, State
from dash import dcc, html, callback, register_page
import dash_bootstrap_components as dbc
from dash_iconify import DashIconify
from flask_login import login_required
from flask import session

import config as cfg
import database as db


register_page(__name__)

DISCLAIMER = """* La información de cobertura es una aproximación a la realidad ya que corresponde a una simulación
 teórica del nivel de señal que se podría tener en exteriores y que también podría variar dependiendo de la zona,
 tráfico, topología del terreno. Los niveles de potencia dependerán adicionalmente de las características propias
 del terminal."""

df_temp = pd.DataFrame()


def check_coordinates_columns(df):
    # List of possible variations for Latitude and Longitude columns
    latitude_variations = ['Lat', 'lat', 'latitude', 'Latitude',
                           'Latitud', 'latitud', 'LAT',  'LATITUDE',  'LATITUD']
    longitude_variations = ['Lon', 'lon', 'longitude', 'Longitude',
                            'Longitud', 'longitud', 'LON', 'LONGITUDE', 'LONGITUD']

    # Find matching Latitude columns
    matching_latitude_columns = [
        column for column in df.columns if column in latitude_variations]
    # Find matching Longitude columns
    matching_longitude_columns = [
        column for column in df.columns if column in longitude_variations]

    return matching_latitude_columns, matching_longitude_columns


def check_coordinates_format(latitude, longitude):
    # Regular expressions for latitude and longitude validation
    latitude_pattern = r"^[-+]?([1-8]?\d(\.\d+)?|90(\.0+)?)"
    longitude_pattern = r"^[-+]?(180(\.0+)?|((1[0-7]\d)|([1-9]?\d))(\.\d+)?)$"

    # Convert latitude and longitude to string format for validation
    lat_str = str(latitude)
    lon_str = str(longitude)

    # Check if the latitude and longitude are within valid ranges
    if re.match(latitude_pattern, lat_str) and re.match(longitude_pattern, lon_str):
        return round(latitude, 6), round(longitude, 6)
    return 9999, 9999


def api_query(query_dict, tech_list):
    headers = {"Content-Type": "application/json"}
    query_dict = {"coords": query_dict,
                  "tech": tech_list}
    try:
        r = requests.post(
            cfg.API_COV_ENDPOINT,
            json=query_dict,  # mejor que data=json.dumps(...)
            headers=headers,
            timeout=(10, 3600),
            proxies={"http": None, "https": None},
        )
        return r
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
        return None


@login_required
def layout():
    return dbc.Container(
        [
            html.H5(["Consulta de cobertura móvil"],
                    style={'padding-bottom': '10px', 'font-weight': 'normal'}),
            html.P("""Esta herramienta te permite conocer la cobertura de nuestro servicio móvil para las tecnologías
                    3G y 4G a nivel nacional. Puedes consultar diferentes ubicaciones a partir de un archivo con las
                    coordenadas latitud y longitud en formato decimal (ej. 6.24436,-75.66361) de cada punto.
                    Sigue estos pasos:"""),
            html.P(
                "• Puedes descarga el archivo template y llénalo con las coordenadas que quieres consultar."),
            html.Div(dbc.Button(
                [
                    "Descargar Template",
                    DashIconify(icon="et:download", width=35, style={
                                'padding-left': '10px'})
                ],
                outline=True,
                color="primary", className="me-1",
                id='download_btn_tmp'
            )
            ),
            html.Br(),
            dcc.Download(id="download-template"),
            html.P(
                """• Selecciona las tecnologías para las cuales deseas conocer la cobertura:"""),

            dbc.Checklist(
                options=[
                    {"label": html.Span([
                        "UMTS",
                        DashIconify(icon="fluent:cellular-3g-20-regular", width=30, style={'padding-left': '10px'})
                    ]), "value": "UMTS"},
                    
                    {"label": html.Span([
                        "LTE",
                        DashIconify(icon="fluent:cellular-4g-20-regular", width=30, style={'padding-left': '10px'})
                    ]), "value": "LTE"},
                    
                    {"label": html.Span([
                        "LTE Despliegue 2025",
                        DashIconify(icon="fluent:cellular-4g-20-regular", width=30, style={'padding-left': '10px'})
                    ]), "value": "UNIRED"},
                    
                    {"label": html.Span([
                        "NR",
                        DashIconify(icon="fluent:cellular-5g-20-regular", width=30, style={'padding-left': '10px'}),
                        dbc.Badge("New", color="danger", pill=True, style={"margin-left": "10px"})
                    ]), "value": "NR"},
                ],
                labelCheckedClassName="text-success",
                inputCheckedClassName="border border-success bg-success",
                value=["LTE"],
                id="checklist-inline-input",
                inline=True,
            ),

            html.Br(),
            html.P("""• Sube el archivo a la plataforma, arrastrando el archivo o haciendo clic en el siguiente
                    recuadro. Espera unos segundos mientras procesamos tu información."""),
            dcc.Upload(
                id='upload-data',
                children=html.Div([
                    'Drag and Drop or ',
                    html.A('Select File')
                ]),
                style={
                    'width': '50%',
                    'height': '60px',
                    'lineHeight': '60px',
                    'borderWidth': '1px',
                    'borderStyle': 'dashed',
                    'borderRadius': '5px',
                    'textAlign': 'center',
                    'margin': '10px'
                }
            ),
            dcc.Loading(
                [
                    html.Br(),
                    dbc.Row(
                        [
                            dbc.Col(html.H5('Vista Previa *')),
                            dbc.Col(dbc.Button("Descargar Cobertura", outline=True,
                                               color="success", className="me-1",
                                               id='download_btn_cov'),
                                    style={'text-align': 'end'}),
                            dcc.Download(id="download-data")
                        ],
                        id='table-header',
                        style={'visibility': 'hidden'}
                    ),
                    html.Br(),
                    html.Div(id="table-container"),
                    dcc.Store(id='data-store'),
                ],
                id="loading-1",
                type="dot",
            ),
            dbc.Toast(
                id="positioned-toast",
                header="Error al procesar archivo",
                is_open=False,
                dismissable=True,
                duration=4000,
                icon="danger",
                # top: 66 positions the toast below the navbar
                style={"position": "fixed", "top": 66,
                       "right": 10, "width": 350},
            )
        ],
        style={'padding': '2rem', 'min-height': 'calc(-60px + 100vh)'}
    )


@callback(
    Output("download-template", "data"),
    Input("download_btn_tmp", "n_clicks"),
    prevent_initial_call=True,
)
def func(_):
    return dcc.send_file(
        "./datasets/template.xlsx"
    )


@callback(Output("table-header", "style", allow_duplicate=True),
          Input("upload-data", "filename"), prevent_initial_call=True)
def hide_table_header(filename):
    if filename:
        return {'visibility': 'hidden'}
    return None

def obtener_fecha_formateada():
    fecha_actual = datetime.now()
    fecha_formateada = fecha_actual.strftime('%b-%y').lower()
    return fecha_formateada

def convertir_fecha(abbr_date):
    if isinstance(abbr_date, str):
        meses = {
            "jan": "Enero", "feb": "Febrero", "mar": "Marzo", "apr": "Abril",
            "may": "Mayo", "jun": "Junio", "jul": "Julio", "aug": "Agosto",
            "sep": "Septiembre", "oct": "Octubre", "nov": "Noviembre", "dec": "Diciembre"
        }
        try:
            mes_abbr, anio = abbr_date.split("-")
            mes_abbr = mes_abbr.lower()
            if mes_abbr not in meses:
                raise ValueError("Mes abreviado no válido")
            anio_completo = "20" + anio  # Asume siglo 2000
            return f"{meses[mes_abbr]}, {anio_completo}"
        except Exception as e:
            return abbr_date
    else:
        return abbr_date

def comparar_fechas(fecha1, fecha2):
    if isinstance(fecha1, str) and isinstance(fecha2, str):
        meses = {
            'ene': 1,
            'jan': 1,
            'feb': 2,
            'mar': 3,
            'abr': 4,
            'apr': 4,
            'may': 5,
            'jun': 6,
            'jul': 7,
            'ago': 8,
            'aug': 8,
            'sep': 9,
            'oct': 10,
            'nov': 11,
            'dic': 12,
            'dec': 12
        }
        def convertir_fecha(fecha):
                mes, anio = fecha.split('-')
                mes_num = meses[mes]
                anio_num = int('20' + anio)  
                return (anio_num, mes_num)
        fecha1_convertida = convertir_fecha(fecha1)
        fecha2_convertida = convertir_fecha(fecha2)
        return fecha1_convertida > fecha2_convertida
    else:
        return False

@callback(
    Output("table-header", "style"),
    Output("table-container", "children"),
    Output("positioned-toast", "is_open"),
    Output("positioned-toast", "children"),
    Output("data-store", "data"),
    Output('upload-data', 'contents'),
    Input("upload-data", "contents"),
    Input("upload-data", "filename"),
    State("checklist-inline-input", "value"), prevent_initial_call=True)
def data_preview(contents, filename, tech_list):
    if tech_list:
        if contents is not None:
            _, content_string = contents.split(',')
            decoded = base64.b64decode(content_string)
            df = pd.DataFrame()
            try:
                if 'csv' in filename:
                    # Assume that the user uploaded a CSV file
                    df = pd.read_csv(
                        io.StringIO(decoded.decode('utf-8')))
                elif 'xls' in filename:
                    # Assume that the user uploaded an excel file
                    df = pd.read_excel(io.BytesIO(decoded))
                elif 'xlsx' in filename:
                    # Assume that the user uploaded an excel file
                    df = pd.read_excel(io.BytesIO(decoded))
                else:
                    return {'visibility': 'hidden'}, [], True, "Formato de archivo inválido", "", None
            except IOError:
                return {'visibility': 'hidden'}, [], True, "Formato de archivo inválido", "", None

            if not df.empty:
                lat_column, lon_column = check_coordinates_columns(df)
                if len(lat_column) > 0 and len(lon_column) > 0:
                    # Insert Log Event
                    if 'displayname' in session:
                        db.insert_log_event(
                            5, df.shape[0], session['displayname'])
                    else:
                        db.insert_log_event(5, df.shape[0])

                    df_filtered = df[lat_column + lon_column].copy()
                    df_filtered = df_filtered.rename(
                        columns={lat_column[0]: 'latitude', lon_column[0]: 'longitude'})

                    # Apply the function to the DataFrame
                    df_filtered[['latitude', 'longitude']] = df_filtered.apply(lambda row: check_coordinates_format(
                        row['latitude'], row['longitude']), axis=1, result_type='expand')
                    coords_dict = df_filtered.to_dict('index')

                    api_response = api_query(coords_dict, tech_list)
                    if api_response is None:
                        return {'visibility': 'hidden'}, [], True, "Error al conectarse con el servidor", "", None
                    if api_response.status_code == 200 and not api_response is None:
                        # Load JSON and extract json_data
                        api_data = json.loads(api_response.text)
                        json_data = api_data.get('json_data', [])
                        # Convert API response JSON to DataFrame
                        api_df = pd.DataFrame(json_data)


                        merged_df = pd.merge(
                            df, api_df, left_index=True, right_index=True, how='left')
                        first = ['key', 'latitude', 'longitude']
                        last = [col for col in merged_df.columns if col not in first]
                        merged_df = merged_df[first + last]

                        if 'UMTS' in tech_list:                            
                            merged_df['UMTS_site_code'] = merged_df['UMTS_site_code'] + \
                                ' - ' + merged_df['UMTS_site_name']
                            merged_df.drop(
                                columns=['UMTS_site_name'], inplace=True)
                            merged_df = merged_df.rename(
                                columns={'UMTS_coverage': 'UMTS Cobertura', 'UMTS_signal_level': 'UMTS Nivel de señal',
                                         'UMTS_site_code': 'UMTS Sitio más cercano', 'UMTS_site_distance':
                                         'UMTS Distancia (mts)'}) 
                            acbt_column = 'ACBT LTE sectores'
                            if acbt_column in merged_df.columns:
                                cols = [col for col in merged_df.columns if col != acbt_column]
                                cols.insert(10, acbt_column)
                                merged_df = merged_df[cols] 

                        if 'LTE' in tech_list:
                            merged_df['LTE_sectores_ACBT'] = merged_df['LTE_site_code'].apply(lambda cell: db.get_acbt_info_site(cell))
                            col_order = list(merged_df.columns)
                            col_order.remove('LTE_sectores_ACBT')
                            idx = col_order.index('LTE_site_distance') + 1  
                            col_order.insert(idx, 'LTE_sectores_ACBT')
                            merged_df = merged_df[col_order]
                            merged_df['LTE_site_code'] = merged_df['LTE_site_code'] + ' - ' + merged_df['LTE_site_name']
                            merged_df.drop(columns=['LTE_site_name'], inplace=True)
                            merged_df = merged_df.rename(
                                columns={
                                    'LTE_coverage': 'LTE Cobertura',
                                    'LTE_signal_level': 'LTE Nivel de señal',
                                    'LTE_site_code': 'LTE Sitio más cercano',
                                    'LTE_site_distance': 'LTE Distancia (mts)',
                                    'LTE_sectores_ACBT': 'ACBT LTE sectores'
                                }
                            )                           
                
                        if 'UNIRED' in tech_list:                            
                            fecha_hoy = obtener_fecha_formateada()
                            for index, row in merged_df.iterrows():
                                if not row['UNIRED_coverage'] == "Actualizado":
                                    if comparar_fechas(fecha_hoy, row['UNIRED_deployment_month']):
                                        merged_df.at[index, 'UNIRED_deployment_month'] = 'dic-25'
                                        
                            merged_df['UNIRED_deployment_month'] = convertir_fecha(merged_df['UNIRED_deployment_month'])                           
                            col_order = list(merged_df.columns)
                            col_order.remove('UNIRED_deployment_month')
                            idx = col_order.index('UNIRED_site_distance') + 1 
                            col_order.insert(idx, 'UNIRED_deployment_month')
                            merged_df = merged_df[col_order]
                            merged_df['UNIRED_site_code'] = merged_df['UNIRED_site_code'] + ' - ' + merged_df['UNIRED_site_name']
                            merged_df.drop(columns=['UNIRED_site_name'], inplace=True)
                            merged_df = merged_df.rename(
                                columns={
                                    'UNIRED_coverage': 'LTE Cobertura 2025',
                                    'UNIRED_signal_level': 'LTE Nivel de señal 2025',
                                    'UNIRED_site_code': 'LTE Sitio más cercano 2025',
                                    'UNIRED_site_distance': 'LTE Distancia 2025(mts)',
                                    'UNIRED_deployment_month': 'LTE fecha despliegue 2025'
                                }
                            )

                            acbt_column = 'ACBT LTE sectores'
                            if acbt_column in merged_df.columns:
                                cols = [col for col in merged_df.columns if col != acbt_column]
                                cols.insert(10, acbt_column)
                                merged_df = merged_df[cols]  
                        
                        if 'NR' in tech_list:
                            merged_df['NR_site_code'] = merged_df['NR_site_code'] + \
                                ' - ' + merged_df['NR_site_name']
                            merged_df.drop(
                                columns=['NR_site_name'], inplace=True)
                            merged_df = merged_df.rename(
                                columns={'NR_coverage': 'NR [5G] Cobertura', 'NR_signal_level': 'NR [5G] Nivel de señal',
                                         'NR_site_code': 'NR [5G] Sitio más cercano', 'NR_site_distance':
                                         'NR [5G] Distancia (mts)'})
                            acbt_column = 'ACBT LTE sectores'
                            if acbt_column in merged_df.columns:
                                cols = [col for col in merged_df.columns if col != acbt_column]
                                cols.insert(10, acbt_column)
                                merged_df = merged_df[cols]  
                        # se valida que ACBT LTE sectores sea un dataframe vacio y se le asigna un string
                        for i, row in merged_df.iterrows():
                            acbt_df = row.get('ACBT LTE sectores')

                            if isinstance(acbt_df, pd.DataFrame):
                                if acbt_df.empty:
                                    print("El DataFrame 'ACBT LTE sectores' está vacío")
                                    merged_df.at[i, 'ACBT LTE sectores'] = "No Registra"
                                else:
                                    print("ACBT LTE sectores tiene datos, convirtiendo a lista de dicts")
                                    merged_df.at[i, 'ACBT LTE sectores'] = acbt_df.to_dict('records')

                        merged_df.drop(columns=['key', 'latitude', 'longitude'], inplace=True)
                        store_df = merged_df.to_dict('records')

                        table = dbc.Table.from_dataframe(
                            merged_df.head(5), striped=True, borderless=True, hover=True, responsive=True,
                            style={'fontFamily': 'Roboto', 'fontSize': 'smaller'})
                        disclaimer = dbc.Alert(DISCLAIMER, color="info", style={
                            'margin-top': '16px'})

                        return {'visibility': 'visible'}, [table, disclaimer], False, "", store_df, None
                    return {'visibility': 'hidden'}, [], True, "Formato de coordenadas inválido", "", None
                return {'visibility': 'hidden'}, [], True, "No se encontró la columna Latitud o Longitud", "", None
            return {'visibility': 'hidden'}, [], True, "Archivo Vacio", "", None
        return {'visibility': 'hidden'}, [], True, "Archivo Vacio", "", None
    return {'visibility': 'hidden'}, [], True, "Selecciona una tecnología", "", None


@callback(
    Output("download-data", "data"),
    Input("download_btn_cov", "n_clicks"),
    State("data-store", "data"),
    State("upload-data", "filename"), prevent_initial_call=True,
)
def download_data(_, df_data, filename):
    df = pd.DataFrame.from_dict(df_data)
    return dcc.send_data_frame(df.to_excel, f"Cobertura_{filename}", sheet_name="cobertura", index=False)
