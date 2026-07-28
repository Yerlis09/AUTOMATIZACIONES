import streamlit as st
import pandas as pd
import plotly.express as px
from navigation import make_sidebar_up, make_sidebar_down

import database as db   # importamos las funciones de consulta en la BD

st.set_page_config(
    page_title="Crowdsourcing",
    page_icon="🚦",
    layout="wide"
)

st.logo(
    "./assets/Telefónica Blue Positive.png",
    link="https://www.telefonica.co/",
    icon_image="./assets/telefonica-4.svg",
)

if 'authentication_status' not in st.session_state:
    st.switch_page("streamlit_app.py")

make_sidebar_up(st.session_state.authentication_status)

st.markdown("""
        <style>
               .block-container {
                    padding-top: 3rem;
                }
        </style>
        """, unsafe_allow_html=True)

ambitos = ['Municipal', 'Localidad',
           'Resto de departamento', 'Resto de municipio']

month_names = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
               "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


@st.cache_data
def convert_df(df_data):
    return df_data.to_csv(index=False).encode('utf-8')


if "p2_filter_query" not in st.session_state:
    sorted_months = db.get_months('medux_x')
    if 'p2_months' not in st.session_state:
        st.session_state.p2_months = sorted_months

month_filter = st.sidebar.selectbox('Mes', st.session_state.p2_months)
ambito_filter = st.sidebar.selectbox('Ambito', ambitos)
if ambito_filter == 'Municipal':
    df_mpio = db.get_ambit_filter_list('medux_x', ambito_filter)
    df_mpio['new_mpio'] = df_mpio['municipio'] + ' - ' + df_mpio['dpto_name']
    mpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_mpio.new_mpio.unique()))
elif ambito_filter == 'Localidad':
    df_locd = db.get_ambit_filter_list('medux_x', ambito_filter)
    mpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_locd.municipio.unique()))
    locd_filter = st.sidebar.selectbox('Localidad', list(
        df_locd[df_locd.municipio == mpio_filter].localidad.unique()))
elif ambito_filter == 'Resto de departamento':
    df_rdpto = db.get_ambit_filter_list('medux_x', ambito_filter)
    depto_filter = st.sidebar.selectbox(
        'Departamento', list(df_rdpto.departamento.unique()))
elif ambito_filter == 'Resto de municipio':
    df_rmpio = db.get_ambit_filter_list('medux_x', ambito_filter)
    rmpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_rmpio.municipio.unique()))

#########################################################################

if st.sidebar.button('Ver ámbito'):
    index_ini = st.session_state.p2_months.index(month_filter) + 2
    month_ini = month_names.index(
        st.session_state.p2_months[index_ini].split('_')[0]) + 1
    year_ini = st.session_state.p2_months[index_ini].split('_')[1]
    date_ini = f"{year_ini}-{month_ini}-01"
    if ambito_filter == 'Municipal':
        df_quarter = db.get_quarter_summary(
            ambito_filter, mpio_filter, date_ini)
    elif ambito_filter == 'Localidad':
        df_quarter = db.get_quarter_summary(
            ambito_filter, locd_filter.split(' - ')[1], date_ini)
    elif ambito_filter == 'Resto de departamento':
        df_quarter = db.get_quarter_summary(
            ambito_filter, depto_filter, date_ini)
    else:
        df_quarter = db.get_quarter_summary(
            ambito_filter, rmpio_filter, date_ini)

    kpi_columns = ['samples_dl_percentil', 'samples_ul_percentil',
                   'samples_pg_percentil', 'samples_jt_percentil', 'samples_pl_percentil']

    for column in kpi_columns:
        new_column_name = f'{column}_weight'
        df_quarter[new_column_name] = df_quarter[column] / \
            df_quarter[column].sum()

    # Calcular las nuevas columnas multiplicando los valores por sus respectivos pesos
    df_quarter['avg_dl_weighted'] = df_quarter['samples_dl_percentil_weight'] * \
        df_quarter['avg_downloadspeed']
    df_quarter['avg_ul_weighted'] = df_quarter['samples_ul_percentil_weight'] * \
        df_quarter['avg_uploadspeed']
    df_quarter['avg_pg_weighted'] = df_quarter['samples_pg_percentil_weight'] * \
        df_quarter['avg_ping']
    df_quarter['avg_jt_weighted'] = df_quarter['samples_jt_percentil_weight'] * \
        df_quarter['avg_jitter']
    df_quarter['avg_pl_weighted'] = df_quarter['samples_pl_percentil_weight'] * \
        df_quarter['avg_packetloss']

    dl_quarter_value = df_quarter.avg_dl_weighted.sum()
    ul_quarter_value = df_quarter.avg_ul_weighted.sum()
    pg_quarter_value = df_quarter.avg_pg_weighted.sum()
    jt_quarter_value = df_quarter.avg_jt_weighted.sum()
    pl_quarter_value = df_quarter.avg_pl_weighted.sum()

    max_date = df_quarter.date.max()

    st.caption("""Dashboard para seguimiento de cumplimiento regulatorio (base de datos medux: co_v3_speedtestsamplex.
               Pruebas agrupadas por usuario (muestras). Promedio de muestras entre el percentil 5 y 95. Cálculo diario = promedio acumulado mes.""")
    st.divider()
    st.write('##### Cumplimiento Regulatorio Trimestre')

    if df_quarter.shape[0] == 3:
        col6, col7, col8, col9, col10 = st.columns(5, gap='medium')
        with col6:
            st.metric('Avg DLSpeed (Mbps)', value=round(dl_quarter_value, 2))
        with col7:
            st.metric('Avg ULSpeed (Mbps)', value=round(ul_quarter_value, 2))
        with col8:
            st.metric('Avg Ping (ms)', value=round(pg_quarter_value, 2))
        with col9:
            st.metric('Avg Jitter (ms)', value=round(jt_quarter_value, 2))
        with col10:
            st.metric('Avg PacketLoss', value=round(pl_quarter_value, 2))
        st.caption(f'Promedio ponderado por mes hasta el {max_date}')

        #################################################################

        st.divider()
        df_stats = df_quarter[['date', 'avg_downloadspeed', 'avg_uploadspeed',
                               'avg_ping', 'avg_jitter', 'avg_packetloss']].copy()
        df_stats[['pct_change_dl', 'pct_change_ul', 'pct_change_pg', 'pct_change_jt', 'pct_change_pl']] = df_stats[[
            'avg_downloadspeed', 'avg_uploadspeed', 'avg_ping', 'avg_jitter', 'avg_packetloss']].pct_change()
        df_stats[['pct_change_dl', 'pct_change_ul', 'pct_change_pg', 'pct_change_jt', 'pct_change_pl']] = df_stats[[
            'pct_change_dl', 'pct_change_ul', 'pct_change_pg', 'pct_change_jt', 'pct_change_pl']].applymap(lambda x: f"{x:.1%}", na_action='ignore')

        st.write(f'##### Cumplimiento Regulatorio {month_filter}')
        index = df_stats.shape[0]-1
        col1, col2, col3, col4, col5 = st.columns(5, gap='medium')

        if pd.isnull(df_stats.iloc[index][6]):
            with col1:
                st.metric('Avg DLSpeed (Mbps)', value=round(
                    df_stats.iloc[index][1], 2))
            with col2:
                st.metric('Avg ULSpeed (Mbps)', value=round(
                    df_stats.iloc[index][2], 2))
            with col3:
                st.metric('Avg Ping (ms)', value=round(
                    df_stats.iloc[index][3], 2))
            with col4:
                st.metric('Avg Jitter (ms)', value=round(
                    df_stats.iloc[index][4], 2))
            with col5:
                st.metric('Avg PacketLoss', value=round(
                    df_stats.iloc[index][5], 2))
        else:
            df_stats.fillna(0, inplace=True)
            with col1:
                st.metric('Avg DLSpeed (Mbps)', value=round(
                    df_stats.iloc[index][1], 2), delta=df_stats.iloc[index][6])
            with col2:
                st.metric('Avg ULSpeed (Mbps)', value=round(
                    df_stats.iloc[index][2], 2), delta=df_stats.iloc[index][7])
            with col3:
                st.metric('Avg Ping (ms)', value=round(
                    df_stats.iloc[index][3], 2), delta=df_stats.iloc[index][8], delta_color="inverse")
            with col4:
                st.metric('Avg Jitter (ms)', value=round(
                    df_stats.iloc[index][4], 2), delta=df_stats.iloc[index][9], delta_color="inverse")
            with col5:
                st.metric('Avg PacketLoss', value=round(
                    df_stats.iloc[index][5], 2), delta=df_stats.iloc[index][10], delta_color="inverse")
            st.caption('Porcentaje de cambio vs el cierre del mes anterior')

        #################################################################

        st.divider()
        st.write('##### Cumplimiento Mensual Velocidad Carga y Descarga 📈')

        if ambito_filter == 'Municipal':
            df_summary = db.get_ambit_summary(
                ambito_filter, mpio_filter, month_filter)
        elif ambito_filter == 'Localidad':
            df_summary = db.get_ambit_summary(
                ambito_filter, locd_filter.split(' - ')[1], month_filter)
        elif ambito_filter == 'Resto de departamento':
            df_summary = db.get_ambit_summary(
                ambito_filter, depto_filter, month_filter)
        else:
            df_summary = db.get_ambit_summary(
                ambito_filter, rmpio_filter, month_filter)

        df_summary.avg_downloadspeed = df_summary.avg_downloadspeed.round(2)
        df_summary.avg_uploadspeed = df_summary.avg_uploadspeed.round(2)
        df_summary_speed = pd.melt(df_summary, id_vars=['date'], value_vars=[
            'avg_downloadspeed', 'avg_uploadspeed'], var_name='Metric', value_name='Avg_Speed')

        fig_dl_avg_day = px.line(df_summary_speed, x="date",
                                 y="Avg_Speed",
                                 color='Metric',
                                 text="Avg_Speed",
                                 template='plotly_white')
        fig_dl_avg_day.update_traces(textposition="top right")
        fig_dl_avg_day.add_shape(type="rect",
                                 line=dict(color="green", width=2, dash="dot"),
                                 xref="x domain",
                                 x0=5, x1=0, y0=5, y1=5)
        st.plotly_chart(fig_dl_avg_day, use_container_width=True)

        #########################################################################

        st.write('#### Ping y Jitter 📈')

        df_summary.avg_ping = df_summary.avg_ping.round(2)
        df_summary.avg_jitter = df_summary.avg_jitter.round(2)
        df_summary_pj = pd.melt(df_summary, id_vars=['date'], value_vars=[
                                'avg_ping', 'avg_jitter'], var_name='Metric', value_name='Avg_Time')

        fig_pj_avg_day = px.line(df_summary_pj, x="date",
                                 y="Avg_Time",
                                 color='Metric',
                                 text="Avg_Time",
                                 template='plotly_white')
        fig_pj_avg_day.update_traces(textposition="top right")
        fig_pj_avg_day.add_shape(type="rect",
                                 line=dict(color="green", width=2, dash="dot"),
                                 xref="x domain",
                                 x0=100, x1=0, y0=100, y1=100)
        st.plotly_chart(fig_pj_avg_day, use_container_width=True)

        #########################################################################

        st.write('#### PacketLoss 📈')

        df_summary.avg_packetloss = df_summary.avg_packetloss.round(2)
        fig_pl_avg_day = px.line(df_summary, x="date",
                                 y="avg_packetloss",
                                 text="avg_packetloss",
                                 template='plotly_white')
        fig_pl_avg_day.update_traces(textposition="top right")
        st.plotly_chart(fig_pl_avg_day, use_container_width=True)

        #################################################################

        common_columns = ['samples_dl', 'samples_dl_percentil', 'avg_downloadspeed', 'samples_ul',
                          'samples_ul_percentil', 'avg_uploadspeed', 'samples_pg', 'samples_pg_percentil',
                          'avg_ping', 'samples_jt', 'samples_jt_percentil', 'avg_jitter', 'samples_pl',
                          'samples_pl_percentil', 'avg_packetloss']
        cols_filter_mpio_rmpio = ['date', 'dpto_name', 'mpio_name']
        cols_filter_locd = ['date', 'dpto_name', 'mpio_name', 'locd_name']
        cols_filter_rdpto = ['date', 'dpto_name', 'dpto_code']
        cols_round = ['avg_downloadspeed', 'avg_uploadspeed',
                      'avg_ping', 'avg_jitter', 'avg_packetloss']

        if ambito_filter == 'Municipal' or ambito_filter == 'Resto de municipio':
            df_table = df_quarter[cols_filter_mpio_rmpio +
                                  common_columns].copy()
            df_table = df_table.rename(
                columns={'date': 'Fecha', 'dpto_name': 'Departamento', 'mpio_name': 'Municipio'})
        elif ambito_filter == 'Localidad':
            df_table = df_quarter[cols_filter_locd + common_columns].copy()
            df_table = df_table.rename(columns={
                'date': 'Fecha', 'dpto_name': 'Departamento', 'mpio_name': 'Municipio', 'locd_name': 'Localidad'})
        elif ambito_filter == 'Resto de departamento':
            df_table = df_quarter[cols_filter_rdpto + common_columns].copy()
            df_table = df_table.rename(columns={
                'date': 'Fecha', 'dpto_name': 'Departamento', 'dpto_code': 'Cod. Departamento'})

        df_table[cols_round] = df_table[cols_round].round(3)
        df_table = df_table.rename(columns={'samples_dl': 'Cant. muestras DL mes',
                                            'samples_dl_percentil': 'Cant. muestras DL percentil',
                                            'avg_downloadspeed': 'Promedio Vel. DL',
                                            'samples_ul': 'Cant. muestras UL mes',
                                            'samples_ul_percentil': 'Cant. muestras UL percentil',
                                            'avg_uploadspeed': 'Promedio Vel. UL',
                                            'samples_pg': 'Cant. muestras Ping mes',
                                            'samples_pg_percentil': 'Cant. muestras Ping Percentil',
                                            'avg_ping': 'Promedio Ping',
                                            'samples_jt': 'Cant. muestras Jitter mes',
                                            'samples_jt_percentil': 'Cant. muestras Jitter Percentil',
                                            'avg_jitter': 'Promedio Jitter',
                                            'samples_pl': 'Cant. muestras PacketLoss mes',
                                            'samples_pl_percentil': 'Cant. muestras PacketLoss Percentil',
                                            'avg_packetloss': 'Promedio PacketLoss'})

        st.dataframe(df_table, hide_index=True)
    else:
        st.write('No hay datos para mostrar')

make_sidebar_down()
