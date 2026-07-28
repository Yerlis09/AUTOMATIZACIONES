from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash.dependencies import Input, Output, State
from dash import dcc, callback, register_page
import dash_bootstrap_components as dbc
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from flask_login import login_required

import config as cfg
from decrypt import decrypt
import database as db


register_page(__name__)

px.set_mapbox_access_token(decrypt(cfg.MAPBOX))

regionales = ['INGENIERIA RF SURORIENTE',
              'INGENIERIA RF BUCARAMANGA',
              'INGENIERIA RF BOGOTA',
              'INGENIERIA RF MEDELLIN',
              'INGENIERIA RF COSTA',
              'INGENIERIA RF SUROCCIDENTE',
              'INGENIERIA RF PEREIRA']


@login_required
def layout():
    return dbc.Container(
        [
            dcc.Download(id="download-inc_data"),
            dmc.Grid(
                [
                    dmc.Col([
                        dmc.Card(
                            [
                                dmc.Text("Inc Asignados Ing RF:",
                                         weight=400,
                                         style={'text-align': 'center', 'margin': '0 10px'}),
                                dmc.Text(id='total-assigned',
                                         size="xl",
                                         style={'font-size': '20px',
                                                'text-align': 'center', 'color': 'deeppink', 'margin-right': '1rem'}),
                                dmc.ActionIcon(
                                    DashIconify(
                                        icon="material-symbols-light:cloud-download-outline", width=40),
                                    size="lg",
                                    variant="subtle",
                                    id="download-icon",
                                    color="teal",
                                    n_clicks=0,
                                    mb=10,
                                    style={'margin': '0 10px'}
                                ),
                            ],
                            withBorder=True,
                            shadow="False",
                            radius="md",
                            style={'display': 'flex', 'width': 'fit-content',
                                   'align-items': 'center', 'padding': '0.4rem 1rem'}
                        )
                    ], span=4, style={'padding': 0}),
                    dmc.Col([
                        dmc.Card(
                            [
                                dmc.Text("Prom. tiempo de cierre de Inc:",
                                         weight=400,
                                         style={'text-align': 'center', 'margin': '0 10px'}),
                                dmc.Text(id='closing-time',
                                         size="xl",
                                         style={'font-size': '20px',
                                                'text-align': 'center', 'color': 'deeppink', 'margin-right': '1rem'}),
                            ],
                            withBorder=True,
                            shadow="False",
                            radius="md",
                            style={'display': 'flex', 'width': 'fit-content',
                                   'align-items': 'center', 'padding': '0.5rem 1rem'}
                        )
                    ], span=5, style={'padding': 0}),
                    dmc.Col(
                        [
                            dmc.Select(
                                placeholder="Seleccione Regional",
                                id="regional-select",
                                data=[reg for reg in regionales],
                                searchable=True,
                                clearable=True,
                                nothingFound="Opción no encontrada",
                                style={"width": 300}
                            ),
                        ],
                        span=3,
                        style={'padding': 0, 'display': 'flex',
                               'align-items': 'center', 'justify-content': 'end'}
                    ),
                ],
                gutter="md",
                style={'margin': 0},
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dmc.Card(
                            dcc.Graph(id='graph-regionales',
                                      config={'displayModeBar': False}),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding-top': 0}
                        ),
                    ),
                    dbc.Col(
                        dmc.Card(
                            dcc.Graph(id='graph-tipificaciones',
                                      config={'displayModeBar': False}),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding-top': 0}
                        ),
                    )
                ],
                style={'margin-top': '0.5rem'}
            ),
            dmc.Space(h=20),
            dmc.Text("Incidentes Georeferenciados",
                     style={'font-weight': '400'}),
            dbc.Row(
                [
                    dbc.Col(
                        dmc.Card(
                            dbc.Col(dcc.Graph(id='map-graph',
                                              config={'displayModeBar': False})),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding': 0}
                        ),
                    ),
                ],
                style={'margin-top': '0.5rem'}
            ),
            dmc.Space(h=20),
            dmc.Text("Estadísticas de Gestión de Incidentes",
                     style={'font-weight': '400'}),
            dbc.Row(
                [
                    dbc.Col(
                        dmc.Card(
                            dbc.Col(dcc.Graph(id='assigned-hist-graph',
                                              config={'displayModeBar': False})),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding': 0}
                        ),
                    )
                ],
                style={'margin-top': '0.5rem'}
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dmc.Card(
                            dbc.Col(dcc.Graph(id='assigned-graph',
                                              config={'displayModeBar': False})),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding': 0}
                        ),
                    )
                ],
                style={'margin-top': '0.5rem'}
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dmc.Card(
                            dbc.Col(dcc.Graph(id='resolved-graph',
                                              config={'displayModeBar': False})),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding': 0}
                        ),
                    )
                ],
                style={'margin-top': '0.5rem'}
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dmc.Card(
                            dbc.Col(dcc.Graph(id='compare-graph',
                                              config={'displayModeBar': False})),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding': 0}
                        ),
                    )
                ],
                style={'margin-top': '0.5rem'}
            ),
            dbc.Row(
                [
                    dbc.Col(
                        dmc.Card(
                            dbc.Col(dcc.Graph(id='days-elapsed-graph',
                                              config={'displayModeBar': False})),
                            withBorder=True,
                            shadow="xs",
                            radius="md",
                            style={'padding': 0}
                        ),
                    )
                ],
                style={'margin-top': '0.5rem'}
            ),
        ],
        style={'padding': '0.5rem 2rem', 'min-height': 'calc(-60px + 100vh)'}
    )


@ callback(Output('total-assigned', 'children'),
           Output('graph-regionales', 'figure'),
           Input('assigned-store', 'data'))
def regional_graph(df_data):
    df_assigned = pd.DataFrame(df_data)
    df_reg = df_assigned.groupby('grupo_name')[
        'numero_incidente'].count().reset_index(name='Incidentes')
    df_reg = df_reg.sort_values(by=['Incidentes'], ascending=False)
    # Check and update DataFrame
    for regional in regionales:
        if regional not in df_reg['grupo_name'].values:
            df_reg = df_reg.append(
                {'grupo_name': regional, 'Incidentes': 0}, ignore_index=True)
    df_reg['grupo_name'] = df_reg['grupo_name'].str.replace(
        'INGENIERIA RF ', '')
    df_reg.grupo_name = df_reg.grupo_name.str.capitalize()
    df_reg = df_reg.rename(columns={'grupo_name': 'Regionales'})

    # Regionales
    fig_reg = px.bar(df_reg,
                     x='Regionales',
                     y='Incidentes',
                     text_auto=True,
                     title="Incidentes Asignados por Regional",
                     labels={'Regionales': 'Regionales',
                             'incidentes': 'Incidentes'},
                     opacity=0.9,
                     height=300,
                     template='plotly_white'  # 'ggplot2', 'seaborn', 'simple_white', 'plotly', 'plotly_white'
                     )
    fig_reg.update_layout(
        xaxis_title=None,
        margin={"t": 60, "r": 10, "b": 10, "l": 10},
        font_family="Roboto",
        font_size=12,
        title={'font': {'size': 16}},
        yaxis={'visible': False})
    fig_reg.update_traces(textposition="outside", cliponaxis=False)

    total_assigned = df_reg['Incidentes'].sum()
    return total_assigned, fig_reg


@callback(Output('closing-time', 'children'),
          Output('graph-tipificaciones', 'figure'),
          Output('map-graph', 'figure'),
          Output('assigned-hist-graph', 'figure'),
          Output('assigned-graph', 'figure'),
          Output('resolved-graph', 'figure'),
          Output('compare-graph', 'figure'),
          Output('days-elapsed-graph', 'figure'),
          Input('regional-select', 'value'),
          State('assigned-store', 'data'))
def graphs(regional, df_data):
    df_assigned = pd.DataFrame(df_data)
    if not regional is None:
        df_filtered = df_assigned[df_assigned['grupo_name'] == regional].copy(
        )
    else:
        df_filtered = df_assigned.copy()

    df_filtered = df_filtered.rename(columns={'numero_incidente': 'Incidente', 'estado_name': 'Estado',
                                              'grupo_name': 'Grupo Asignado', 'fecha_creacion': 'Fecha Creación',
                                              'resumen': 'Resumen', 'linea_que_presenta_la_falla': 'Línea Falla',
                                              'tipificacion': 'Tipificación', 'cliente': 'Cliente'})

    # Crear grafico Tipificaciones
    df_tip = df_filtered.copy()
    df_tip = df_tip.groupby('Tipificación')[
        'Incidente'].count().reset_index(name='Cantidad')
    df_tip = df_tip.sort_values(by=['Cantidad'], ascending=False)
    # Get the first five records
    top3 = df_tip.iloc[:5]
    # Calculate the sum of the remaining quantities
    others_quantity = df_tip.iloc[5:]['Cantidad'].sum()
    # Create a new record for 'OTROS'
    others = pd.DataFrame(
        {'Tipificación': ['OTROS'], 'Cantidad': [others_quantity]})
    # Concatenate the first three records with the new 'OTROS' record
    df_tip = pd.concat([top3, others], ignore_index=True)
    df_tip.Tipificación = df_tip.Tipificación.str.capitalize()

    fig_tip = px.pie(df_tip, values='Cantidad', names='Tipificación', hole=.4, height=300,
                     title='Tipificación de Incidentes')
    fig_tip.update_traces(textposition='outside', textinfo='label+percent')
    fig_tip.update_layout(
        font_family="Roboto",
        font_size=12,
        title={'font': {'size': 16}},
        showlegend=False,
        margin={"t": 60, "r": 10, "b": 10, "l": 10},
    )

    # Crear grafico de mapa
    df_map = df_filtered.dropna(subset=['latitud', 'longitud'])
    df_map = df_map.replace('INGENIERIA RF ', '', regex=True)
    df_map['Grupo Asignado'] = df_map['Grupo Asignado'].str.capitalize()

    fig_map = px.scatter_mapbox(df_map, lat="latitud", lon="longitud",  zoom=4,
                                center={"lat": 4.122108, "lon": -75.467422}, color="Grupo Asignado",
                                hover_data=["Incidente", "Fecha Creación",
                                            "Tipificación", "Cliente", "Línea Falla"]
                                )
    fig_map.update_layout(mapbox_style="open-street-map",
                          margin={"r": 0, "t": 0, "l": 0, "b": 0})
    # fig_map.update_layout(showlegend=False)
    fig_map.update_traces(marker={"size": 10})
    fig_map.update_layout(legend=dict(
        yanchor="top",
        y=0.99,
        xanchor="left",
        x=0.01
    ))

    # Crear grafico de historial de asignaciones
    assigned_df = db.get_assigned_resume(regional)
    assigned_df.columns = assigned_df.columns.str.capitalize()
    fig_assigned = px.line(assigned_df, x='Fecha', y='Cantidad', color='Regional',
                           line_shape='spline', template='plotly_white',
                           title='Incidentes en estado Asignado por Día x Regional')
    fig_assigned.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        legend_title=None,
        font_family="Roboto",
        font_size=12,
        title={'font': {'size': 16}}
    )

    # Crear grafico de historial de escalados
    escalados = db.get_escaladed_incidents(regional)
    escalados.columns = escalados.columns.str.capitalize()
    escalados_sum = escalados.groupby('Semana').sum()
    fig_escalados = px.bar(escalados, x='Semana', y='Cantidad', color='Regional',
                           template='plotly_white', title='Incidentes Asignados a RF por Semana (desde 18 Marzo)')
    fig_escalados.add_trace(go.Scatter(mode='text',
                                       x=escalados_sum.index,
                                       y=escalados_sum['Cantidad'].tolist(),
                                       text=[
                                           str(x) for x in escalados_sum['Cantidad'].tolist()],
                                       textposition='top center',
                                       showlegend=False,
                                       hoverinfo='none'
                                       ))
    fig_escalados.update_layout(
        yaxis_title=None,
        xaxis_dtick=2,
        legend_title=None,
        font_family="Roboto",
        font_size=12,
        title={'font': {'size': 16}}
    )

    # Crear grafico de historial de resueltos
    resueltos = db.get_resolved_incidents(regional)
    resueltos.columns = resueltos.columns.str.capitalize()
    resueltos_sum = resueltos.groupby('Semana').sum()
    fig_resueltos = px.bar(resueltos, x='Semana', y='Cantidad', color='Regional',
                           template='plotly_white', title='Incidentes Resueltos RF por Semana (2024)')
    fig_resueltos.add_trace(go.Scatter(mode='text',
                                       x=resueltos_sum.index,
                                       y=resueltos_sum['Cantidad'].tolist(),
                                       text=[
                                           str(x) for x in resueltos_sum['Cantidad'].tolist()],
                                       textposition='top center',
                                       showlegend=False,
                                       hoverinfo='none'
                                       ))
    fig_resueltos.update_layout(
        yaxis_title=None,
        legend_title=None,
        font_family="Roboto",
        font_size=12,
        title={'font': {'size': 16}}
    )

    # Crear grafico de historial de resueltos vs. escalados
    escalados_sum = escalados_sum.reset_index()
    escalados_sum['Tipo'] = 'Escalados'
    resueltos_sum = resueltos_sum.reset_index()
    resueltos_sum['Tipo'] = 'Resueltos'
    df_compare = pd.concat([escalados_sum, resueltos_sum], ignore_index=True)

    fig_compare = px.line(df_compare, x='Semana', y='Cantidad', color='Tipo', line_shape='spline', markers=True,
                          text='Cantidad', template='plotly_white', title='Escalados vs. Resueltos x Semana')
    fig_compare.update_layout(
        yaxis_title=None,
        legend_title=None,
        font_family="Roboto",
        font_size=12,
        title={'font': {'size': 16}}
    )
    fig_compare.update_traces(textposition='top center')

    # Crear grafico de días transcurridos de cierre
    days_elapsed = db.get_average_days_elapsed(regional)
    days_elapsed['average_days_elapsed'] = round(
        days_elapsed['average_days_elapsed'], 1)
    fig_days_elapsed = px.line(days_elapsed, x='month', y='average_days_elapsed', line_shape='spline', markers=True,
                               text='average_days_elapsed', template='plotly_white',
                               title='Promedio tiempo (días) de cierre de Incidentes')
    fig_days_elapsed.update_layout(
        xaxis_title='Mes',
        yaxis_title='Días',
        legend_title=None,
        font_family="Roboto",
        font_size=12,
        title={'font': {'size': 16}}
    )
    fig_days_elapsed.update_traces(textposition='top center')

    # Average Days Elapsed
    avg_days_elapsed = days_elapsed.sort_values(
        'month', ascending=False).iloc[0]['average_days_elapsed']
    avg_days_elapsed = str(avg_days_elapsed) + ' días'

    return avg_days_elapsed, fig_tip, fig_map, fig_assigned, fig_escalados, fig_resueltos, fig_compare, \
        fig_days_elapsed


@callback(
    Output("download-inc_data", "data"),
    Input("download-icon", "n_clicks"),
    State('assigned-store', 'data'),
    State('regional-select', 'value'),
    prevent_initial_call=True,
)
def download_data(_, df_data, regional):
    df_assigned_inc = pd.DataFrame(df_data)
    if not regional is None:
        df_assigned_inc = df_assigned_inc[df_assigned_inc['grupo_name'] == regional].copy(
        )
    fecha = datetime.now().strftime("%Y-%m-%d")
    return dcc.send_data_frame(df_assigned_inc.to_excel, f"Incidentes_Asignados_{fecha}.xlsx",
                               sheet_name="Incidentes", index=False)
