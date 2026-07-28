from datetime import datetime, timedelta
import re
import pandas as pd
import numpy as np
from dash.dependencies import Input, Output, State
from dash import dcc, html, dash_table, callback, register_page, clientside_callback, no_update, ctx
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash_iconify import DashIconify
import markdownify
from tabulate import tabulate
from flask import session
from flask_login import login_required

import coverage as cov
import soc_ws as soc  # importamos las funciones para consultar la API de SoC
# importamos las funciones para consultar los Microservicios
import microservices as ms
import maximo as mx
import database as db
import diagnosis as dx
import remedy as rmdy


register_page(__name__)

fail_list = list(dx.diagnostico.keys())
solution_dict = {'Microcelda': 'Lamp Site - Urbano Fibra',
                 'Sector Remoto': 'Sector Remoto - Urbano Fibra',
                 'Sector Adicional': 'Sector Adicional',
                 'Sitio Nuevo': 'Sitio Nuevo - Urbano Fibra',
                 'Expansión Portadora': 'Expansión Portadora',
                 'Overlay': 'Overlay'}
regionales = ['INGENIERIA RF SURORIENTE',
              'INGENIERIA RF BUCARAMANGA',
              'INGENIERIA RF BOGOTA',
              'INGENIERIA RF MEDELLIN',
              'INGENIERIA RF COSTA',
              'INGENIERIA RF SUROCCIDENTE',
              'INGENIERIA RF PEREIRA']

costeos_df = pd.read_excel('./datasets/costeos.xlsx')
solution_list_upper = [x.upper()
                       for x in list(solution_dict.values())]
# Convert the columns to float type while preserving the NaNs
costeos_df[solution_list_upper] = costeos_df[solution_list_upper].apply(
    pd.to_numeric, errors='coerce')
costeos_df = costeos_df.set_index('Tipo de Solución', drop=True)


def define_color(days):
    if days <= 7:
        return 'green'
    if days <= 14:
        return 'orange'
    return 'red'


def get_soc_info(linea, comp_scene, comp_dimension):
    soc_msg = None
    cell_msg = None
    query_dates = None

    try:
        linea = int(linea)
    except (ValueError, TypeError):
        print('Numero de linea invalido, no se consulta SOC')
        err_message = "Número de línea inválido"
        soc_msg = dmc.Alert(err_message, title="SOC", color="red")
        device_info = "No es posible consultar información del dispositivo. " + err_message
        return soc_msg, cell_msg, None, None, None, err_message, device_info, query_dates

    scene = 'Voz' if comp_scene == 1 else 'Datos'
    print(f'Consultando SOC {scene} para línea {linea}...')
    volte_support = 'N/D'
    cell_msg = None
    df_detail, df_srvquality, df_srvquality2, df_summary, voice_analysis = soc.get_results(
        linea, comp_scene, comp_dimension)
    if not voice_analysis:
        serving_cells_msg = "No es posible consultar SOC en este momento"
        soc_msg = dmc.Alert(serving_cells_msg, title="SOC", color="red")
        return soc_msg, None, None, None, None, serving_cells_msg, serving_cells_msg, query_dates
    query_dates = [voice_analysis['init_date'], voice_analysis['end_date']]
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
            serving_cells.head(3).to_dict('records'), device_info, query_dates
    else:
        serving_cells_msg = f"La línea no registra actividad de {scene}."
        soc_msg = dmc.Alert(serving_cells_msg, title="SOC", color="red")
        table_detail, table_svrquality2, table_summary, device_info = None, None, None, serving_cells_msg
        print(f'Consulta SOC {scene} finalizada!')
        return soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells_msg, device_info, \
            query_dates


tabs_layout = [
    dmc.TabsList(
        [
            dmc.Tab("Cobertura", value="coverage-tab"),
            dmc.Tab("SOC Voz - Aprovisionamiento",
                    value="socv-tab"),
            dmc.Tab("SOC Datos", value="socd-tab"),
            dmc.Tab("ACBT - Maximo", value="acbt-maximo-tab"),
            dmc.Tab("Resumen", value="summary-tab")
        ]
    ),
    dmc.TabsPanel(
        [
            dmc.LoadingOverlay(
                [
                    html.Br(),
                    dbc.Row([
                        dbc.Col(
                            html.Div(id='coverage-msg'), width=5),
                        dbc.Col([])
                    ]),
                    html.P(id='lte-map-title',
                           style={'font-weight': '400'}),
                    html.Iframe(id='lte-map', width='100%', height='600',
                                style={'display': 'none'}),
                    html.P(id='umts-map-title',
                           style={'font-weight': '400'}),
                    html.Iframe(id='umts-map', width='100%', height='600',
                                style={'display': 'none'}),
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
                        dbc.Col(html.Div(id='soc-text-voz'), width=4),
                        dbc.Col(
                            html.Div(id='servingcell-info'), width=5),
                        dbc.Col(
                            html.Div(id='provisioning-info'), width=3),
                    ]),
                    dbc.Row([
                        dbc.Col(
                            html.Div(id='datatable-srvquality2', style={'margin': '1rem 0rem'}), width=5),
                    ]),
                    dbc.Row([
                        dbc.Col(html.Div(id='datatable-summary',
                                style={'margin': '1rem 0rem'}), width=12)
                    ]),
                    dbc.Row([
                        dbc.Col(html.Div(id='datatable-detail',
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
                        dbc.Col(html.Div(id='soc-text-datos'), width=4),
                        dbc.Col(
                            html.Div(id='servingcell-info-datos'), width=5),
                    ]),
                    dbc.Row([
                        dbc.Col(
                            html.Div(id='datatable-srvquality2-datos', style={'margin': '1rem 0rem'}), width=5),
                    ]),
                    dbc.Row([
                        dbc.Col(
                            html.Div(id='datatable-summary-datos',
                                        style={'margin': '1rem 0rem'}), width=12)
                    ]),
                    dbc.Row([
                        dbc.Col(
                            html.Div(id='datatable-detail-datos',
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
                html.Div(id='datatable-acbt',
                            style={'margin': '1rem 0rem'}),
                html.Div(id='datatable-maximo',
                            style={'margin': '1rem 0rem'})
            ])
        ],
        value="acbt-maximo-tab"
    ),
    dmc.TabsPanel(
        [
            html.Br(),
            dbc.Row([
                dbc.Col(html.Div(id='summary'), width=5),
                dbc.Col(
                    [
                        dbc.Row([
                            dmc.Text('Seleccione una Tipificación, de acuerdo a las validaciones efectuadas y \
                                             los criterios de solución:',
                                     style={'font-weight': '400', 'margin-bottom': '1rem', 'font-size': '14px'}),

                            dbc.Col(
                                [
                                    dmc.Select(
                                        label="Tipificación",
                                        data=fail_list,
                                        # value=fail_list[0],
                                        placeholder="Seleccione una Tipificación",
                                        id="falla-select",
                                        searchable=True,
                                        w=300,
                                        icon=DashIconify(
                                            icon="radix-icons:magnifying-glass"),
                                        nothingFound="Opción no encontrada"
                                    ),
                                ]
                            ),
                            dbc.Col(
                                [
                                    dmc.RadioGroup(
                                        children=dmc.Group(
                                            [dmc.Radio(i, value=i) for i in ['Aprobada', 'No Aprobada']], my=10
                                        ),
                                        id="radiogroup-solution",
                                        value="No Aprobada",
                                        label="Solución",
                                        size="sm",
                                        mb=10,
                                        style={'display': 'none'},
                                    ),
                                ]
                            )
                        ], style={'margin-bottom': '1rem'}),
                        dbc.Row([
                            dmc.Card(
                                [
                                    html.Div([
                                        dmc.Alert(id="diagnostico",
                                                  title="DIAGNÓSTICO"),
                                        dmc.Alert(id="solucion",
                                                  title="SOLUCIÓN"),
                                        html.Div([
                                            dmc.Accordion(
                                                [
                                                    dmc.AccordionItem(
                                                        [
                                                            dmc.AccordionControl(
                                                                "Tipo de Solución: " + \
                                                                list(solution_dict.keys())[
                                                                    0],
                                                                id="control-soluciones"),
                                                            dmc.AccordionPanel(
                                                                dmc.ChipGroup(
                                                                    [dmc.Chip(x, value=x)
                                                                     for x in solution_dict],
                                                                    id="chips-soluciones",
                                                                    value=list(
                                                                        solution_dict.keys())[0],
                                                                )
                                                            ),
                                                        ],
                                                        value="solution",
                                                    ),
                                                    dmc.AccordionItem(
                                                        [
                                                            dmc.AccordionControl(
                                                                "Coordenadas: ", id="control-coordenadas"),
                                                            dmc.AccordionPanel(
                                                                dmc.TextInput(id="input-coordenadas",
                                                                              placeholder="Ingresar coordenadas",
                                                                              style={"width": 200}),
                                                            ),
                                                        ],
                                                        value="coordinates",
                                                    ),
                                                    dmc.AccordionItem(
                                                        [
                                                            dmc.AccordionControl(
                                                                "Tecnología: 4G", id="control-tecnologia"),
                                                            dmc.AccordionPanel(
                                                                dmc.ChipGroup(
                                                                    [dmc.Chip(x, value=x)
                                                                     for x in ["3G", "4G", "5G"]],
                                                                    value="4G",
                                                                    id="chips-tecnologia",
                                                                )
                                                            ),
                                                        ],
                                                        value="tecnology",
                                                    ),
                                                    dmc.AccordionItem(
                                                        [
                                                            dmc.AccordionControl(
                                                                "Nota o celda a expandir: xxxx", id="control-nota"),
                                                            dmc.AccordionPanel(
                                                                dmc.Textarea(
                                                                    id="input-nota",
                                                                    placeholder="Agregar nota o celda a expandir",
                                                                    value="",
                                                                    style={
                                                                        "width": 500},
                                                                    autosize=True,
                                                                    minRows=2,
                                                                ),
                                                            ),
                                                        ],
                                                        value="note",
                                                    ),
                                                ],
                                                variant="filled",
                                                chevronPosition="left",
                                                style={'font-size': '14px'},
                                            ),
                                            dmc.Alert(
                                                id="tabla-costeo-opex", title="Costeo del proyecto OPEX", style={'width': '550px'}),
                                            dmc.Alert(
                                                id="tabla-costeo-capex", title="Costeo del proyecto CAPEX", style={'width': '550px'}),
                                            dmc.Alert(
                                                'Nota: Costeo de escritorio, sus valores pueden cambiar respecto a un costeo definitivo.'),
                                        ], id="select-solution"),
                                        html.Div([
                                            dmc.Textarea(
                                                label="Nota o informacion adicional: ",
                                                placeholder="Agregar nota",
                                                style={'padding': '12px 16px'},
                                                autosize=True,
                                                minRows=2,
                                                maxRows=10,
                                                id="input-nota-2",
                                                value="",
                                            ),
                                        ], id="item-note-2"),
                                        html.Div(
                                            dmc.Button(
                                                "Resolver Incidente en Remedy",
                                                id="btn-resolve",
                                                variant="filled",
                                                fullWidth=True,
                                                color="green",
                                                leftIcon=DashIconify(
                                                    icon="material-symbols-light:check-circle-outline", width=24, height=24),
                                            ),
                                            style={
                                                "margin": "0 1rem 1rem 1rem"}
                                        ),
                                        dmc.Modal(
                                            title="Resolver Incidente en Remedy",
                                            id="modal-resolve",
                                            zIndex=10000,
                                            centered=True,
                                        ),
                                    ], id="alerts", style={'display': 'none'}),
                                    dcc.Clipboard(id="clipb-diag",
                                                  target_id="diag-sol-card",
                                                  style={"position": "absolute",
                                                         "padding-top": "5px",
                                                         "top": 10,
                                                         "right": 20,
                                                         "fontSize": 18,
                                                         }),
                                    dbc.Tooltip(
                                        "Copiar al portapapeles",
                                        target="clipb-diag",
                                        placement='top',
                                        style={'font-size': '12px'}
                                    )
                                ],
                                id="diag-sol-card",
                                style={'padding': 0,
                                       'backgroundColor': 'rgb(231, 245, 255)'}
                            ),
                        ]),
                    ],
                    id='falla-info',
                    width=7,
                    style={'padding-left': '2rem', 'display': 'none'}
                )
            ]),
        ],
        value="summary-tab"
    ),
]


@login_required
def layout():
    return dbc.Container(
        [
            dmc.Grid(
                [
                    dmc.Col([
                        dmc.Select(
                            label="Seleccione Regional RF",
                            id="regional",
                            data=[reg.replace('INGENIERIA RF ', '')
                                  for reg in regionales],
                            # value="COSTA",
                            placeholder="Seleccione Regional",
                            clearable=True,
                            searchable=True,
                            nothingFound="Opción no encontrada",
                            style={'margin': '1rem 0rem',
                                   'font-family': 'Roboto'},
                        ),
                    ], span=2),
                    dmc.Col([
                        dmc.Select(
                            label="Seleccione Incidente",
                            id="incident-select",
                            searchable=True,
                            placeholder="Seleccione Incidente",
                            nothingFound="Opción no encontrada",
                            style={'margin': '1rem 0rem', 'font-family': 'Roboto'})
                    ], span=5),
                    dmc.Col([
                        dmc.TextInput(
                            id="incident-input",
                            label=["Buscar Incidente"],
                            placeholder="INC00000XXXXXXX",
                            style={'margin': '1rem 0rem',
                                   'font-family': 'Roboto'}
                        ),
                        dmc.ActionIcon(
                            DashIconify(icon="flat-color-icons:search"), color="blue", variant="default", size="lg",
                            style={'margin': '25px 0 0 5px'},
                            id="search-icon")
                    ], span=3, offset=2, style={'display': 'flex', 'align-items': 'center', 'justify-content': 'end'}),
                    dmc.Modal(
                        title="Información Incidente",
                        id="modal-incident",
                        zIndex=10000,
                        centered=True,
                    ),
                ]
            ),
            dbc.Row([
                dbc.Col(
                    [
                        dmc.Card(
                            [
                                dmc.Text("Información Incidente",
                                         weight=500, style={'text-align': 'center', 'margin-bottom': '10px',
                                                            'font-size': '14px'}),
                                dmc.Text(
                                    id='incident-info',
                                    size="md",
                                    transform="capitalize",
                                    align="left",
                                )
                            ],
                            withBorder=True,
                            shadow="sm",
                            radius="md",
                        ),
                        dmc.Switch(
                            id="type-query",
                            size="md",
                            radius="xl",
                            label="Editar datos de consulta",
                            offLabel="OFF",
                            checked=False,
                            style={'margin-top': '1.5rem'}
                        ),
                        dmc.Stack(
                            children=[
                                dmc.TextInput(
                                    id="cel-input",
                                    label="Línea",
                                    style={"width": 200},
                                    placeholder="1234567890",
                                    rightSection=DashIconify(
                                        icon="emojione-v1:mobile-phone"),
                                ),
                                dmc.TextInput(
                                    id="latitude-input",
                                    label="Latitud:",
                                    style={"width": 200},
                                    rightSection=DashIconify(
                                        icon="mdi-light:map-marker", style={"color": "blue"}),
                                ),
                                dmc.TextInput(
                                    id="longitude-input",
                                    label="Longitud",
                                    style={"width": 200},
                                    rightSection=DashIconify(
                                        icon="mdi-light:map-marker", style={"color": "blue"}),
                                ),
                            ],
                            id='query-manual',
                            style={'display': 'none',
                                   'margin': '1rem 0rem'}
                        )
                    ],
                    width=4,
                ),
                dbc.Col(
                    [
                        dmc.Card(
                            [
                                dmc.Text("Notas",
                                         weight=500, style={'text-align': 'Left', 'font-size': '14px'}),
                                dmc.Spoiler(
                                    showLabel="Ver más",
                                    hideLabel="Ocultar",
                                    maxHeight=165,
                                    id='notes',
                                )
                            ],
                            withBorder=True,
                            shadow="sm",
                            radius="md",
                        ),
                    ],
                    width=8,
                ),
            ]),

            # Stores
            dcc.Store(id='latitud'),
            dcc.Store(id='longitud'),
            dcc.Store(id='linea'),
            dcc.Store(id='coverage-info'),
            dcc.Store(id='search-incident-flag'),

            # Status incident
            dcc.Store(id='status-incidente'),

            # The dcc.Store for voice and data serving cells may contain:
            # None (invalid line), text (No data or query error) and data (serving cells)
            dcc.Store(id='serving-cells-voz'),
            dcc.Store(id='serving-cells-datos'),
            dcc.Store(id='device-info-voz'),
            dcc.Store(id='device-info-datos'),
            dcc.Store(id='soc-dates'),

            dcc.Store(id='aprovi-info'),
            dcc.Store(id='acbt-info'),
            dcc.Store(id='maximo-info'),
            dcc.Store(id='summary-info'),
            dcc.Store(id='solution-info'),
            dcc.Store(id='opex-capex-info'),

            html.Br(),
            dmc.Button("Consultar Información",
                       variant="gradient", id='query-button'),
            html.Br(),
            dmc.Tabs(
                tabs_layout,
                id="tabs",
                value="coverage-tab",
                orientation="horizontal",
                style={'margin-top': '1.5rem'}
            ),
        ],
        style={'padding': '0.5rem 2rem',
               'min-height': 'calc(-60px + 100vh)'}
    )


clientside_callback(
    """
    function updateLoadingState(n_clicks) {
        return true
    }
    """,
    Output("query-button", "loading", allow_duplicate=True),
    Input("query-button", "n_clicks"),
    prevent_initial_call=True,
)


clientside_callback(
    """
    function updateLoadingState(n_clicks) {
        return true
    }
    """,
    Output("search-icon", "loading", allow_duplicate=True),
    Input("search-icon", "n_clicks"),
    prevent_initial_call=True,
)


@callback(Output('query-manual', 'style'),
          Input('type-query', 'checked'))
def display_manual_query(checked):
    if checked:
        return {'display': '-webkit-inline-box', 'margin': '1rem 0rem'}
    return {'display': 'none', 'margin': '1rem 0rem'}


@ callback(Output('incident-select', 'data'),
           Output('incident-select', 'value', allow_duplicate=True),
           Output('cel-input', 'value', allow_duplicate=True),
           Output('latitude-input', 'value', allow_duplicate=True),
           Output('longitude-input', 'value', allow_duplicate=True),
           Input('regional', 'value'),
           State('assigned-store', 'data'),
           State('search-incident-flag', 'data'),
           prevent_initial_call=True)
def get_incident_list(selec_regional, df_data, search_flag):
    if isinstance(selec_regional, str):
        df_assigned = pd.DataFrame(df_data)
        df_incidents = df_assigned[df_assigned['grupo_name']
                                   == f'INGENIERIA RF {selec_regional}']
        if not df_incidents.empty:
            df_incidents = df_incidents.sort_values(by=['fecha_creacion'])
            incident_list = [{'label': row[0] + ' - ' + str(row[6]).title(), 'value': row[0]}
                             for _, row in df_incidents.iterrows()]
            init_value = incident_list[0]['value']
            return incident_list, init_value, no_update, no_update, no_update
        return [], None, '', '', ''
    if search_flag:
        return [], None, no_update, no_update, no_update
    return [], None, '', '', ''


@ callback(Output('incident-info', 'children'),
           Output('notes', 'children'),
           Output('latitud', 'data'),
           Output('longitud', 'data'),
           Output('linea', 'data'),
           Output('tabs', 'children'),
           Output('cel-input', 'value'),
           Output('latitude-input', 'value'),
           Output('longitude-input', 'value'),
           Output('solution-info', 'data'),
           Output('incident-select', 'value'),
           Output('regional', 'value'),
           Output("modal-incident", "opened", allow_duplicate=True),
           Output("modal-incident", "children"),
           Output('incident-input', 'value'),
           Output('search-icon', 'loading'),
           Output('search-incident-flag', 'data'),
           Output('status-incidente', 'data', allow_duplicate=True),
           Input('incident-select', 'value'),
           Input('search-icon', 'n_clicks'),
           State('assigned-store', 'data'),
           State('incident-input', 'value'),
           prevent_initial_call=True)
def get_incident_info(incident, _, df_data, incident_manual):
    status = None   # For incidents assigned to RF, when summary is generated it will be querying the status
    search_flag = False
    button_clicked = ctx.triggered_id
    if button_clicked == 'search-icon' and incident_manual != '':
        search_flag = True
        # Regular expression pattern
        pattern = r"^INC\d{12}$"
        if not bool(re.match(pattern, incident_manual)):
            modal_info = dmc.Text("Número de Incidente inválido.", style={
                                  'font-size': '14px'})
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, \
                no_update, no_update, no_update, no_update, True, modal_info, no_update, False, search_flag, status
        token, _ = rmdy.remedy_login()
        if token is None:
            modal_info = dmc.Text(
                "No se pudo obtener la información del incidente.", style={'font-size': '14px'})
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, \
                no_update, no_update, no_update, no_update, True, modal_info, no_update, False, search_flag, status
        incident_info, _ = rmdy.remedy_get_info(
            token, incident_manual)
        if incident_info is None:
            modal_info = dmc.Text(
                "No se encontró información para este incidente.", style={'font-size': '14px'})
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, \
                no_update, no_update, no_update, no_update, True, modal_info, no_update, False, search_flag, status

        status = incident_info["Status"]
        fecha_inicio = incident_info["Submit Date"][0:-9]
        past_date = datetime.strptime(fecha_inicio, "%Y-%m-%dT%H:%M:%S")
        past_date = past_date - timedelta(hours=5)
        days_passed = (datetime.now() - past_date).days
        fecha_inicio = past_date.strftime("%Y-%m-%d %H:%M:%S")

        notas = incident_info["Detailed Decription"]
        lat, lon = rmdy.extract_coordinates(notas)
        lat = round(float(lat), 6) if lat else ''
        lon = round(float(lon), 6) if lon else ''
        cliente, linea = rmdy.extract_customer_name_and_line(notas)
        text_split = rmdy.split_text(incident_info['Description'])
        tipificacion = text_split[0]
        originador = text_split[1]

        # Disable regional and incidente select
        disable_flag = True
        # Clear incident input
        clear_incident_input = no_update
    elif incident:
        df_assigned_inc = pd.DataFrame(df_data)
        df_info = df_assigned_inc[df_assigned_inc['numero_incidente'] == incident]
        df_info = df_info.reset_index(drop=True)
        lat = df_info.loc[0]['latitud']
        lon = df_info.loc[0]['longitud']
        if np.isnan(lat):
            lat = ''
        else:
            lat = round(lat, 6)
        if np.isnan(lon):
            lon = ''
        else:
            lon = round(lon, 6)
        linea = df_info.loc[0]['linea_que_presenta_la_falla']
        fecha_inicio = df_info.loc[0]['fecha_creacion']
        past_date = datetime.strptime(fecha_inicio, "%Y-%m-%dT%H:%M:%S")
        days_passed = (datetime.now() - past_date).days
        fecha_inicio = past_date.strftime("%Y-%m-%d %H:%M:%S")
        cliente = df_info.loc[0]['cliente']
        tipificacion = df_info.loc[0]['tipificacion']
        originador = df_info.loc[0]['originador']
        notas = df_info.loc[0]['notas']

        # Disable regional and incidente select
        disable_flag = no_update
        # Clear incident input
        clear_incident_input = ''
    else:
        return None, None, None, None, None, None, None, None, None, None, None, None, no_update, no_update, no_update, \
            False, no_update, status
    info = html.P(
        [
            html.B(
                "Cliente: "), str(cliente).capitalize(),
            html.Br(), html.B("Línea Afectada: "), html.B(
                linea, style={'color': 'deeppink'}),
            html.Br(),
            html.B("Tipificación: "), str(tipificacion).title(),
            html.Br(), html.B(
                "Originador: "), str(originador).capitalize(),
            html.Br(), html.B(
                "Fecha Creación: "), fecha_inicio,
            html.Br(), html.B("Días Transcurridos: "),
            dmc.Badge(str(days_passed), variant="filled",
                      color=define_color(days_passed), style={'vertical-align': 'middle'}),

            html.Br(), html.B("Latitud: "), str(lat),
            html.Br(), html.B("Longitud: "), str(lon)
        ],
        style={'font-family': 'Roboto',
               'margin': '0px', 'font-size': '14px'}
    )
    formatted_note = "\n".join(part.split(":")[0].capitalize() + ":" + ":".join(part.split(
        ":")[1:]) if ":" in part else part.capitalize() for part in notas.split("|"))
    notes = html.Pre(formatted_note, style={
        'font-family': 'Roboto', 'white-space': 'pre-wrap'})
    # Clear Tabs Info
    return info, notes, lat, lon, linea, tabs_layout, linea, lat, lon, {}, disable_flag, disable_flag, no_update, \
        no_update, clear_incident_input, False, search_flag, status


@ callback(Output('coverage-msg', 'children'),
           Output('coverage-info', 'data'),
           Output('lte-map-title', 'children'),
           Output('lte-map', 'srcDoc'),
           Output('lte-map', 'style'),
           Output('umts-map-title', 'children'),
           Output('umts-map', 'srcDoc'),
           Output('umts-map', 'style'),
           Input('query-button', 'n_clicks'),
           State('latitud', 'data'),
           State('longitud', 'data'),
           State('type-query', 'checked'),
           State('latitude-input', 'value'),
           State('longitude-input', 'value'),
           State('incident-select', 'value'),
           prevent_initial_call=True)
def get_coverage_map(_, lat_inc, lon_inc, manual_query, lat_input, lon_input, incident):
    # Insert Log Event
    if isinstance(incident, str):
        if 'displayname' in session:
            db.insert_log_event(3, 1, session['displayname'])
        else:
            db.insert_log_event(3, 1)
    else:
        if 'displayname' in session:
            db.insert_log_event(4, 1, session['displayname'])
        else:
            db.insert_log_event(4, 1)

    # Consulta cobertura
    try:
        lat = float(lat_input if manual_query else lat_inc)
        lon = float(lon_input if manual_query else lon_inc)
    except (ValueError, TypeError):
        cov_msg = "Coordenadas no válidas"
        print('Numero de linea invalido, no se consulta SOC')
        return dmc.Alert(cov_msg, title="Cobertura", color="red"), cov_msg, None, None, None, None, None, None

    print(f'Consultando cobertura para latitud {lat} y longitud {lon}...')
    lte_map_title, umts_map_title = None, None
    lte_src_doc, umts_src_doc = None, None
    lte_msg, umts_msg = None, None
    cov_msg = None
    lte_display_map, umts_display_map = {
        'display': 'none'}, {'display': 'none'}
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


@ callback(Output('soc-text-voz', 'children'),
           Output('servingcell-info', 'children'),
           Output('datatable-detail', 'children'),
           Output('datatable-srvquality2', 'children'),
           Output('datatable-summary', 'children'),
           Output('serving-cells-voz', 'data'),
           Output('device-info-voz', 'data'),
           Output('soc-dates', 'data'),
           Input('query-button', 'n_clicks'),
           State('linea', 'data'),
           State('type-query', 'checked'),
           State('cel-input', 'value'),
           prevent_initial_call=True)
def get_soc_voz_info(_, linea, manual_query, cel_input):
    complaint_scene = 1     # Complaint Scene 'Voice'
    complaint_dimension = 0  # Complaint Dimension 'Failure Analysis'
    soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells, dev_info, soc_dates = \
        get_soc_info(cel_input if manual_query else linea,
                     complaint_scene, complaint_dimension)
    return soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells, dev_info, soc_dates


@ callback(Output('soc-text-datos', 'children'),
           Output('servingcell-info-datos', 'children'),
           Output('datatable-detail-datos', 'children'),
           Output('datatable-srvquality2-datos', 'children'),
           Output('datatable-summary-datos', 'children'),
           Output('serving-cells-datos', 'data'),
           Output('device-info-datos', 'data'),
           Input('serving-cells-voz', 'data'),
           State('linea', 'data'),
           State('type-query', 'checked'),
           State('cel-input', 'value'),
           prevent_initial_call=True)
def get_soc_datos_info(_, linea, manual_query, cel_input):
    complaint_scene = 4     # Complaint Scene 'Data'
    complaint_dimension = 0  # Complaint Dimension 'Failure Analysis'
    soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells, dev_info, _ = get_soc_info(
        cel_input if manual_query else linea, complaint_scene, complaint_dimension)
    return soc_msg, cell_msg, table_detail, table_svrquality2, table_summary, serving_cells, dev_info


@ callback(Output('provisioning-info', 'children'),
           Output('aprovi-info', 'data'),
           Input('query-button', 'n_clicks'),
           State('linea', 'data'),
           State('type-query', 'checked'),
           State('cel-input', 'value'),
           prevent_initial_call=True)
def get_provisioning_info(_, linea, manual_query, cel_input):
    try:
        linea = int(cel_input if manual_query else linea)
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


@ callback(Output('datatable-acbt', 'children'),
           Output('acbt-info', 'data'),
           Input('serving-cells-datos', 'data'),
           State('serving-cells-voz', 'data'),
           prevent_initial_call=True)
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

    acbt_df = db.get_acbt_info(cells)
    # acbt_df = db.get_acbt_info_sqlite(cells)
    if not acbt_df.empty:
        acbt_df['alta_carga'] = acbt_df['alta_carga'].astype(int)
        acbt_df['bajo_throughput'] = acbt_df['bajo_throughput'].astype(int)
        acbt_df['BC-BT'] = acbt_df.apply(lambda row: 1 if row['alta_carga']
                                         == 0 and row['bajo_throughput'] == 1 else 0, axis=1)
        print("alta arga:", acbt_df['alta_carga'])
        print("bajo_throughput:", acbt_df['bajo_throughput'])
        print("BC-BT:", acbt_df['BC-BT'])

        # Agregar columna "Servidora" para identificar el tipo de celda
        acbt_df['Servidora'] = acbt_df['eutrancellfdd'].apply(
            lambda x: 'Voz' if x in voice_cells else ('Datos' if x in data_cells else None))
        acbt_df = acbt_df[['week', 'eutrancellfdd', 'Servidora', 'users_rrconnected_avg',
                           'throughputcell_dl_mbps', 'prb_dl_avail', 'prb_dl_used', 'cqi', 'banda_bw',
                           'alta_carga__bajo_th', 'BC-BT']]
        print("alta_carga__bajo_th_1:", acbt_df['alta_carga__bajo_th'])

        acbt_df = acbt_df.rename(columns={'week': 'Semana', 'eutrancellfdd': 'Celda',
                                          'users_rrconnected_avg': 'Users RRC Conn (Avg)',
                                          'throughputcell_dl_mbps': 'Tph Cell DL (Mbps)',
                                          'prb_dl_avail': 'PRB DL Avail', 'prb_dl_used': 'PRB DL Used', 'cqi': 'CQI',
                                          'banda_bw': 'Banda-BW', 'alta_carga__bajo_th': 'AC-BT'})
        
        
        print("AC-BT:", acbt_df['AC-BT'])
        print(acbt_df.columns)
        print(acbt_df.values)
        print(acbt_df)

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


@ callback(Output('datatable-maximo', 'children'),
           Output('maximo-info', 'data'),
           Input('serving-cells-datos', 'data'),
           State('serving-cells-voz', 'data'),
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
    return table_maximo, maximo_msg


@ callback(Output('summary', 'children'),
           Output('falla-info', 'style'),
           Output('query-button', 'loading'),
           Output('status-incidente', 'data'),
           Output('summary-info', 'data'),
           Input('maximo-info', 'data'),
           Input('coverage-info', 'data'),
           State('coverage-info', 'data'),
           State('device-info-voz', 'data'),
           State('device-info-datos', 'data'),
           State('soc-dates', 'data'),
           State('serving-cells-voz', 'data'),
           State('serving-cells-datos', 'data'),
           State('aprovi-info', 'data'),
           State('acbt-info', 'data'),
           State('incident-select', 'value'),
           State('status-incidente', 'data'),
           prevent_initial_call=True)
def summary(maximo_info, _, cov_info, dev_info_voz, dev_info_datos, soc_dates, serv_voice_cells, serv_data_cells,
            aprovi_info, acbt_info, incident, inc_status):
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
        dev_text += "No es posible obtener la informacón del dispositivo<br>"
        if dev_info_voz:
            dev_text += dev_info_voz
    dev_text += '<hr>'

    # Provisioning info
    volte_text = '<h6>Información de Aprovisionamiento 🔧</h6><br>'
    if not isinstance(aprovi_info, str):
        volte_text += f"<b>IMSI:</b> {aprovi_info['imsi']}<br>"
        volte_text += f"<b>Tipo SIM:</b> {aprovi_info['cardtype']}<br>"
        volte_text += f"<b>VoLTE Tag:</b> {aprovi_info['voltetag']}<br>"
        volte_text += f"<b>Registrado en IMS:</b> {aprovi_info['UE-Register-AtIMS']}<br>"
    else:
        volte_text += aprovi_info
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
            else:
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

    if soc_dates is not None:
        notas = '* Celdas servidoras (Voz y Datos) se calculan por eventos en SOC (num eventos / num total de eventos).'
        notas += f'\nLa consulta SOC se realizó entre {soc_dates[0]} y {soc_dates[1]}.\n'
    else:
        notas = '* Celdas servidoras (Voz y Datos) se calculan por eventos en SOC (num eventos / num total de eventos).'
    disclaimer = 'Nota: Información generada automáticamente por la herramienta AURA.'

    resume_text = dev_text + volte_text + cov_text + scells_voz_text + scells_datos_text +\
        acbt_text + maximo_text

    # Use markdownify() function to convert HTML to Markdown
    markdown_text = markdownify.markdownify(resume_text)

    summary_text = [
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
                    dcc.Clipboard(id="clipb-summary",
                                  target_id="card-summary",
                                  style={"position": "absolute",
                                         "top": 10,
                                         "right": 20,
                                         "fontSize": 18,
                                         "padding-top": "5px"
                                         }),
                    dbc.Tooltip(
                        "Copiar al portapapeles",
                        target="clipb-summary",
                        placement='top',
                        style={'font-size': '12px'}
                    )
                ])
            ],
            id="card-summary",
            withBorder=True,
            shadow="sm",
            radius="md",
            style={'padding': '1rem'}
        )
    ]

    falla_info_style = {'padding-left': '2rem', 'display': 'block'}
    print('Resumen finalizado!')

    if inc_status is None:
        # Check if the incident is in assigned state
        token, login_msg = rmdy.remedy_login()
        if not token is None:
            status = rmdy.remedy_get_status(token, incident)
            if not status is None:
                inc_status = status
        else:
            print(login_msg)

    # Generate resume as a plain text
    resume_text += notas + '\n\n' + disclaimer
    replace_dict = {'<br>': '\n', '<b>': '', '</b>': '', '<h6>': '', '</h6>': '',
                    '<hr>': '\n___________________________________________________\n\n'}
    for old, new in replace_dict.items():
        resume_text = resume_text.replace(old, new)

    return summary_text, falla_info_style, False, inc_status, resume_text


@ callback(Output('diagnostico', 'children'),
           Output('solucion', 'children'),
           Output('diagnostico', 'style'),
           Output('solucion', 'style'),
           Output('alerts', 'style'),
           Output('radiogroup-solution', 'style'),
           Output('select-solution', 'style'),
           Output('item-note-2', 'style'),
           Output('input-nota-2', 'value'),
           Output('control-coordenadas', 'children'),
           Output('input-coordenadas', 'value'),
           Output("btn-resolve", "disabled"),
           Input('falla-select', 'value'),
           Input('radiogroup-solution', 'value'),
           State('latitud', 'data'),
           State('longitud', 'data'),
           State('type-query', 'checked'),
           State('latitude-input', 'value'),
           State('longitude-input', 'value'),
           State('status-incidente', 'data'),
           prevent_initial_call=True)
def diagnostico(fail_type, aprob_value, lat_input, lon_input, manual_query, lat_inc, lon_inc, inc_status):
    # Determine whether to enable the close button
    disable_button = True
    if not inc_status is None:
        if inc_status in ['Assigned', 'In Progress']:
            disable_button = False

    # Determine whether or not to display the whole tipification div, diagnostic field, the solution field
    if fail_type is None:
        display_alerts = {'display': 'none'}
        display_aprob_radiogroup = {'display': 'none'}
        return no_update, no_update, no_update, no_update, display_alerts, display_aprob_radiogroup, no_update, \
            no_update, no_update, no_update, no_update, disable_button
    if fail_type == 'Otra solución':
        display_alerts = {'display': 'block'}
        display_aprob_radiogroup = {'display': 'none'}
        display_diagnostico = {'display': 'none'}
        display_solucion = {'display': 'none'}
        display_sol_options = {'display': 'none'}
        display_nota_2 = {'display': 'block'}
        return no_update, no_update, display_diagnostico, display_solucion, display_alerts, display_aprob_radiogroup, \
            display_sol_options, display_nota_2, no_update, no_update, no_update, disable_button
    if fail_type == 'Optimización':
        display_alerts = {'display': 'block'}
        display_aprob_radiogroup = {'display': 'block'}
        display_diagnostico = {'display': 'none'}
        display_solucion = {'display': 'block'}
    else:
        display_alerts = {'display': 'block'}
        display_aprob_radiogroup = {'display': 'block'}
        display_diagnostico = {'display': 'block'}
        display_solucion = {'display': 'block'}

    lat = lat_input if manual_query else lat_inc
    lon = lon_input if manual_query else lon_inc
    coordenadas_input_value = str(lat) + ", " + str(lon)
    coordenadas = "Coordenadas: " + coordenadas_input_value
    diagnosis = dx.diagnostico[fail_type][0]
    if dx.diagnostico[fail_type][1] == 1:
        display_aprob_radiogroup = {'display': 'block'}
        display_nota_2 = {'display': 'none'}
        solution = dx.solucion[dx.diagnostico[fail_type][1]][aprob_value]
        if aprob_value == 'No Aprobada':
            display_sol_options = {'display': 'block'}
        else:
            display_sol_options = {'display': 'none'}
    else:
        solution = dx.solucion[dx.diagnostico[fail_type][1]]
        display_aprob_radiogroup = {'display': 'none'}
        display_sol_options = {'display': 'none'}
        display_nota_2 = {'display': 'block'}
    return diagnosis, solution, display_diagnostico, display_solucion, display_alerts, display_aprob_radiogroup, \
        display_sol_options, display_nota_2, '', coordenadas, coordenadas_input_value, disable_button


@ callback(Output('control-soluciones', 'children'),
           Input('chips-soluciones', 'value'),
           prevent_initial_call=True)
def change_solution(solution_value):
    return "Tipo de Solución: " + solution_value


@ callback(Output('control-coordenadas', 'children', allow_duplicate=True),
           Input('input-coordenadas', 'value'),
           prevent_initial_call=True)
def change_coordinates(coordinates_value):
    return "Coordenadas: " + coordinates_value


@ callback(Output('control-tecnologia', 'children'),
           Input('chips-tecnologia', 'value'),
           prevent_initial_call=True)
def change_tech(tech_value):
    return "Tecnología: " + tech_value


@ callback(Output('control-nota', 'children'),
           Input('input-nota', 'value'),
           prevent_initial_call=True)
def change_note(note_value):
    return "Nota o celda a expandir: " + note_value


def create_table(df, solution):
    df = df.dropna()
    columns, values = df.columns.tolist(), df.values
    columns[1] = list(solution_dict.keys())[list(
        solution_dict.values()).index(solution)]
    header = [html.Tr([html.Th(col) for col in columns])]
    rows = []
    for row in values:
        cells = []
        for cell in row:
            if isinstance(cell, float) and pd.notnull(cell):
                cell = f"${cell:,.2f}"
            cell_element = html.Td(cell)
            cells.append(cell_element)
        row_element = html.Tr(cells)
        rows.append(row_element)
    table = [html.Thead(header), html.Tbody(rows)]
    return table


@ callback(Output('tabla-costeo-opex', 'children'),
           Output('tabla-costeo-capex', 'children'),
           Output('opex-capex-info', 'data'),
           Input('chips-soluciones', 'value'),
           prevent_initial_call=True)
def tabla_costeos(solucion):
    if not solucion is None:
        costeo = costeos_df[solution_dict[solucion].upper()].reset_index()
        opex_df = costeo.head(8).dropna()
        opex = create_table(opex_df, solution_dict[solucion])
        tabla_opex = dmc.Table(
            opex,
            verticalSpacing="sm",
            horizontalSpacing=10,
            highlightOnHover=True,
        )
        capex_df = costeo.tail(5).dropna()
        capex = create_table(capex_df, solution_dict[solucion])
        tabla_capex = dmc.Table(
            capex,
            verticalSpacing="sm",
            horizontalSpacing=10,
            highlightOnHover=True,
        )

        opex_df[solution_dict[solucion].upper()] = opex_df[solution_dict[solucion].upper(
        )].apply(lambda x: "${:,.2f}".format(x))
        formatted_opex = tabulate(opex_df, headers='keys', tablefmt='simple',
                                  showindex=False, colalign=("left", "right"), stralign='left')
        capex_df[solution_dict[solucion].upper()] = capex_df[solution_dict[solucion].upper(
        )].apply(lambda x: "${:,.2f}".format(x))
        formatted_capex = tabulate(capex_df, headers='keys', tablefmt='simple',
                                   showindex=False, colalign=("left", "right"), stralign='left')

        opex_capex_info = {'opex': formatted_opex, 'capex': formatted_capex}

        return tabla_opex, tabla_capex, opex_capex_info
    return None, None, None


@ callback(Output("modal-resolve", "opened", allow_duplicate=True),
           Output("modal-resolve", "children"),
           Output('solution-info', 'data', allow_duplicate=True),
           Input('btn-resolve', 'n_clicks'),
           State('falla-select', 'value'),
           State('radiogroup-solution', 'value'),
           State('diagnostico', 'children'),
           State('solucion', 'children'),
           State('chips-soluciones', 'value'),
           State('input-coordenadas', 'value'),
           State('chips-tecnologia', 'value'),
           State('input-nota', 'value'),
           State('input-nota-2', 'value'),
           State('opex-capex-info', 'data'),
           State("modal-resolve", "opened"),
           prevent_initial_call=True)
def resolved_incident(n_clicks, fail_type, aprob_value, diagnosis, solution, solution_value, coordinates_value,
                      tech_value, note_value, note_value_2, opex_capex_info, opened):
    if not n_clicks is None:
        sol_text = ''
        # Diagnosis info
        if isinstance(diagnosis, str):
            sol_text += 'DIAGNOSTICO:\n' + diagnosis + '\n\n'

        # Solution info
        if isinstance(solution, str):
            sol_text += 'SOLUCIÓN:\n' + solution + '\n\n'

        # Solution Items
        if dx.diagnostico[fail_type][1] == 1:
            if aprob_value == 'No Aprobada':
                sol_text += 'Tipo de Solución: ' + solution_value + '\n'
                sol_text += 'Coordenadas: ' + coordinates_value + '\n'
                sol_text += 'Tecnología: ' + tech_value + '\n'
                if note_value != '':
                    sol_text += 'Información adicional o celda a expandir: ' + \
                        note_value + '\n'
                sol_text += '\nCosteo del proyecto OPEX: \n\n' + \
                    opex_capex_info['opex'] + '\n\n'
                sol_text += 'Costeo del proyecto CAPEX:\n\n' + \
                    opex_capex_info['capex'] + '\n\n'
        elif note_value_2 != '':
            if fail_type == 'Otra solución':
                sol_text += note_value_2
            else:
                sol_text += 'Información adicional: ' + note_value_2 + '\n'
        else:
            modal_info = dmc.Text("Debe diligenciar el campo de información adicional para el cierre del incidente.",
                                  style={'font-size': '14px'}),
            return not opened, modal_info, sol_text

        sol_text += f"\nNota: Incidente resuelto desde la herramienta AURA por {session['displayname']} ({session['username']})."
        print(sol_text)

        modal_info = [
            dmc.Select(
                label="Motivo del cierre:",
                data=list(
                    rmdy.status_reason),
                placeholder="Seleccione un motivo",
                id="reason-select",
                searchable=True,
                clearable=True,
                w=255,
                icon=DashIconify(
                    icon="radix-icons:magnifying-glass"),
                nothingFound="Opción no encontrada",
                style={
                    'margin-bottom': '1rem'},
            ),
            dmc.Text(
                "Si esta seguro de resolver este incidente, con la información suministrada, pulse el boton 'Resolver'",
                style={'font-size': '14px'}),
            dmc.Space(h=15),
            dmc.Text(
                "La información de DIAGNOSTICO y SOLUCIÓN seran agregadas a la nota de cierre del incidente.",
                style={'font-size': '14px'}),
            dmc.Space(h=30),
            dmc.Group(
                [
                    dmc.Button(
                        "Resolver", id="modal-submit-button"),
                ],
                position="right",
            ),
        ]

        return not opened, modal_info, sol_text
    return opened, None, None


@callback(Output("reason-select", "error", allow_duplicate=True),
          Input("reason-select", "value"),
          prevent_initial_call=True)
def select_value(value):
    return "Debe seleccionar una opción!" if value == "" else ""


clientside_callback(
    """
    function updateLoadingState(n_clicks) {
        return true
    }
    """,
    Output("modal-submit-button", "loading", allow_duplicate=True),
    Input("modal-submit-button", "n_clicks"),
    prevent_initial_call=True,
)


@ callback(Output("modal-resolve", "children", allow_duplicate=True),
           Output("reason-select", "error", allow_duplicate=True),
           Output("modal-submit-button", "loading"),
           Output("btn-resolve", "disabled", allow_duplicate=True),
           Input("modal-submit-button", "n_clicks"),
           State('incident-select', 'value'),
           State('summary-info', 'data'),
           State('solution-info', 'data'),
           State("reason-select", "value"),
           State('incident-input', 'value'),
           prevent_initial_call=True)
def update_incident_info(n_clicks, incident, summary_info, resolution_note, reason, incident_input):
    button_disabled = False
    if n_clicks is None:
        return no_update, "", False, button_disabled
    if reason is None:
        return no_update, "Debe seleccionar una opción!", False, button_disabled

    if incident is None:
        incident = incident_input

    msg_icon = "material-symbols-light:error-outline"
    icon_color = "red"

    token, login_msg = rmdy.remedy_login()

    if token is None:
        print(login_msg)
        notification_msg = "Error: No fue posible resolver el incidente."
    else:
        # REMEDY ADD Note
        note_text = 'Nota previa de cierre de incidente\n\n' + summary_info
        note_response = rmdy.remedy_add_note(token, incident, note_text)
        print(note_response)
        # REMEDY RESOLVE
        res_code, res_msg = rmdy.remedy_resolve_inc(
            token, incident, resolution_note, reason)
        if res_code is None:
            print(res_msg)
            notification_msg = "Error: No fue posible resolver el incidente."
        else:
            notification_msg = "Incidente Resuelto correctamente!!"
            # Insert Log Event
            if 'displayname' in session:
                db.insert_log_event(6, 1, session['displayname'])
            else:
                db.insert_log_event(6, 1)
            msg_icon = "material-symbols-light:check"
            icon_color = "green"
            button_disabled = True

    modal_info = [
        dmc.Group(
            [
                DashIconify(icon=msg_icon, color=icon_color,
                            width=36, height=36),
                dmc.Text(notification_msg, style={'font-size': '14px'}),
            ]
        ),
        dmc.Space(h=30),
        dmc.Group(
            [
                dmc.Button(
                    "Cerrar", id="modal-close-button"),
            ],
            position="right",
        )
    ]

    return modal_info, "", False, button_disabled


@ callback(Output("modal-resolve", "opened"),
           Input("modal-close-button", "n_clicks"),
           State("modal-resolve", "opened"),
           prevent_initial_call=True)
def update_loading_state(n_clicks, opened):
    if n_clicks is None:
        return opened
    return not opened
