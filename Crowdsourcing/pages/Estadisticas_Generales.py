import pandas as pd
import plotly.express as px
import streamlit as st
from navigation import make_sidebar_up, make_sidebar_down

import database as db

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
                    padding-top: 2rem;
                }
        </style>
        """, unsafe_allow_html=True)

ambitos = ['Todos', 'Municipal', 'Localidad',
           'Resto de departamento', 'Resto de municipio']


@st.cache_data
def convert_df(df_data):
    return df_data.to_csv(index=False).encode('utf-8')


def show_total_records(df_records):
    st.subheader("Estadísticas Generales País")
    df_records['date'] = pd.to_datetime(
        df_records['date'], format='%Y-%m-%d')
    df_records = df_records.sort_values(by='date')

    total_records = df_records['total_records'].sum()
    st.metric('Total Test', value=total_records)

    # Calculating moving average
    window_size = 5  # Adjust this value for desired moving average window
    df_records['moving_avg'] = df_records['total_records'].rolling(
        window=window_size).mean()
    fig_records = px.bar(df_records, x='date',
                         y='total_records',
                         #  line_shape='spline',
                         template='plotly_white',
                         title='Total Muestras por Día')
    # Adding the moving average line trace with customized color and width
    line_trace = px.line(df_records, x='date',
                         y='moving_avg', line_shape='spline')
    # Customize color and width
    line_trace.update_traces(line=dict(color='red', width=2))
    fig_records.add_trace(line_trace.data[0])
    st.plotly_chart(fig_records, use_container_width=True)

    # Extract month and year
    df_records['month'] = df_records['date'].dt.strftime('%Y-%m')
    monthly_counts = df_records.groupby(
        'month')['total_records'].sum().reset_index()
    fig_monthly_counts = px.bar(monthly_counts,
                                x='month',
                                y='total_records',
                                text_auto=True,
                                template='plotly_white',
                                title='Total Muestras por Mes',
                                labels={'month': 'Month', 'total_records': 'Total Count'})
    # Set x-axis type to 'category')
    fig_monthly_counts.update_xaxes(type='category')
    fig_monthly_counts.update_traces(texttemplate="%{y:.3s}")
    st.plotly_chart(fig_monthly_counts, use_container_width=True)

    df_speed_avg = pd.melt(df_records, id_vars=['date'], value_vars=[
        'avg_downloadspeed', 'avg_uploadspeed'], var_name='Metric', value_name='Avg_Speed')
    fig_speed_avg = px.line(df_speed_avg,
                            x='date',
                            y='Avg_Speed',
                            color='Metric',
                            render_mode='svg',
                            line_shape='spline',
                            template='plotly_white',
                            title='Promedio Velocidad DL-UL')
    st.plotly_chart(fig_speed_avg, use_container_width=True)

    df_metrics_avg = pd.melt(df_records, id_vars=['date'], value_vars=[
        'avg_ping', 'avg_jitter'], var_name='Metric', value_name='Avg_time(ms)')
    fig_metrics_avg = px.line(df_metrics_avg,
                              x='date',
                              y='Avg_time(ms)',
                              color='Metric',
                              render_mode='svg',
                              line_shape='spline',
                              template='plotly_white',
                              title='Promedio Ping-Jitter')
    st.plotly_chart(fig_metrics_avg, use_container_width=True)


def show_ambit_records(df_records):
    st.subheader("Hisotrico KPIs")
    st.markdown(
        'Promedio diario de cada KPI para todos los test realizados por ámbito, sin agrupación alguna.')
    df_speed_avg = pd.melt(df_records, id_vars=['date'], value_vars=[
        'avg_downloadspeed', 'avg_uploadspeed'], var_name='Metric', value_name='Avg_Speed')
    fig_speed_avg = px.line(df_speed_avg,
                            x='date',
                            y='Avg_Speed',
                            color='Metric',
                            render_mode='svg',
                            line_shape='spline',
                            template='plotly_white',
                            title='Promedio Velocidad DL-UL')
    st.plotly_chart(fig_speed_avg, use_container_width=True)

    df_metrics_avg = pd.melt(df_records, id_vars=['date'], value_vars=[
        'avg_ping', 'avg_jitter'], var_name='Metric', value_name='Avg_time(ms)')
    fig_metrics_avg = px.line(df_metrics_avg,
                              x='date',
                              y='Avg_time(ms)',
                              color='Metric',
                              render_mode='svg',
                              line_shape='spline',
                              template='plotly_white',
                              title='Promedio Ping-Jitter')
    st.plotly_chart(fig_metrics_avg, use_container_width=True)
    fig_pl_avg = px.line(df_records,
                         x='date',
                         y='avg_packetloss',
                         render_mode='svg',
                         line_shape='spline',
                         template='plotly_white',
                         title='Promedio Packet Loss')
    st.plotly_chart(fig_pl_avg, use_container_width=True)
    csv = convert_df(df_records)
    st.download_button("Descargar datos", csv,
                       "data_ambito.csv", "text/csv", key='download-csv', on_click=click_button)


def click_button():
    st.session_state.clicked = True


if 'clicked' not in st.session_state:
    df = db.get_summary()
    show_total_records(df)
    st.session_state.clicked = False

selected_filters = []

ambito_filter = st.sidebar.selectbox('Ambito', ambitos)
selected_filters.append(ambito_filter)
if ambito_filter == 'Municipal':
    df_mpio = db.get_ambit_filter_list('medux', ambito_filter)
    df_mpio['new_mpio'] = df_mpio['municipio'] + ' - ' + df_mpio['dpto_name']
    mpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_mpio.new_mpio.unique()))
    selected_filters.append(mpio_filter)
elif ambito_filter == 'Localidad':
    df_locd = db.get_ambit_filter_list('medux', ambito_filter)
    mpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_locd.municipio.unique()))
    locd_filter = st.sidebar.selectbox('Localidad', list(
        df_locd[df_locd.municipio == mpio_filter].localidad.unique()))
    selected_filters.append(mpio_filter)
    selected_filters.append(locd_filter)
elif ambito_filter == 'Resto de departamento':
    df_rdpto = db.get_ambit_filter_list('medux', ambito_filter)
    depto_filter = st.sidebar.selectbox(
        'Departamento', list(df_rdpto.departamento.unique()))
    selected_filters.append(depto_filter)
elif ambito_filter == 'Resto de municipio':
    df_rmpio = db.get_ambit_filter_list('medux', ambito_filter)
    rmpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_rmpio.municipio.unique()))
    selected_filters.append(rmpio_filter)
elif ambito_filter == 'Zona satelital':
    df_satel = db.get_ambit_filter_list('medux', ambito_filter)
    satel_filter = st.sidebar.selectbox(
        'Departamento', list(df_satel.municipio.unique()))
    selected_filters.append(satel_filter)

st.sidebar.button('Filtrar', on_click=click_button)

make_sidebar_down()

if st.session_state.clicked:
    if ambito_filter == 'Todos':
        df = db.get_summary()
        show_total_records(df)
    elif ambito_filter == 'Municipal':
        df = db.get_ambit_summary_medux(ambito_filter, mpio_filter)
        show_ambit_records(df)
    elif ambito_filter == 'Localidad':
        df = db.get_ambit_summary_medux(
            ambito_filter, locd_filter.split(' - ')[1])
        show_ambit_records(df)
    elif ambito_filter == 'Resto de departamento':
        df = db.get_ambit_summary_medux(ambito_filter, depto_filter)
        show_ambit_records(df)
    elif ambito_filter == 'Resto de municipio':
        df = db.get_ambit_summary_medux(ambito_filter, rmpio_filter)
        show_ambit_records(df)
    st.session_state.clicked = False
