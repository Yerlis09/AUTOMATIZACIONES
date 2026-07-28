from io import BytesIO
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from navigation import make_sidebar_up, make_sidebar_down

import config as cfg
from utils.decrypt import decrypt
import database as db   



pd.set_option("styler.render.max_elements", 2000000) 
st.set_page_config(
    page_title="Crowdsourcing",
    page_icon="🚦",
    layout="wide"
)
def get_mapper():
    df_mapper = db.get_mapper()
    return df_mapper
#st.dataframe(get_mapper())

st.subheader('Seguimiento Ámbito')

wait_message = "Extraer información de todos los sectores puede tomar unos segundos. Por favor, espera..."
kpis = ["Thp Download", "Thp Upload", "Ping", "Jitter", "Packetloss"]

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

ambitos = ['Todos', 'Municipal', 'Localidad',
           'Resto de departamento', 'Resto de municipio']
           
px.set_mapbox_access_token(decrypt(st.secrets.other_secrets.MAPBOX_TOKEN))

@st.cache_data
def convert_df(df_data):
    return df_data.to_csv(index=False).encode('utf-8')


def classify(row):
    if row['scope'] == 'Resto de departamento' and row['subscope'] is None:
        return 'Resto de departamento'
    if row['scope'] == 'Municipal' and row['subscope'] is None:
        return 'Municipio'
    if row['scope'] == 'Municipal' and row['subscope'] == 'Resto de municipio':
        return 'Resto de municipio'
    if row['scope'] == 'Municipal' and row['subscope'] == 'Localidad':
        return 'Localidad'
    return np.nan


def convert_df_to_excel(df_data):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:  # pylint: disable=abstract-class-instantiated
        df_data.to_excel(writer, sheet_name='Sheet1', index=False)
    output.seek(0)  # Rewind the buffer to the beginning
    return output.getvalue()


def get_records(table, ambit, ambit_filter, type):
    if type == "summary":
        df_records = db.get_records(table)
        month_filter_index = st.session_state.months.index(month_filter)
        if month_filter == 'Mayo_2023':
            df_past_months = pd.DataFrame()
            return df_records, df_past_months
        elif month_filter == 'Junio_2023':
            months = [st.session_state.months[month_filter_index+1]]
        else:
            months = [st.session_state.months[month_filter_index+2],
                    st.session_state.months[month_filter_index+1]]
        for i, month in enumerate(months):
            month_parts = month.split('_')
            months[i] = month_parts[0].lower() + '_' + month_parts[1]
        df_past_months = db.get_past_month_records(table)
        return df_records, df_past_months
    if type == "ambit":
        df_records = db.get_records_by_ambit(table, ambit, ambit_filter)
        month_filter_index = st.session_state.months.index(month_filter)
        if month_filter == 'Mayo_2023':
            df_past_months = pd.DataFrame()
            return df_records, df_past_months
        elif month_filter == 'Junio_2023':
            months = [st.session_state.months[month_filter_index+1]]
        else:
            months = [st.session_state.months[month_filter_index+2],
                    st.session_state.months[month_filter_index+1]]
        for i, month in enumerate(months):
            month_parts = month.split('_')
            months[i] = month_parts[0].lower() + '_' + month_parts[1]
        df_past_months = db.get_past_month_records_by_ambit(months, ambit, ambit_filter)
        return df_records, df_past_months


def classifier(row):
    if row["downloadspeed"] < 5:
        return "< a 5 Mbps"
    return ">= 5 Mbps"


def color_cells(df):
    styles = pd.DataFrame('', index=df.index, columns=df.columns)
    mask = pd.Series(False, index=df.index)    

    column = df.columns[-1]
    mid_mask = df[column] >= 25            
    high_mask = df[column] >= 50
    styles.loc[mid_mask, column] = 'color: orange; font-weight: bold'
    styles.loc[high_mask, column] = 'color: red; font-weight: bold'
    mask |= high_mask | mid_mask

    filtered_styles = styles.loc[mask].copy()

    styled_df = df.style.apply(lambda x: filtered_styles.reindex_like(df), axis=None)
    styled_df = styled_df.format({'Porcentaje respecto al ámbito': '{:.3f}'})  

    return styled_df


def display_styled_dataframe(df_input, columns, label, kpi):
    if columns:
        df_input = df_input.copy()
        df_input = df_input[columns]
        #df_input['pct_download'] = (df_input['Muestras incumpliendo Thp Download'] / df_input['Cantidad de muestras']) * 100
        #df_input['pct_upload'] = (df_input['Muestras incumpliendo Thp Upload'] / df_input['Cantidad de muestras']) * 100
        #df_input['pct_ping'] = (df_input['Muestras incumpliendo Ping'] / df_input['Cantidad de muestras']) * 100
        #df_input['pct_jitter'] = (df_input['Muestras incumpliendo Jitter'] / df_input['Cantidad de muestras']) * 100
        #df_input['pct_packetloss'] = (df_input['Muestras incumpliendo Packetloss'] / df_input['Cantidad de muestras']) * 100
        if kpi == "Thp Download":
            df_input = df_input.sort_values(by='Porcentaje Incump. Thp Download', ascending=False).copy()
            df_input = df_input.drop(columns=["Muestras incumpliendo Thp Upload", 
                                            'Porcentaje Incump. Thp Upload',
                                            "Muestras incumpliendo Ping",
                                            'Porcentaje Incump. Ping', 
                                            "Muestras incumpliendo Jitter", 
                                            'Porcentaje Incump. Jitter',
                                            "Muestras incumpliendo Packetloss",
                                            'Porcentaje Incump. Packetloss'], errors='ignore')
            df_input = df_input.rename(columns={'Porcentaje Incump. Thp Download': 'Porcentaje respecto al ámbito',
                                                "Muestras incumpliendo Thp Download": "Muestras incumpliendo"})
            df_input['Porcentaje respecto al ámbito'] = df_input['Porcentaje respecto al ámbito'].round(3)
        elif kpi == "Thp Upload":
            df_input = df_input.sort_values(by='Porcentaje Incump. Thp Upload', ascending=False).copy()
            df_input = df_input.drop(columns=["Muestras incumpliendo Thp Download", 
                                            'Porcentaje Incump. Thp Download',
                                            "Muestras incumpliendo Ping",
                                            'Porcentaje Incump. Ping', 
                                            "Muestras incumpliendo Jitter", 
                                            'Porcentaje Incump. Jitter',
                                            "Muestras incumpliendo Packetloss",
                                            'Porcentaje Incump. Packetloss'], errors='ignore')
            df_input = df_input.rename(columns={'Porcentaje Incump. Thp Upload': 'Porcentaje respecto al ámbito',
                                                "Muestras incumpliendo Thp Upload": "Muestras incumpliendo"})
            df_input['Porcentaje respecto al ámbito'] = df_input['Porcentaje respecto al ámbito'].round(3)                                            
        elif kpi == "Ping":
            df_input = df_input.sort_values(by='Porcentaje Incump. Ping', ascending=False).copy()
            df_input = df_input.drop(columns=["Muestras incumpliendo Thp Download", 
                                            'Porcentaje Incump. Thp Download',
                                            "Muestras incumpliendo Thp Upload", 
                                            'Porcentaje Incump. Thp Upload',
                                            "Muestras incumpliendo Jitter", 
                                            'Porcentaje Incump. Jitter',
                                            "Muestras incumpliendo Packetloss",
                                            'Porcentaje Incump. Packetloss'], errors='ignore')
            df_input = df_input.rename(columns={'Porcentaje Incump. Ping': 'Porcentaje respecto al ámbito',
                                                "Muestras incumpliendo Ping": "Muestras incumpliendo"})
            df_input['Porcentaje respecto al ámbito'] = df_input['Porcentaje respecto al ámbito'].round(3)
        elif kpi == "Jitter":
            df_input = df_input.sort_values(by='Porcentaje Incump. Jitter', ascending=False).copy()
            df_input = df_input.drop(columns=["Muestras incumpliendo Thp Download", 
                                            'Porcentaje Incump. Thp Download',
                                            "Muestras incumpliendo Thp Upload", 
                                            'Porcentaje Incump. Thp Upload',
                                            "Muestras incumpliendo Ping",
                                            'Porcentaje Incump. Ping', 
                                            "Muestras incumpliendo Packetloss",
                                            'Porcentaje Incump. Packetloss'], errors='ignore')
            df_input = df_input.rename(columns={'Porcentaje Incump. Jitter': 'Porcentaje respecto al ámbito',
                                                "Muestras incumpliendo Jitter": "Muestras incumpliendo"})
            df_input['Porcentaje respecto al ámbito'] = df_input['Porcentaje respecto al ámbito'].round(3)                                                
        elif kpi == "Packetloss":
            df_input = df_input.sort_values(by='Porcentaje Incump. Packetloss', ascending=False).copy()
            df_input = df_input.drop(columns=["Muestras incumpliendo Thp Download", 
                                            'Porcentaje Incump. Thp Download',
                                            "Muestras incumpliendo Thp Upload", 
                                            'Porcentaje Incump. Thp Upload',
                                            "Muestras incumpliendo Ping",
                                            'Porcentaje Incump. Ping', 
                                            "Muestras incumpliendo Jitter", 
                                            'Porcentaje Incump. Jitter'], errors='ignore')
            df_input = df_input.rename(columns={'Porcentaje Incump. Packetloss': 'Porcentaje respecto al ámbito',
                                                "Muestras incumpliendo Packetloss": "Muestras incumpliendo"})
            df_input['Porcentaje respecto al ámbito'] = df_input['Porcentaje respecto al ámbito'].round(3)
  
        styled_df = color_cells(df_input)
        st.markdown("**" + label + "**")
        st.dataframe(styled_df, hide_index=True, use_container_width=True)


def click_button():
    st.session_state.clicked = True


def process_filtered_data_ambit(df_filtered, df_past, month_filter):
    st.caption('Seguimiento de la data cruda de medux (base de datos medux: co_v3_speedtest). Esta información representa el total de pruebas que los terminales realizan con la aplicación de Mi Movistar, sin agrupación alguna.')
    st.divider()
    st.write(f'Estadísticas Total Pruebas ({month_filter})')

    #st.dataframe(df_filtered)

    df_actual_month = df_filtered[['date', 'downloadspeed', 'uploadspeed', 'ping', 'jitter', 'packetloss']].copy()
    if not df_actual_month.empty:
        if not df_past.empty:
            df_previous_month = df_past[['date', 'downloadspeed', 'uploadspeed', 'ping', 'jitter', 'packetloss']].copy()
            df_stats = pd.concat([df_actual_month, df_previous_month], ignore_index=True)
        else:
            df_stats = df_actual_month

        df_stats['year'] = df_stats.date.dt.year
        df_stats['month'] = df_stats.date.dt.month

        df_stats = df_stats.groupby([df_stats.year, df_stats.month])[
            ['downloadspeed', 'uploadspeed', 'ping', 'jitter', 'packetloss']].mean().reset_index()
        df_stats = df_stats.sort_values(by=['year', 'month']).reset_index(drop=True)

        df_stats[['pct_change_dl', 'pct_change_ul', 'pct_change_pg', 'pct_change_jt', 'pct_change_pl']] = df_stats[['downloadspeed', 'uploadspeed', 'ping', 'jitter', 'packetloss']].pct_change()
        df_stats[['pct_change_dl', 'pct_change_ul', 'pct_change_pg', 'pct_change_jt', 'pct_change_pl']] = df_stats[[
            'pct_change_dl', 'pct_change_ul', 'pct_change_pg', 'pct_change_jt', 'pct_change_pl']].applymap(lambda x: f"{x:.1%}", na_action='ignore')

        index = df_stats.shape[0]-1
        col1, col2, col3, col4, col5, col6 = st.columns(6, gap='medium')

        if pd.isnull(df_stats.iloc[index][7]):
            with col1:
                st.metric('Total Test', value=df_actual_month.shape[0])
            with col2:
                st.metric('Avg DLSpeed (Mbps)', value=round(df_stats.loc[index]['downloadspeed'], 2))
            with col3:
                st.metric('Avg ULSpeed (Mbps)', value=round(df_stats.loc[index]['uploadspeed'], 2))
            with col4:
                st.metric('Avg Ping (ms)', value=round(df_stats.loc[index]['ping'], 2))
            with col5:
                st.metric('Avg Jitter (ms)', value=round(df_stats.loc[index]['jitter'], 2))
            with col6:
                st.metric('Avg PacketLoss (%)', value=round(df_stats.loc[index]['packetloss'], 2))
        else:
            with col1:
                st.metric('Total Test', value=df_actual_month.shape[0])
            with col2:
                st.metric('Avg DLSpeed (Mbps)', value=round(df_stats.loc[index]['downloadspeed'], 2), delta=df_stats.loc[index]['pct_change_dl'])
            with col3:
                st.metric('Avg ULSpeed (Mbps)', value=round(df_stats.loc[index]['uploadspeed'], 2), delta=df_stats.loc[index]['pct_change_ul'])
            with col4:
                st.metric('Avg Ping (ms)', value=round(df_stats.loc[index]['ping'], 2), delta=df_stats.loc[index]['pct_change_pg'], delta_color="inverse")
            with col5:
                st.metric('Avg Jitter (ms)', value=round(df_stats.loc[index]['jitter'], 2), delta=df_stats.loc[index]['pct_change_jt'], delta_color="inverse")
            with col6:
                st.metric('Avg PacketLoss (%)', value=round(df_stats.loc[index]['packetloss'], 2), delta=df_stats.loc[index]['pct_change_pl'], delta_color="inverse")
            st.caption('Porcentaje de cambio vs el mes anterior')

        st.divider()
        st.write('##### Velocidad Carga y Descarga (Trimestre) 📈')

        df_quarter = pd.concat([df_filtered, df_past])
        df_dl_avg = df_quarter.resample('1D', on='date')[['downloadspeed', 'uploadspeed']].mean().reset_index()
        df_dl_avg.downloadspeed = df_dl_avg.downloadspeed.round(1)
        df_dl_avg.uploadspeed = df_dl_avg.uploadspeed.round(1)
        df_dl_avg = pd.melt(df_dl_avg, id_vars=['date'], value_vars=['downloadspeed', 'uploadspeed'], var_name='Metric', value_name='Avg_Speed')

        fig_dl_avg_day = px.line(df_dl_avg, x="date", y="Avg_Speed", color='Metric', template='plotly_white')
        fig_dl_avg_day.update_traces(textposition="top right")
        st.plotly_chart(fig_dl_avg_day, use_container_width=True)

        st.write('##### Ping y Jitter (Trimestre) 📈')

        df_pj_avg = df_quarter.resample('1D', on='date')[['ping', 'jitter']].mean().reset_index()
        df_pj_avg.ping = df_pj_avg.ping.round(2)
        df_pj_avg.jitter = df_pj_avg.jitter.round(2)
        df_pj_avg = pd.melt(df_pj_avg, id_vars=['date'], value_vars=['ping', 'jitter'], var_name='Metric', value_name='Avg_Time')

        fig_pj_avg_day = px.line(df_pj_avg, x="date", y="Avg_Time", color='Metric', template='plotly_white')
        fig_pj_avg_day.update_traces(textposition="top right")
        st.plotly_chart(fig_pj_avg_day, use_container_width=True)

        st.write('##### PacketLoss (Trimestre) 📈')

        df_pl_avg = df_quarter.resample('1D', on='date')[['packetloss']].mean().reset_index()
        df_pl_avg.packetloss = df_pl_avg.packetloss.round(2)

        fig_pl_avg_day = px.line(df_pl_avg, x="date", y="packetloss", template='plotly_white')
        fig_pl_avg_day.update_traces(textposition="top right")
        st.plotly_chart(fig_pl_avg_day, use_container_width=True)


        st.divider()
        st.write('##### Distribución de Pruebas DL')

        col6, col7 = st.columns(2, gap='large')

        df_test = df_filtered[['latitude', 'ltesectorid',
                            'lteenbid', 'downloadspeed']].copy()
        df_test = df_test.dropna(subset=['downloadspeed'])

        with col6:
            df_test["Clasificación"] = df_test.apply(classifier, axis=1)
            df_classi = df_test.groupby(['Clasificación'])[
                'Clasificación'].count().reset_index(name='Cantidad')
            fig_class = px.pie(df_classi, values='Cantidad',
                            names='Clasificación', hole=.4)
            fig_class.update_traces(textinfo='percent+label')
            st.plotly_chart(fig_class, use_container_width=True)

        with col7:
            st.write('Sitios y Sectores con pruebas por debajo de 5 Mbps (DL) ⚠️')
            chk_sector = st.checkbox('Sector')
            if  chk_sector:
                df_test = df_test.groupby(['lteenbid', 'ltesectorid']).agg(
                    records_under_5=pd.NamedAgg(
                        column='downloadspeed', aggfunc=lambda x: (x < 5).sum()),
                    total_record=pd.NamedAgg(
                        column='downloadspeed', aggfunc='size'),
                    Avg_downloadspeed=pd.NamedAgg(column='downloadspeed', aggfunc='mean')).reset_index()
                # Renaming columns for clarity
                df_test.columns = ['LTE eNB', 'Sector',
                                'Pruebas < 5 Mbps', 'Total Pruebas', 'Avg DL dSpeed']
            else:
                df_test = df_test.groupby('lteenbid').agg(
                    records_under_5=pd.NamedAgg(
                        column='downloadspeed', aggfunc=lambda x: (x < 5).sum()),
                    total_record=pd.NamedAgg(
                        column='downloadspeed', aggfunc='size'),
                    Avg_downloadspeed=pd.NamedAgg(column='downloadspeed', aggfunc='mean')).reset_index()
                # Renaming columns for clarity
                df_test.columns = ['LTE eNB', 'Pruebas < 5 Mbps',
                                'Total Pruebas', 'Avg DL dSpeed']
            df_test = df_test.sort_values(
                by=['Pruebas < 5 Mbps'], ascending=False)
            df_test['Avg DL dSpeed'] = df_test['Avg DL dSpeed'].round(2)
            st.dataframe(df_test,
                        column_config={"LTE eNB": st.column_config.NumberColumn(
                            help="eNB ID", format="%i")},
                        hide_index=True)


def process_filtered_data_summary(df_filtered):
    df_filtered_copy = df_filtered.copy()

    numeric_cols = ['dpto_code', 'dpto_mpio_code', 'locd_code']
    text_cols = ['dpto_name', 'mpio_name', 'locd_name', 'scope', 'subscope']
    df_filtered_copy[numeric_cols] = df_filtered_copy[numeric_cols].fillna(-1)
    df_filtered_copy[text_cols] = df_filtered_copy[text_cols].fillna('Z_SIN_DATO')

    #grouped = df_filtered_copy.groupby(
    #    ['dpto_code', 'dpto_name', 'dpto_mpio_code', 'mpio_name', 'locd_code', 'locd_name']
    #).agg(
    #    scope=('scope','first'),
    #    subscope=('subscope','first'),
    #    sample_count=('sample_count', 'sum'),
    #    low_download_count=('low_download_count', 'sum'),
    #    low_upload_count=('low_upload_count', 'sum'),
    #    high_ping_count=('high_ping_count', 'sum'),
    #   high_jitter_count=('high_jitter_count', 'sum'),
    #    high_packetloss_count=('high_packetloss_count', 'sum'),
    #).reset_index()

    result = df_filtered_copy.rename(columns={'dpto_code': 'Código Departamento', 'dpto_name': 'Departamento',
                                    'dpto_mpio_code': 'Código Municipio', 'mpio_name': 'Municipio', 
                                    'locd_code': 'Código Localidad','locd_name': 'Localidad',
                                    'scope': 'Scope', 'subscope': 'Subscope',
                                    'lteenbid': 'Estación', 'emplazamiento': 'Código S', 'responsable_tx': 'Responsable Tx', 'cellid': 'Celda',
                                    'sample_count': 'Cantidad de muestras',
                                    'total_samples_per_ambit': 'Total por ámbito', 
                                    'pct_low_download_vs_ambit': 'Porcentaje Incump. Thp Download',
                                    'pct_low_upload_vs_ambit': 'Porcentaje Incump. Thp Upload',
                                    'pct_high_ping_vs_ambit': 'Porcentaje Incump. Ping',
                                    'pct_high_jitter_vs_ambit': 'Porcentaje Incump. Jitter',
                                    'pct_high_packetloss_vs_ambit': 'Porcentaje Incump. Packetloss',
                                    'low_download_count': 'Muestras incumpliendo Thp Download',
                                    'low_upload_count': 'Muestras incumpliendo Thp Upload',
                                    'high_ping_count': 'Muestras incumpliendo Ping',
                                    'high_jitter_count': 'Muestras incumpliendo Jitter',
                                    'high_packetloss_count': 'Muestras incumpliendo Packetloss'})

    my_columns  = ['Código Departamento', 'Departamento', 'Código Municipio', 'Municipio', 'Código Localidad', 'Localidad',
                   'Scope', 'Subscope', 'Estación', 'Código S', 'Responsable Tx', 'Celda', 'Cantidad de muestras', 'Total por ámbito', 
                   'Muestras incumpliendo Thp Download', 'Porcentaje Incump. Thp Download',    
                   'Muestras incumpliendo Thp Upload', 'Porcentaje Incump. Thp Upload',  
                   'Muestras incumpliendo Ping', 'Porcentaje Incump. Ping',
                   'Muestras incumpliendo Jitter', 'Porcentaje Incump. Jitter',
                   'Muestras incumpliendo Packetloss', 'Porcentaje Incump. Packetloss'
                   ]

    result = result[my_columns]

    result['is_empty_scope'] = result[['Scope', 'Subscope']].isna().all(axis=1).astype(int)

    result = result.sort_values(by=['is_empty_scope', 'Subscope', 'Scope', 'Departamento', 'Municipio', 'Localidad'])

    result = result.drop(columns=['is_empty_scope'])

    numeric_cols = ['Código Departamento', 'Código Municipio', 'Código Localidad']
    text_cols = ['Departamento', 'Municipio', 'Localidad', 'Scope', 'Subscope', 'Código S', 'Responsable Tx']

    result[numeric_cols] = result[numeric_cols].replace(-1, pd.NA)
    result[text_cols] = result[text_cols].replace('Z_SIN_DATO', pd.NA)

    scopes = [
        {
            'label': 'Municipal',
            'filter': (result['Scope'] == 'Municipal') & (result['Subscope'].isna()),
            'columns': ['Departamento',
                        'Municipio', 
                        'Código Municipio', 
                        'Estación',
                        'Código S', 
                        'Responsable Tx',
                        'Celda',
                        'Cantidad de muestras', 
                        'Total por ámbito',
                        'Muestras incumpliendo Thp Download',
                        'Porcentaje Incump. Thp Download',
                        'Muestras incumpliendo Thp Upload',
                        'Porcentaje Incump. Thp Upload',
                        'Muestras incumpliendo Ping',
                        'Porcentaje Incump. Ping',
                        'Muestras incumpliendo Jitter',
                        'Porcentaje Incump. Jitter',
                        'Muestras incumpliendo Packetloss',
                        'Porcentaje Incump. Packetloss']
        },
        {
            'label': 'Localidad',
            'filter': (result['Scope'] == 'Municipal') & (result['Subscope'] == 'Localidad'),
            'columns': ['Departamento',
                        'Municipio', 
                        'Localidad',
                        'Código Localidad',
                        'Estación',
                        'Código S', 
                        'Responsable Tx',
                        'Celda',
                        'Cantidad de muestras', 
                        'Total por ámbito',
                        'Muestras incumpliendo Thp Download',
                        'Porcentaje Incump. Thp Download',
                        'Muestras incumpliendo Thp Upload',
                        'Porcentaje Incump. Thp Upload',
                        'Muestras incumpliendo Ping',
                        'Porcentaje Incump. Ping',
                        'Muestras incumpliendo Jitter',
                        'Porcentaje Incump. Jitter',
                        'Muestras incumpliendo Packetloss',
                        'Porcentaje Incump. Packetloss']
        },
        {
            'label': 'Resto de Departamento',
            'filter': (result['Scope'] == 'Resto de departamento') & (result['Subscope'].isna()),
            'columns': ['Departamento',
                        'Código Departamento',
                        'Estación',
                        'Código S', 
                        'Responsable Tx',
                        'Celda',
                        'Cantidad de muestras', 
                        'Total por ámbito',
                        'Muestras incumpliendo Thp Download',
                        'Porcentaje Incump. Thp Download',
                        'Muestras incumpliendo Thp Upload',
                        'Porcentaje Incump. Thp Upload',
                        'Muestras incumpliendo Ping',
                        'Porcentaje Incump. Ping',
                        'Muestras incumpliendo Jitter',
                        'Porcentaje Incump. Jitter',
                        'Muestras incumpliendo Packetloss',
                        'Porcentaje Incump. Packetloss']
        },
        {
            'label': 'Resto de Municipio',
            'filter': (result['Scope'] == 'Municipal') & (result['Subscope'] == 'Resto de municipio'),
            'columns': ['Departamento',
                        'Municipio', 
                        'Código Municipio', 
                        'Estación',
                        'Código S', 
                        'Responsable Tx',
                        'Celda',
                        'Cantidad de muestras', 
                        'Total por ámbito',
                        'Muestras incumpliendo Thp Download',
                        'Porcentaje Incump. Thp Download',
                        'Muestras incumpliendo Thp Upload',
                        'Porcentaje Incump. Thp Upload',
                        'Muestras incumpliendo Ping',
                        'Porcentaje Incump. Ping',
                        'Muestras incumpliendo Jitter',
                        'Porcentaje Incump. Jitter',
                        'Muestras incumpliendo Packetloss',
                        'Porcentaje Incump. Packetloss']
        },
        {
            'label': 'Zona Satelital',
            'filter': (result['Scope'] == 'Zona satelital'),
            'columns': ['Departamento',
                        'Municipio', 
                        'Código Municipio', 
                        'Estación',
                        'Código S', 
                        'Responsable Tx',
                        'Celda',
                        'Cantidad de muestras', 
                        'Total por ámbito',
                        'Muestras incumpliendo Thp Download',
                        'Porcentaje Incump. Thp Download',
                        'Muestras incumpliendo Thp Upload',
                        'Porcentaje Incump. Thp Upload',
                        'Muestras incumpliendo Ping',
                        'Porcentaje Incump. Ping',
                        'Muestras incumpliendo Jitter',
                        'Porcentaje Incump. Jitter',
                        'Muestras incumpliendo Packetloss',
                        'Porcentaje Incump. Packetloss']
        },
        {
            'label': 'Ninguno',
            'filter': (result['Scope'].isna()),
            'columns': ['Departamento',
                        'Municipio', 
                        'Código Municipio', 
                        'Estación',
                        'Código S', 
                        'Responsable Tx',
                        'Celda',
                        'Cantidad de muestras', 
                        'Total por ámbito',
                        'Muestras incumpliendo Thp Download',
                        'Porcentaje Incump. Thp Download',
                        'Muestras incumpliendo Thp Upload',
                        'Porcentaje Incump. Thp Upload',
                        'Muestras incumpliendo Ping',
                        'Porcentaje Incump. Ping',
                        'Muestras incumpliendo Jitter',
                        'Porcentaje Incump. Jitter',
                        'Muestras incumpliendo Packetloss',
                        'Porcentaje Incump. Packetloss']
        }
    ]
    col1, col2 = st.columns([2, 1])  

    with col1:
        st.markdown('**Resumen: cantidad de muestras en estado de incumplimiento por ámbito**')
        color_text = '<p style="font-size: 15px;"><span style="color: red;">&#x1f534;&#xfe0e;</span>&ensp;Cantidad muestras negativas \
                        > 50% &emsp;<span style="color: orange;">&#x1f534;&#xfe0e;</span>&ensp;Cantidad muestras negativas \
                        > 25% &emsp;'
        st.markdown(color_text, unsafe_allow_html=True)
  
    with col2:
        st.write('**Descargar reporte completo de sectores**')
        loading_placeholder = st.empty()

    tabs = st.tabs(kpis)

    with tabs[0]:  
        for scope in scopes:
            df_scope = result[scope['filter']].copy()
            display_styled_dataframe(df_scope, scope['columns'], scope['label'], kpis[0])

    with tabs[1]:  
        for scope in scopes:
            df_scope = result[scope['filter']].copy()
            display_styled_dataframe(df_scope, scope['columns'], scope['label'], kpis[1])

    with tabs[2]:  
        for scope in scopes:
            df_scope = result[scope['filter']].copy()
            display_styled_dataframe(df_scope, scope['columns'], scope['label'], kpis[2])

    with tabs[3]:  
        for scope in scopes:
            df_scope = result[scope['filter']].copy()
            display_styled_dataframe(df_scope, scope['columns'], scope['label'], kpis[3])

    with tabs[4]:  
        for scope in scopes:
            df_scope = result[scope['filter']].copy()
            display_styled_dataframe(df_scope, scope['columns'], scope['label'], kpis[4])

    with loading_placeholder.container():
        st.spinner("Por favor, espera...")

    excel_data = convert_df_to_excel(df_filtered)
    loading_placeholder.download_button(
        "Descargar", excel_data, f"Reporte_de_sectores.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key='download-summary'
    )
    

def procesar_datos_filtrados(df_filtered, df_past, ambito_filter, month_filter):
    if ambito_filter == 'Todos':
        process_filtered_data_summary(df_filtered)     
    else:
        options = ['Todos'] + sorted(list(df_filtered.lteenbid.unique()))
        cellid_filter = st.sidebar.selectbox('eNB', options=options)
        if cellid_filter != 'Todos':
            df_filtered = df_filtered[df_filtered.lteenbid == cellid_filter]
            df_past = df_past[df_past.lteenbid == cellid_filter]
            options = ['Todos'] + sorted(list(df_filtered.ltesectorid.unique()))
            sectorid_filter = st.sidebar.selectbox('Sector', options=options)
            if sectorid_filter != 'Todos':
                df_filtered = df_filtered[df_filtered.ltesectorid == sectorid_filter]
                df_past = df_past[df_past.ltesectorid == sectorid_filter]

        process_filtered_data_ambit(df_filtered, df_past, month_filter)
        


if 'clicked' not in st.session_state:
    st.session_state.clicked = False

if "filter_query" not in st.session_state:
    sorted_months = db.get_months('medux')
    if 'months' not in st.session_state:
        st.session_state.months = sorted_months

if "df_fil" not in st.session_state:
    st.session_state.df_fil = pd.DataFrame()

if "df_past" not in st.session_state:
    st.session_state.df_past = pd.DataFrame()

selected_filters = []

month_filter = st.sidebar.selectbox('Mes', st.session_state.months)
selected_filters.append(month_filter)

ambito_filter = st.sidebar.selectbox('Ambito', ambitos)
selected_filters.append(ambito_filter)

if ambito_filter == 'Todos':
    date_parts = selected_filters[0].split('_')
    table_name = date_parts[0].lower() + '_' + date_parts[1]
    with st.spinner(wait_message):
        df_filtered, df_past = get_records(table_name, '', '', "summary")
    st.session_state.clicked = False
    procesar_datos_filtrados(
        df_filtered,           
        df_past,               
        ambito_filter,         
        selected_filters[0]  
    )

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
        'Zona satelital', list(df_satel.municipio.unique()))
    selected_filters.append(satel_filter)

if "last_filters" not in st.session_state:
    last_filters = []
    st.session_state.last_filters = last_filters
st.session_state.filters = selected_filters

st.sidebar.button('Filtrar', on_click=click_button)

if st.session_state.clicked or selected_filters == st.session_state.last_filters:
    if st.session_state.clicked:
        st.session_state.last_filters = st.session_state.filters
        date_parts = selected_filters[0].split('_')
        table_name = date_parts[0].lower() + '_' + date_parts[1]   
        if ambito_filter == 'Todos':
            with st.spinner(wait_message):
                df_filtered, df_past = get_records(table_name, '', '', "summary")
            st.session_state.clicked = False
        else:
            if ambito_filter == 'Municipal':
                df, df_past = get_records(table_name, ambito_filter, mpio_filter, "ambit")
            elif ambito_filter == 'Localidad':
                df, df_past = get_records(
                    table_name, ambito_filter, locd_filter.split(' - ')[1], "ambit")
            elif ambito_filter == 'Resto de departamento':
                df, df_past = get_records(table_name, ambito_filter, depto_filter, "ambit")
            elif ambito_filter == 'Resto de municipio':
                df, df_past = get_records(table_name, ambito_filter, rmpio_filter, "ambit")

            df['lteenbid'] = df['lteenbid'].fillna(0)
            st.session_state.df_fil = df
            if not df_past.empty:
                df_past['lteenbid'] = df_past['lteenbid'].fillna(0)
                st.session_state.df_past = df_past
            df_filtered = df.copy()
            st.session_state.clicked = False

    else:
        if ambito_filter == 'Todos':
            date_parts = selected_filters[0].split('_')
            table_name = date_parts[0].lower() + '_' + date_parts[1]
            st.session_state.last_filters = st.session_state.filters
            df_filtered, df_past = get_records(table_name, '', '', "summary")
            st.session_state.clicked = False
        else:
            df_filtered = st.session_state.df_fil
            df_past = st.session_state.df_past

    procesar_datos_filtrados(
        df_filtered,           
        df_past,               
        ambito_filter,         
        selected_filters[0]  
    )

make_sidebar_down()
