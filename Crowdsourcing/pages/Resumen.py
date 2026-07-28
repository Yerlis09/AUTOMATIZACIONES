from io import BytesIO
import streamlit as st
import pandas as pd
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
                    padding-top: 2rem;
                }
        </style>
        """, unsafe_allow_html=True)

st.subheader('Cumplimiento Regulatorio')

ambitos = ['Municipal', 'Localidad',
           'Resto de departamento', 'Resto de municipio']

month_names = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
               "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


# Function to apply cell styles based on the given thresholds# Define the conditions for filtering
THRESHOLD_RISK = 0.2  # Percentage for the risk threshold
DL_THRESHOLD = 5
UL_THRESHOLD = 2.6
JT_THRESHOLD = 50
PG_THRESHOLD = 100
PL_THRESHOLD = 5


# Function to apply cell styles based on the given thresholds
def color_cells(val):
    if val.name == 'Avg Ping':
        return ['color: red' if v > PG_THRESHOLD
                else 'color: orange' if PG_THRESHOLD * (1 - THRESHOLD_RISK) < v < PG_THRESHOLD
                else '' for v in val]
    if val.name == 'Avg Jitter':
        return ['color: red' if v > JT_THRESHOLD
                else 'color: orange' if JT_THRESHOLD * (1 - THRESHOLD_RISK) < v < JT_THRESHOLD
                else '' for v in val]
    if val.name == 'Avg Download':
        return ['color: red' if v < DL_THRESHOLD
                else 'color: orange' if DL_THRESHOLD < v < DL_THRESHOLD * (1 + THRESHOLD_RISK)
                else '' for v in val]
    if val.name == 'Avg Upload':
        return ['color: red' if v < UL_THRESHOLD
                else 'color: orange' if UL_THRESHOLD < v < UL_THRESHOLD * (1 + THRESHOLD_RISK)
                else '' for v in val]
    if val.name == 'Avg PacketLoss':
        return ['color: red' if v > PL_THRESHOLD
                else 'color: orange' if PL_THRESHOLD * (1 - THRESHOLD_RISK) < v < PL_THRESHOLD
                else '' for v in val]
    return [''] * len(val)


# Define the conditions for filtering
THRESHOLD_RISK = 0.2  # Percentage of non-compliance
DL_THRESHOLD = 5
UL_THRESHOLD = 2.6
JT_THRESHOLD = 50
PG_THRESHOLD = 100
PL_THRESHOLD = 5


def ambits_at_risk_and_non_compliance(df):
    mask = (
        (df['Avg Ping'] > PG_THRESHOLD * (1 - THRESHOLD_RISK)) |
        (df['Avg Jitter'] > JT_THRESHOLD * (1 - THRESHOLD_RISK)) |
        (df['Avg Download'] < DL_THRESHOLD * (1 + THRESHOLD_RISK)) |
        (df['Avg Upload'] < UL_THRESHOLD * (1 + THRESHOLD_RISK)) |
        (df['Avg PacketLoss'] > PL_THRESHOLD * (1 - THRESHOLD_RISK))
    )
    return df[mask]


if "p3_filter_query" not in st.session_state:
    sorted_months = db.get_months('medux_x')
    if 'p3_months' not in st.session_state:
        st.session_state.p3_months = sorted_months
    st.session_state.p3_filter_query = True

p3_month_filter = st.sidebar.selectbox(
    'Seleccione Mes', st.session_state.p3_months)

make_sidebar_down()

month = p3_month_filter.split('_')[0]
year = p3_month_filter.split('_')[1]
index_ini = st.session_state.p3_months.index(p3_month_filter) + 2
month_ini = month_names.index(
    st.session_state.p3_months[index_ini].split('_')[0]) + 1
year_ini = st.session_state.p3_months[index_ini].split('_')[1]
date_ini = f"{year_ini}-{month_ini}-01"

st.markdown(
    f'Resumen cantidad ámbitos incumpliendo durante el mes de {month} de {year}')

df_summary = db.get_ambit_summary_compliance(date_ini)

df_summary['dpto_mpio_code'] = pd.to_numeric(
    df_summary['dpto_mpio_code'], errors='coerce').astype('Int64')
df_summary['locd_code'] = pd.to_numeric(
    df_summary['locd_code'], errors='coerce').astype('Int64')

df_summary = df_summary.rename(columns={
    'fecha': 'Fecha', 'dpto_code': 'Cod Departamento', 'dpto_name': 'Departamento', 'dpto_mpio_code': 'Cod Municipio',
    'mpio_name': 'Municipio', 'locd_code': 'Cod Localidad', 'locd_name': 'Localidad',
    'quarter_avg_dl': 'Avg Download', 'quarter_avg_ul': 'Avg Upload', 'quarter_avg_pg': 'Avg Ping',
    'quarter_avg_jt': 'Avg Jitter', 'quarter_avg_pl': 'Avg PacketLoss', 'ambito': 'Tipo de Ámbito'})

# Crear tabla resumen de incumplimientos
# Crear columnas de incumplimiento basadas en los umbrales
df_summary_count = df_summary.copy()
df_summary_count['DL_incumple'] = df_summary_count['Avg Download'] < DL_THRESHOLD
df_summary_count['UL_incumple'] = df_summary_count['Avg Upload'] < UL_THRESHOLD
df_summary_count['PG_incumple'] = df_summary_count['Avg Ping'] > PG_THRESHOLD
df_summary_count['JT_incumple'] = df_summary_count['Avg Jitter'] > JT_THRESHOLD
df_summary_count['PL_incumple'] = df_summary_count['Avg PacketLoss'] > PL_THRESHOLD

# Cualquier tipo de incumplimiento
df_summary_count['incumplimiento'] = (
    df_summary_count[['DL_incumple', 'UL_incumple', 'PG_incumple', 'JT_incumple', 'PL_incumple']].sum(axis=1)
)

# Agrupar por tipo de ámbito y calcular las estadísticas requeridas
result = df_summary_count.groupby('Tipo de Ámbito').agg(
    cantidad_total=('Tipo de Ámbito', 'size'),
    cantidad_incumplen=('incumplimiento', 'sum'),
    DL_incumple=('DL_incumple', 'sum'),
    UL_incumple=('UL_incumple', 'sum'),
    PG_incumple=('PG_incumple', 'sum'),
    JT_incumple=('JT_incumple', 'sum'),
    PL_incumple=('PL_incumple', 'sum')
).reset_index()

result = result.rename(columns={'cantidad_total': 'Cantidad Ámbitos', 'cantidad_incumplen': 'Cantidad Incumplimientos',
                                'DL_incumple': 'Incumplimiento Thp DL', 'UL_incumple': 'Incumplimiento Thp UL',
                                'PG_incumple': 'Incumplimiento Ping', 'JT_incumple': 'Incumplimiento Jitter',
                                'PL_incumple': 'Incumplimiento Packetloss'})
st.markdown('**Cantidad de Incumplimientos**')
st.dataframe(result, hide_index=True)
st.markdown('')
st.markdown(
    '**Detalle de ámbitos incumpliendo y en riesgo de incumplimiento regulatorio**')
COLOR_TEXT = '<p style="font-size: 15px;"><span style="color: red;">&#x1f534;&#xfe0e;</span>&ensp;Ámbito incumpliendo \
            &emsp;<span style="color: orange;">&#x1f534;&#xfe0e;</span>&ensp;Ámbito en riesgo de incumplimiento</p>'
st.markdown(COLOR_TEXT, unsafe_allow_html=True)


# Function to filter, style, and display the dataframe
def display_styled_dataframe(df, columns, label):
    df_filtered = ambits_at_risk_and_non_compliance(df[columns])
    if not df_filtered.empty:
        styled_df = df_filtered.style.format(
            precision=2).apply(color_cells, axis=0)

        st.markdown(label)
        if label == 'Municipal':
            st.dataframe(styled_df, hide_index=True, width=900)
        else:
            st.dataframe(styled_df, hide_index=True)


# Define the different scopes and their configurations
scopes = [
    {
        'label': 'Municipal',
        'filter': (df_summary.scope == 'Municipal') & (df_summary.subscope.isnull()),
        'columns': ['Fecha', 'Departamento', 'Municipio', 'Cod Municipio',
                    'Avg Download', 'Avg Upload', 'Avg Ping',
                    'Avg Jitter', 'Avg PacketLoss']
    },
    {
        'label': 'Localidad',
        'filter': (df_summary.scope == 'Municipal') & (df_summary.subscope == 'Localidad'),
        'columns': ['Fecha', 'Departamento', 'Municipio', 'Localidad', 'Cod Localidad',
                    'Avg Download', 'Avg Upload', 'Avg Ping',
                    'Avg Jitter', 'Avg PacketLoss']
    },
    {
        'label': 'Resto de Departamento',
        'filter': (df_summary.scope == 'Resto de departamento') & (df_summary.subscope.isnull()),
        'columns': ['Fecha', 'Departamento', 'Cod Departamento',
                    'Avg Download', 'Avg Upload', 'Avg Ping',
                    'Avg Jitter', 'Avg PacketLoss']
    },
    {
        'label': 'Resto de Municipio',
        'filter': (df_summary.scope == 'Municipal') & (df_summary.subscope == 'Resto de municipio'),
        'columns': ['Fecha', 'Departamento', 'Municipio', 'Cod Municipio',
                    'Avg Download', 'Avg Upload', 'Avg Ping',
                    'Avg Jitter', 'Avg PacketLoss']
    }
]

# Loop through the scopes and display each styled dataframe
for scope in scopes:
    df_scope = df_summary[scope['filter']].copy()
    display_styled_dataframe(df_scope, scope['columns'], scope['label'])


@st.cache_data
def convert_df_to_excel(df_data):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:  # pylint: disable=abstract-class-instantiated
        df_data.to_excel(writer, sheet_name='Sheet1', index=False)
    output.seek(0)  # Rewind the buffer to the beginning
    return output.getvalue()


st.divider()
st.write('Descargar reporte de todos los ámbitos T2.6 👇')
excel_data = convert_df_to_excel(df_summary)
st.download_button("Descargar", excel_data,
                   f"Cumplimiento_regulatorio_{df_summary['Fecha'].max()}.xlsx",
                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                   key='download-summary')
st.markdown('')
st.markdown(':red[**NOTA IMPORTANTE**]: Este reporte no es el mismo T2.6 que Medux genera para el envio al MinTIC, \
            pero es similar, ya que es generado con la información descargada directamente de Medux.')
