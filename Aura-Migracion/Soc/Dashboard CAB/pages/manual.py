import pandas as pd
from dash.dependencies import Input, Output, State
from dash import dcc, html, dash_table, callback, register_page, clientside_callback
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash_iconify import DashIconify
import markdownify
from flask_login import login_required
from flask import session

import coverage as cov
import soc_ws as soc  # importamos las funciones para consultar la API de SoC
# importamos las funciones para consultar los Microservicios
import microservices as ms
import maximo as mx
import database as db


# register_page(__name__)


def define_color(days):
    if days <= 7:
        color = 'green'
    elif days <= 14:
        color = 'orange'
    else:
        color = 'red'
    return color


def join_lists(list_1, list_2):
    if not list_1 and not list_2:  # Si ambas listas están vacías
        return None
    elif not list_1:  # Si solo lista_1 está vacía
        return list_2
    elif not list_2:  # Si solo lista_2 está vacía
        return list_1
    else:  # Si ninguna lista está vacía
        return list_1 + list_2


def get_soc_info(linea, comp_scene, comp_dimension):
    soc_msg = None
    cell_msg = None

    try:
        linea = int(linea)
    except (ValueError, TypeError):
        print('Numero de linea invalido, no se consulta SOC')
        err_message = "Número de línea inválido"
        soc_msg = dmc.Alert(err_message, title="SOC", color="red")
        device_info = "No es posible consultar información del dispositivo. " + err_message
        return soc_msg, cell_msg, None, None, None, err_message, device_info

    scene = 'Voz' if comp_scene == 1 else 'Datos'
    print(f'Consultando SOC {scene} para línea {linea}...')
    volte_support = 'N/D'
    cell_msg = None
    df_detail, df_srvquality, df_srvquality2, df_summary, voice_analysis = soc.get_results(
        linea, comp_scene, comp_dimension)
    if not voice_analysis:
        serving_cells_msg = "No es posible consultar SOC en este momento"
        soc_msg = dmc.Alert(serving_cells_msg, title="SOC", color="red")
        return soc_msg, None, None, None, None, serving_cells_msg, serving_cells_msg
    if voice_analysis['data']:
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
        if not df_srvquality2.empty:
            df_srvquality2.rename(
                columns={'Counter': 'Evento', 'Value': 'Cantidad'}, inplace=True)
            table_svrquality2 = html.Div(
                [
                    html.P(f"Resumen Eventos {scene}", style={
                        'font-weight': '400'}),
                    dash_table.DataTable(
                        data=df_srvquality2[['Evento', 'Cantidad']].to_dict(
                            'records'),
                        page_action='native',
                        page_current=0,
                        page_size=10,
                        style_cell={'padding': '5px',
                                    'fontSize': 'small', 'font-family': 'Roboto'},
                        style_header={'fontSize': 'small',
                                      'font-family': 'Roboto'},
                        style_table={'overflowX': 'auto',
                                     'min-width': 'auto'},
                        style_as_list_view=True)
                ]
            )
        else:
            table_svrquality2 = None
        if not df_summary.empty:
            table_summary = html.Div(
                [
                    html.P(f"Detalle de Fallas {scene}", style={
                        'font-weight': '400'}),
                    dash_table.DataTable(
                        data=df_summary.to_dict('records'),
                        page_action='native',
                        page_current=0,
                        page_size=10,
                        style_cell={'padding': '5px',
                                    'fontSize': 'small', 'font-family': 'Roboto'},
                        style_header={'fontSize': 'small',
                                      'font-family': 'Roboto'},
                        style_table={'overflowX': 'auto',
                                     'min-width': 'auto'},
                        style_as_list_view=True)
                ]
            )
        else:
            table_summary = None
        if not df_detail.empty:
            # Create dict for storage Device Info
            device_info = {"Marca Dispositivo": df_detail.iloc[0]['Devicebrand'],
                           "Modelo Dispositivo": df_detail.iloc[0]['Devicemodel'],
                           "OS Dispositivo": df_detail.iloc[0]['DeviceOS'],
                           "Modos Soportados": device_mode,
                           "Soporte VoLTE": volte_support,
                           "Roaming": roaming,
                           "CEI (Customer Experience Indicator)": cei}
            soc_msg = dmc.Card(
                [
                    dmc.Text("Dispositivo",
                             weight=500, style={'text-align': 'center'}),
                    html.Br(),
                    dmc.Text(
                        [
                            html.P(
                                [
                                    html.B(
                                        "Marca Dispositivo: "), df_detail.iloc[0]['Devicebrand'],
                                    html.Br(), html.B(
                                        "Modelo Dispositivo: "), df_detail.iloc[0]['Devicemodel'],
                                    html.Br(), html.B(
                                        "OS Dispositivo: "), df_detail.iloc[0]['DeviceOS'],
                                    html.Br(), html.B(
                                        "Modos Soportados: "), device_mode,
                                    html.Br(), html.B(
                                        "Soporte VoLTE: "), volte_support,
                                    html.Br(), html.B(
                                        "Roaming: "), roaming,
                                    html.Br(), html.B("CEI (Customer Experience Indicator): "), html.B(
                                        cei, style={'color': 'deeppink'}),
                                ],
                                style={'font-family': 'Roboto',
                                       'margin': '0px'}
                            )
                        ],
                        size="sm",
                        transform="capitalize",
                        align="left",
                    )
                ],
                withBorder=True,
                shadow="sm",
                radius="md",
            )

            table_detail = dmc.Spoiler(
                showLabel="Ver detalle completo",
                hideLabel="Ocultar detalle",
                maxHeight=0,
                children=[
                    html.P(f"Detalle Completo Eventos {scene}",
                           style={'font-weight': '400'}),
                    dash_table.DataTable(
                        data=df_detail.to_dict('records'),
                        page_action='native',
                        page_current=0,
                        page_size=10,
                        export_format='csv',
                        style_cell={'padding': '5px',
                                    'fontSize': 'small', 'font-family': 'Roboto'},
                        style_header={'fontSize': 'small',
                                      'font-family': 'Roboto'},
                        style_table={'overflowX': 'auto',
                                     'min-width': 'auto'},
                        style_as_list_view=True)
                ]
            )
        else:
            table_detail = None

        # Serving Cells Top Card
        serving_cells = voice_analysis['Srv Cell']
        total_events = serving_cells.Cantidad.sum()
        serving_msg = []
        # serving_msg.append(html.B("Accesos de voz en: "))
        # serving_msg.append(', '.join(voice_analysis['Accesstype']))
        for index, row in serving_cells.iterrows():
            serving_msg.append(html.B(f'{index+1}. '))
            if index == 0:
                serving_msg.append(html.B(
                    f"{row.Cellname} ({row.Cantidad}/{total_events})", style={'color': 'deeppink'}))
            else:
                serving_msg.append(
                    f"{row.Cellname} ({row.Cantidad}/{total_events})")
            serving_msg.append(html.Br())

        cell_msg = dmc.Card(
            [
                dmc.Text(f"Celdas Servidoras {scene}",
                         weight=500, style={'text-align': 'center'}),
                html.Br(),
                dmc.Spoiler(
                    [
                        html.Pre(
                            serving_msg,
                            style={'font-family': 'Roboto',
                                   'margin': '0px'}
                        )
                    ],
                    showLabel="Ver todo",
                    hideLabel="Ocultar",
                    maxHeight=150,
                )
            ],
            withBorder=True,
            shadow="sm",
            radius="md",
        )
        serving_cells.dropna(inplace=True)
        print(f'Consulta SOC {scene} finalizada!')
        return soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, \
            serving_cells.head(3).to_dict('records'), device_info

    serving_cells_msg = f"La línea no registra actividad de {scene}."
    soc_msg = dmc.Alert(serving_cells_msg, title="SOC", color="red")
    table_detail, table_svrquality2, table_summary, device_info = None, None, None, serving_cells_msg
    print(f'Consulta SOC {scene} finalizada!')
    return soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells_msg, device_info


@login_required
def layout():
    return dbc.Container(
        [
            html.Br(),
            dmc.Title(
                "Módulo de consulta manual",
                order=4,
                style={'font-family': 'Roboto', 'font-weight': '500'}),
            dmc.Text(
                "Se debe ingresar la línea telefónica y/o las coordenadas en formato decimal: 👇",
                size="md",
                style={'margin': '1rem 0rem'}),
            dmc.Stack(
                children=[
                    dmc.TextInput(
                        id="manual-cel-input",
                        label="Línea",
                        style={"width": 200},
                        placeholder="1234567890",
                        rightSection=DashIconify(
                            icon="emojione-v1:mobile-phone"),
                    ),
                    dmc.TextInput(
                        id="manual-latitude-input",
                        label="Latitud:",
                        placeholder="6.2476376",
                        style={"width": 200},
                        rightSection=DashIconify(
                            icon="mdi-light:map-marker", style={"color": "blue"}),
                    ),
                    dmc.TextInput(
                        id="manual-longitude-input",
                        label="Longitud",
                        placeholder="-75.5658153",
                        style={"width": 200},
                        rightSection=DashIconify(
                            icon="mdi-light:map-marker", style={"color": "blue"}),
                    ),
                ],
                style={'display': '-webkit-inline-box', 'margin': '1rem 0rem'}
            ),
            html.Br(),
            html.Br(),
            dmc.Button("Consultar Información",
                       variant="gradient", id='manual-query-button'),

            dcc.Store(id='manual-coverage-info'),
            # The dcc.Store for voice and data serving cells may contain:
            # None (invalid line), text (No data or query error) and data (serving cells)
            dcc.Store(id='manual-serving-cells-voz'),
            dcc.Store(id='manual-serving-cells-datos'),
            dcc.Store(id='manual-device-info-voz'),
            dcc.Store(id='manual-device-info-datos'),

            dcc.Store(id='manual-aprovi-info'),
            dcc.Store(id='manual-acbt-info'),
            dcc.Store(id='manual-maximo-info'),

            html.Br(),
            dmc.Tabs(
                [
                    dmc.TabsList(
                        [
                            dmc.Tab("Cobertura", value="coverage-tab"),
                            dmc.Tab("SOC Voz - Aprovisionamiento",
                                    value="socv-tab"),
                            dmc.Tab("SOC Datos", value="socd-tab"),
                            dmc.Tab("ACBT - Maximo", value="acbt-maximo-tab"),
                            dmc.Tab("Resumen", value="resumen-tab")
                        ]
                    ),
                    dmc.TabsPanel(
                        [
                            dmc.LoadingOverlay(
                                [
                                    html.Br(),
                                    dbc.Row([
                                        dbc.Col(
                                            html.Div(id='manual-coverage-msg'), width=5),
                                        dbc.Col([])
                                    ]),
                                    html.P(id='manual-lte-map-title',
                                           style={'font-weight': '400'}),
                                    html.Iframe(id='manual-lte-map', width='100%', height='600',
                                                style={'display': 'None'}),
                                    html.P(id='manual-umts-map-title',
                                           style={'font-weight': '400'}),
                                    html.Iframe(id='manual-umts-map', width='100%', height='600',
                                                style={'display': 'None'}),
                                ]
                            )
                        ],
                        value="coverage-tab"
                    ),
                    dmc.TabsPanel(
                        [
                            dmc.LoadingOverlay(
                                [
                                    html.Br(),
                                    dbc.Row([
                                        dbc.Col(
                                            html.Div(id='manual-soc-text-voz'), width=4),
                                        dbc.Col(
                                            html.Div(id='manual-servingcell-info'), width=5),
                                        dbc.Col(
                                            html.Div(id='manual-provisioning-info'), width=3),
                                    ]),
                                    dbc.Row([
                                        dbc.Col(
                                            html.Div(id='manual-datatable-srvquality2', style={'margin': '1rem 0rem'}), width=5),
                                    ]),
                                    dbc.Row([
                                        dbc.Col(html.Div(id='manual-datatable-summary',
                                                style={'margin': '1rem 0rem'}), width=12)
                                    ]),
                                    dbc.Row([
                                        dbc.Col(html.Div(id='manual-datatable-detail',
                                                style={'margin': '1rem 0rem'}), width=12)
                                    ])
                                ]
                            )
                        ],
                        value="socv-tab"
                    ),
                    dmc.TabsPanel(
                        [
                            dmc.LoadingOverlay(
                                [
                                    html.Br(),
                                    dbc.Row([
                                        dbc.Col(
                                            html.Div(id='manual-soc-text-datos'), width=4),
                                        dbc.Col(
                                            html.Div(id='manual-servingcell-info-datos'), width=5),
                                    ]),
                                    dbc.Row([
                                        dbc.Col(
                                            html.Div(id='manual-datatable-srvquality2-datos', style={'margin': '1rem 0rem'}), width=5),
                                    ]),
                                    dbc.Row([
                                        dbc.Col(
                                            html.Div(id='manual-datatable-summary-datos',
                                                        style={'margin': '1rem 0rem'}), width=12)
                                    ]),
                                    dbc.Row([
                                        dbc.Col(
                                            html.Div(id='manual-datatable-detail-datos',
                                                     style={'margin': '1rem 0rem'}), width=12)
                                    ])
                                ]
                            )
                        ],
                        value="socd-tab"
                    ),
                    dmc.TabsPanel(
                        [
                            dmc.LoadingOverlay([
                                html.Br(),
                                html.Div(id='manual-datatable-acbt',
                                            style={'margin': '1rem 0rem'}),
                                html.Div(id='manual-datatable-maximo',
                                            style={'margin': '1rem 0rem'})
                            ])
                        ],
                        value="acbt-maximo-tab"
                    ),
                    dmc.TabsPanel(
                        [
                            html.Br(),
                            dbc.Row([
                                dbc.Col(html.Div(id='manual-resumen'), width=5),
                            ])
                        ],
                        value="resumen-tab"
                    ),
                ],
                id="manual-tabs",
                value="coverage-tab",
                orientation="horizontal",
                style={'margin-top': '1.5rem'}
            ),
        ],
        style={'padding': '0.5rem 2rem', 'min-height': 'calc(-60px + 100vh)'}
    )


clientside_callback(
    """
    function updateLoadingState(n_clicks) {
        return true
    }
    """,
    Output("manual-query-button", "loading", allow_duplicate=True),
    Input("manual-query-button", "n_clicks"),
    prevent_initial_call=True,
)


@ callback(Output('manual-coverage-msg', 'children'),
           Output('manual-coverage-info', 'data'),
           Output('manual-lte-map-title', 'children'),
           Output('manual-lte-map', 'srcDoc'),
           Output('manual-lte-map', 'style'),
           Output('manual-umts-map-title', 'children'),
           Output('manual-umts-map', 'srcDoc'),
           Output('manual-umts-map', 'style'),
           Input('manual-query-button', 'n_clicks'),
           State('manual-latitude-input', 'value'),
           State('manual-longitude-input', 'value'),
           prevent_initial_call=True)
def get_coverage_map(_, lat_input, lon_input):
    # Insert Log Event
    # if 'displayname' in session:
    #     db.insert_log_event(4, 1, session['displayname'])
    # else:
    #     db.insert_log_event(4, 1)

    try:
        lat = float(lat_input)
        lon = float(lon_input)
    except (ValueError, TypeError):
        cov_msg = "Coordenadas no válidas"
        print('Numero de linea invalido, no se consulta SOC')
        return dmc.Alert(cov_msg, title="Cobertura", color="red"), cov_msg, None, None, None, None, None, None

    # Consulta cobertura
    print(f'Consultando cobertura para latitud {lat} y longitud {lon}...')
    lte_map_title, umts_map_title = None, None
    lte_src_doc, umts_src_doc = None, None
    lte_msg, umts_msg = None, None
    cov_msg = None
    lte_display_map, umts_display_map = {
        'display': 'None'}, {'display': 'None'}
    if lat and lon:
        path_lte, lte_msg = cov.generar_mapa(lat, lon, 'LTE')
        path_umts, umts_msg = cov.generar_mapa(lat, lon, 'UMTS')
        if path_lte:
            with open(path_lte, 'r', encoding='utf-8') as f:
                lte_src_doc = f.read()
            lte_map_title = 'Mapa Cobertura LTE'
            lte_display_map = {'display': 'inherit', 'margin-bottom': '1.5rem'}
        if path_umts:
            with open(path_umts, 'r', encoding='utf-8') as f:
                umts_src_doc = f.read()
            umts_map_title = 'Mapa Cobertura UMTS'
            umts_display_map = {'display': 'inherit'}

        cov_msg = dmc.Card(
            [
                dmc.Text("Información de Cobertura", weight=500),
                html.Br(),
                dmc.Text(
                    [
                        html.P(
                            [
                                html.B(
                                    "Cobertura LTE: "), html.B(lte_msg, style={'color': 'deeppink'}),
                                html.Br(), html.B(
                                    "Cobertura UMTS: "), html.B(umts_msg, style={'color': 'deeppink'})
                            ],
                            style={'font-family': 'Roboto',
                                   'margin': '0px'}
                        )
                    ],
                    size="sm",
                    align="left",
                )
            ],
            withBorder=True,
            shadow="sm",
            radius="md",
            style={'margin-bottom': '1.5rem'}
        )
    else:
        cov_msg = dmc.Alert("Coordenadas no válidas",
                            title="Cobertura", color="red")
    print('Consulta de cobertura finalizada!')
    if lte_msg and umts_msg:
        cov_info = lte_msg + "," + umts_msg
    else:
        cov_info = None
    return cov_msg, cov_info, lte_map_title, lte_src_doc, lte_display_map, \
        umts_map_title, umts_src_doc, umts_display_map


@ callback(Output('manual-soc-text-voz', 'children'),
           Output('manual-servingcell-info', 'children'),
           Output('manual-datatable-srvquality2', 'children'),
           Output('manual-datatable-summary', 'children'),
           Output('manual-datatable-detail', 'children'),
           Output('manual-serving-cells-voz', 'data'),
           Output('manual-device-info-voz', 'data'),
           Input('manual-query-button', 'n_clicks'),
           State('manual-cel-input', 'value'),
           prevent_initial_call=True)
def get_soc_voz_info(_, linea):
    complaint_scene = 1     # Complaint Scene 'Voice'
    complaint_dimension = 0  # Complaint Dimension 'Failure Analysis'
    soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells, dev_info = get_soc_info(
        linea, complaint_scene, complaint_dimension)
    return soc_msg, cell_msg, table_svrquality2, table_summary, table_detail, serving_cells, dev_info


@ callback(Output('manual-soc-text-datos', 'children'),
           Output('manual-servingcell-info-datos', 'children'),
           Output('manual-datatable-detail-datos', 'children'),
           Output('manual-datatable-srvquality2-datos', 'children'),
           Output('manual-datatable-summary-datos', 'children'),
           Output('manual-serving-cells-datos', 'data'),
           Output('manual-device-info-datos', 'data'),
           Input('manual-serving-cells-voz', 'data'),
           State('manual-cel-input', 'value'),
           prevent_initial_call=True)
def get_soc_datos_info(_, linea):
    complaint_scene = 4     # Complaint Scene 'Data'
    complaint_dimension = 0  # Complaint Dimension 'Failure Analysis'
    soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells, dev_info = get_soc_info(
        linea, complaint_scene, complaint_dimension)
    return soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells, dev_info


@ callback(Output('manual-provisioning-info', 'children'),
           Output('manual-aprovi-info', 'data'),
           Input('manual-query-button', 'n_clicks'),
           State('manual-cel-input', 'value'),
           prevent_initial_call=True)
def get_provisioning_info(_, cel_input):
    try:
        linea = int(cel_input)
    except (ValueError, TypeError):
        volte_msg = "Número de línea inválido"
        return dmc.Alert(volte_msg, title="Aprovisionamiento", color="red"), volte_msg

    # Consulta Aprovisionamiento
    volte_info = ms.get_volte_data(str(linea))
    if volte_info['timeout']:
        volte_msg = 'No fue posible consultar la línea en este momento'
        return dmc.Alert(volte_msg, title="Aprovisionamiento", color="red"), volte_msg
    if not volte_info['valid_user']:
        volte_msg = 'Número no pertenece a Movistar'
        return dmc.Alert(volte_msg, title="Aprovisionamiento", color="red"), volte_msg

    volte_card = dmc.Card(
        [
            dmc.Text("Aprovisionamiento",
                     weight=500, style={'text-align': 'center'}),
            html.Br(),
            dmc.Text(
                [
                    html.P(
                        [
                            html.B(
                                "IMSI: "), volte_info['imsi'],
                            html.Br(), html.B(
                                "Tipo SIM: "), volte_info['cardtype'],
                            html.Br(), html.B("VoLTE Tag: "), html.B(
                                volte_info['voltetag'], style={'color': 'deeppink'}),
                            html.Br(), html.B(
                                "Registrado en IMS: "), volte_info['UE-Register-AtIMS'],
                        ],
                        style={'font-family': 'Roboto',
                               'margin': '0px'}
                    )
                ],
                size="sm",
                align="left",
            )
        ],
        withBorder=True,
        shadow="sm",
        radius="md",
    )
    return volte_card, volte_info


@ callback(Output('manual-datatable-acbt', 'children'),
           Output('manual-acbt-info', 'data'),
           Input('manual-serving-cells-datos', 'data'),
           State('manual-serving-cells-voz', 'data'),
           prevent_initial_call=True)
def get_acbt_info(serv_data_cells, serv_voice_cells):
    if not isinstance(serv_voice_cells, str):
        serv_voice_cells = pd.DataFrame(serv_voice_cells)
    if not isinstance(serv_data_cells, str):
        serv_data_cells = pd.DataFrame(serv_data_cells)

    if not isinstance(serv_voice_cells, pd.DataFrame) and not isinstance(serv_data_cells, pd.DataFrame):
        acbt_msg = 'No hay celdas servidoras para consultar'
        print(acbt_msg)
        table_acbt = dbc.Row(
            dbc.Col(dmc.Alert(acbt_msg, title="Reporte ACBT", color="red"), width=4))
        return table_acbt, acbt_msg
    if not isinstance(serv_voice_cells, pd.DataFrame):
        data_cells = serv_data_cells.CINUM.to_list()
        cells = data_cells
    elif not isinstance(serv_data_cells, pd.DataFrame):
        voice_cells = serv_voice_cells.CINUM.to_list()
        cells = voice_cells
    else:
        voice_cells = serv_voice_cells.CINUM.to_list()
        data_cells = serv_data_cells.CINUM.to_list()
        cells = voice_cells + data_cells

    # Consulta ACBT Voz y Datos
    print('Consultando Incidentes en ACBT...')

    # acbt_df = db.get_acbt_info(cells)
    acbt_df = db.get_acbt_info_sqlite(cells)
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
            acbt_df = acbt_df.round(
                {"Users RRC Conn (Avg)": 1, "Tph Cell DL (Mbps)": 2, "PRB DL Used": 1, "CQI": 2})
            acbt_df['AC-BT'] = acbt_df['AC-BT'].apply(
                lambda x: '🔴' if x == 1 else '')
            acbt_df['BC-BT'] = acbt_df['BC-BT'].apply(
                lambda x: '🔴' if x == 1 else '')

            table_acbt = html.Div(
                [
                    html.P("Reporte ACBT - BCBT (Para top 3 celdas servidoras voz y datos)", style={
                        'font-weight': '400', 'font-size': '15px'}),
                    dash_table.DataTable(
                        data=acbt_df.to_dict('records'),
                        page_action='native',
                        page_current=0,
                        page_size=10,
                        style_cell={'padding': '5px',
                                    'fontSize': 'small', 'font-family': 'Roboto'},
                        style_header={'fontSize': 'small',
                                      'font-family': 'Roboto'},
                        style_table={'overflowX': 'auto',
                                     'min-width': 'auto'},
                        style_as_list_view=True)
                ]
            )
            print('Consulta ACBT finalizada!')
            return table_acbt, acbt_df[['Celda', 'Servidora', 'AC-BT', 'BC-BT']].to_dict('records')

    acbt_msg = 'No se encontraron registros de ACBT en celdas servidoras'
    print(acbt_msg)
    table_acbt = dmc.Alert(acbt_msg, title="Incidentes", color="blue")
    print('Consulta ACBT finalizada!')
    return table_acbt, acbt_msg


@ callback(Output('manual-datatable-maximo', 'children'),
           Output('manual-maximo-info', 'data'),
           Output('manual-query-button', 'loading'),
           Input('manual-serving-cells-datos', 'data'),
           State('manual-serving-cells-voz', 'data'),
           prevent_initial_call=True)
def get_maximo_info(_, serv_voice_cells):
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
            table_maximo = html.Div(
                [
                    html.P("Incidentes Abiertos", style={
                        'font-weight': '400'}),
                    dash_table.DataTable(
                        data=maximo_df.to_dict('records'),
                        page_action='native',
                        page_current=0,
                        page_size=10,
                        style_cell={'padding': '5px',
                                    'fontSize': 'small', 'font-family': 'Roboto'},
                        style_header={'fontSize': 'small',
                                      'font-family': 'Roboto'},
                        style_table={'overflowX': 'auto',
                                     'min-width': 'auto'},
                        style_as_list_view=True)
                ]
            )
            maximo_msg = maximo_df[['Articulo', 'Ticket',
                                    'Fecha Inicio']].to_dict('records')
        else:
            maximo_msg = 'No se encontraron incidentes en celdas servidoras'
            table_maximo = dmc.Alert(
                maximo_msg, title="Fallas Performance", color="blue")
    else:
        maximo_msg = 'No hay celdas servidoras para consultar'
        table_maximo = dbc.Row(
            dbc.Col(dmc.Alert(maximo_msg, title="Incidentes", color="red"), width=4))
        print(maximo_msg)
    print('Consulta Maximo finalizada!')
    return table_maximo, maximo_msg, False


@ callback(Output('manual-resumen', 'children'),
           State('manual-coverage-info', 'data'),
           State('manual-device-info-voz', 'data'),
           State('manual-device-info-datos', 'data'),
           State('manual-serving-cells-voz', 'data'),
           State('manual-serving-cells-datos', 'data'),
           State('manual-aprovi-info', 'data'),
           State('manual-acbt-info', 'data'),
           Input('manual-maximo-info', 'data'),
           Input('manual-coverage-info', 'data'),
           prevent_initial_call=True)
def summary(cov_info, dev_info_voz, dev_info_datos, serv_voice_cells, serv_data_cells, aprovi_info, acbt_info,
            maximo_info, _):
    print('Generando resumen...')
    if not isinstance(serv_voice_cells, str):
        serv_voice_cells = pd.DataFrame(serv_voice_cells)
    if not isinstance(serv_data_cells, str):
        serv_data_cells = pd.DataFrame(serv_data_cells)
    if not isinstance(acbt_info, str):
        acbt_info = pd.DataFrame(acbt_info)
    if not isinstance(maximo_info, str):
        maximo_info = pd.DataFrame(maximo_info)

    # Device info
    dev_text = '<h6>Información de Dispositivo 📱</h6><br>'
    if isinstance(dev_info_voz, dict):
        for key in dev_info_voz:
            dev_text += f'<b>{key}:</b> {dev_info_voz[key]}<br>'
    elif isinstance(dev_info_datos, dict):
        for key in dev_info_datos:
            dev_text += f'<b>{key}:</b> {dev_info_datos[key]}<br>'
    else:
        dev_text += "No es posible obtener la informacón del dispositivo<br>" + dev_info_voz
    dev_text += '<hr>'

    # Provisioning info
    volte_text = '<h6>Información de Aprovisionamiento 🔧</h6><br>'
    if not aprovi_info is None:
        if not isinstance(aprovi_info, str):
            volte_text += f"<b>IMSI:</b> {aprovi_info['imsi']}<br>"
            volte_text += f"<b>Tipo SIM:</b> {aprovi_info['cardtype']}<br>"
            volte_text += f"<b>VoLTE Tag:</b> {aprovi_info['voltetag']}<br>"
            volte_text += f"<b>Registrado en IMS:</b> {aprovi_info['UE-Register-AtIMS']}<br>"
        else:
            volte_text += aprovi_info
    else:
        volte_text += 'No fue posible consultar la línea en este momento'
    volte_text += '<hr>'

    # Coverge info
    cov_text = '<h6>Información de Cobertura 📶</h6><br>'
    if not cov_info is None:
        cov_text += f"<b>Cobertura LTE:</b> {cov_info.split(',')[0]}<br>"
        try:
            cov_text += f"<b>Cobertura UMTS:</b> {cov_info.split(',')[1]}<br>"
        except IndexError:
            cov_text += f"<b>Cobertura UMTS:</b> {cov_info}<br>"
    cov_text += '<hr>'

    # Voice serving cells info
    scells_voz_text = '<h6>Celdas Servidoras Voz 📞*</h6><br>'
    if isinstance(serv_voice_cells, pd.DataFrame):
        df_serv_voice_cells = pd.DataFrame(serv_voice_cells)
        total_voice_events = df_serv_voice_cells['Cantidad'].sum()
        for index, row in df_serv_voice_cells.iterrows():
            scells_voz_text += f'{index+1}. '
            scells_voz_text += f'{row.Cellname} ({row.Cantidad}/{total_voice_events})<br>'
    else:
        scells_voz_text += serv_voice_cells
    scells_voz_text += '<hr>'

    # Data serving cells info
    scells_datos_text = '<h6>Celdas Servidoras Datos 📄*</h6><br>'
    if isinstance(serv_data_cells, pd.DataFrame):
        df_serv_data_cells = pd.DataFrame(serv_data_cells)
        total_data_events = df_serv_data_cells['Cantidad'].sum()
        for index, row in df_serv_data_cells.iterrows():
            scells_datos_text += f'{index+1}. '
            scells_datos_text += f'{row.Cellname} ({row.Cantidad}/{total_data_events})<br>'
    else:
        scells_datos_text += serv_data_cells
    scells_datos_text += '<hr>'

    # ACBT info
    acbt_text = '<h6>Información Alta Carga Bajo Thp (ACBT) 🚦</h6><br>'
    if isinstance(acbt_info, pd.DataFrame):
        for index, row in acbt_info.iterrows():
            if row['AC-BT'] and row['BC-BT']:
                acbt_aux = "<b>ACBT:</b> Si - <b>BCBT:</b> Si"
            elif row['AC-BT']:
                acbt_aux = "<b>ACBT:</b> Si"
            elif row['BC-BT']:
                acbt_aux = "<b>BCBT:</b> Si"
            acbt_text += f'{index+1}. {row.Celda} ({row.Servidora}): {acbt_aux}<br>'
    else:
        acbt_text += acbt_info
    acbt_text += '<hr>'

    # Maximo info
    maximo_text = '<h6>Incidentes de Performance 📉</h6><br>'
    if isinstance(maximo_info, pd.DataFrame):
        for index, row in maximo_info.iterrows():
            maximo_text += f"{index+1}. <b>Articulo:</b> {row.Articulo} - <b>Ticket:</b> {row.Ticket} - \
                <b>Fecha Inicio:</b> {row['Fecha Inicio']}<br>"
    else:
        maximo_text += maximo_info
    maximo_text += '<hr>'

    notas = '* Celdas servidoras (Voz y Datos) se calculan por eventos en SOC (num eventos / num total de eventos).'
    disclaimer = 'Nota: Información generada automáticamente por la herramienta AURA.'

    # Use markdownify() function to convert HTML to Markdown
    markdown_text = markdownify.markdownify(dev_text + volte_text + cov_text + scells_voz_text + scells_datos_text +
                                            acbt_text + maximo_text)
    resumen_text = [
        html.P('Resumen Consulta Plataformas', style={'font-weight': '400'}),
        dmc.Card(
            [
                dcc.Markdown(markdown_text,
                             style={'font-family': 'Roboto', 'font-size': '14px'}),
                dmc.Text(notas, style={'font-size': 'smaller'}),
                html.Br(),
                dmc.Text(disclaimer, style={
                         'color': 'orangered', 'font-size': 'smaller'}),
                html.Div([
                    dcc.Clipboard(id="manual-clipb-resumen",
                                  target_id="manual-card-resumen",
                                  style={"position": "absolute",
                                         "top": 10,
                                         "right": 20,
                                         "fontSize": 18,
                                         "padding-top": "5px"
                                         }),
                    dbc.Tooltip(
                        "Copiar al portapapeles",
                        target="manual-clipb-resumen",
                        placement='top',
                        style={'font-size': '12px'}
                    )
                ])
            ],
            id="manual-card-resumen",
            withBorder=True,
            shadow="sm",
            radius="md",
            style={'padding': '1rem'}
        )
    ]

    print('Resumen finalizado!')
    return resumen_text
