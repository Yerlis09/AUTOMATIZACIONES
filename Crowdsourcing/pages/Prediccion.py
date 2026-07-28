from io import BytesIO
import streamlit as st
import altair as alt
import pandas as pd
import numpy as np
import plotly.express as px
from dateutil.relativedelta import relativedelta
from datetime import datetime
from navigation import make_sidebar_up, make_sidebar_down

import database as db

st.set_page_config(
    page_title="Crowdsourcing",
    page_icon="🚦",
    layout="wide")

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
st.subheader('Predicción Cumplimiento Regulatorio')

ambitos = ['Todos', 'Municipal', 'Localidad',
           'Resto de departamento', 'Resto de municipio']

THRESHOLD_RISK = 0.2
DL_THRESHOLD = 5
UL_THRESHOLD = 2.6
JT_THRESHOLD = 50
PG_THRESHOLD = 100
PL_THRESHOLD = 5

pct_change_thresholds = {
    'pct_change_downloadspeed': -25,
    'pct_change_uploadspeed': -25,
    'pct_change_ping': 25,
    'pct_change_jitter': 25,
    'pct_change_packetloss': 25
}

mae_info = "MAE: Promedio de los errores absolutos entre valores reales y predichos. Unidad igual al KPI."
mse_info = "MSE: Promedio de los errores al cuadrado, penaliza más los errores grandes. Unidad igual al KPI elevado al cuadrado."
rmse_info = "RMSE: Raíz cuadrada del MSE, devuelve los errores a la misma escala del KPI."
smape_info = "SMAPE: Indica el error relativo promedio en forma de porcentaje, calculado de manera simétrica."
coverage_info = "Coverage: Representa el porcentaje de predicciones que se encuentran dentro de un rango predefinido de confianza."
#-------------------------------------------------------------------------------------------------------------------------------------#
definition_mae = """
                    El MAE (Mean Absolute Error, o Error Absoluto Medio) es una métrica utilizada para evaluar la precisión de un modelo predictivo.\
                    Mide la media de las diferencias absolutas entre los valores predichos y los reales, es decir, la suma de las diferencias absolutas entre cada predicción y el valor real,\
                    dividida entre el número de observaciones. La unidad del MAE corresponde a la misma unidad del respectivo KPI.
                 """
conventions_mae = """
                    <p style="font-size: 15px;">
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #a6cee3;"></span>&ensp;Entre 0 y 3 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #1f78b4;"></span>&ensp;Entre 3 y 6 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #b2df8a;"></span>&ensp;Entre 6 y 10 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #33a02c;"></span>&ensp;Entre 10 y 20 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #fb9a99;"></span>&ensp;Valor > 20 unidades. &emsp;
                    </p>
                    """
bins_mae = [0, 3, 6, 10, 20, float('inf')]
labels_mae = ['0-3', '3-6', '6-10', '10-20', '20+']
#-------------------------------------------------------------------------------------------------------------------------------------#
definition_mse = """
                    El MSE (Mean Squared Error, o Error Cuadrado Medio) es una métrica utilizada para evaluar la precisión de un modelo predictivo, similar al MAE, pero en lugar de usar diferencias absolutas,\
                    se elevan al cuadrado las diferencias entre los valores predichos y los reales, lo que penaliza más los errores grandes al ser elevados al cuadrado.\
                    El MSE se calcula sumando los cuadrados de las diferencias entre las predicciones y los valores reales, y luego dividiendo entre el número de observaciones.\
                    Su unidad es el cuadrado de la unidad del KPI.
                 """
conventions_mse = """
                    <p style="font-size: 15px;">
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #a6cee3;"></span>&ensp;Entre 0 y 9 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #1f78b4;"></span>&ensp;Entre 9 y 36 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #b2df8a;"></span>&ensp;Entre 36 y 100 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #33a02c;"></span>&ensp;Entre 100 y 400 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #fb9a99;"></span>&ensp;Valor > 400 unidades. &emsp;
                    </p>
                    """
bins_mse = [0, 9, 36, 100, 400, float('inf')]
labels_mse = ['0-9', '9-36', '36-100', '100-400', '400+']
#-------------------------------------------------------------------------------------------------------------------------------------#
definition_rmse = """
                    El RMSE (Root Mean Squared Error, o Raíz del Error Cuadrado Medio) es la raíz cuadrada del MSE y proporciona una medida de la magnitud de los errores en las mismas unidades que el KPI original.\
                    Al igual que el MSE, el RMSE penaliza los errores grandes más fuertemente, pero su valor se expresa en las mismas unidades que el KPI.
                 """
conventions_rmse = """
                    <p style="font-size: 15px;">
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #a6cee3;"></span>&ensp;Entre 0 y 3 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #1f78b4;"></span>&ensp;Entre 3 y 6 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #b2df8a;"></span>&ensp;Entre 6 y 10 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #33a02c;"></span>&ensp;Entre 10 y 20 unidades. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #fb9a99;"></span>&ensp;Valor > 20 unidades. &emsp;
                    </p>
                    """
bins_rmse = [0, 3, 6, 10, 20, float('inf')]
labels_rmse = ['0-3', '3-6', '6-10', '10-20', '20+']
#-------------------------------------------------------------------------------------------------------------------------------------#
definition_smape = """
                    El SMAPE (Symmetric Mean Absolute Percentage Error, o Error Porcentual Absoluto Medio Simétrico) es una métrica que mide la precisión de las predicciones en términos de porcentaje.\
                    Calcula la diferencia entre los valores predichos y los reales, expresada como un porcentaje del promedio de los valores reales y predichos, haciendo que la métrica sea simétrica y no favorezca ni las sobreestimaciones ni las subestimaciones.\
                    El valor de SMAPE está entre 0 y 1.
                   """
conventions_smape = """
                    <p style="font-size: 15px;">
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #a6cee3;"></span>&ensp;Entre 0.0 y 0.1. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #1f78b4;"></span>&ensp;Entre 0.1 y 0.3. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #b2df8a;"></span>&ensp;Entre 0.3 y 0.5. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #33a02c;"></span>&ensp;Entre 0.5 y 0.8. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #fb9a99;"></span>&ensp;Valor > 0.8. &emsp;
                    </p>
                    """
bins_smape = [0, 0.1, 0.3, 0.5, 0.8, float('inf')]
labels_smape = ['0.0-0.1', '0.1-0.3', '0.3-0.5', '0.5-0.8', '0.8+']
#-------------------------------------------------------------------------------------------------------------------------------------#
definition_coverage = """
                    El Coverage evalúa el grado de cobertura que tiene un modelo al capturar la variabilidad de los datos.\
                    Se define como el porcentaje de casos o instancias que el modelo es capaz de predecir dentro de un intervalo de confianza determinado.\
                    Un valor de Coverage cercano a 1 indica que el modelo es capaz de predecir con precisión la mayoría de las observaciones dentro del intervalo especificado.
                 """
conventions_coverage = """
                    <p style="font-size: 15px;">
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #a6cee3;"></span>&ensp;Valor > 0.8. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #1f78b4;"></span>&ensp;Entre 0.5 y 0.8. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #b2df8a;"></span>&ensp;Entre 0.3 y 0.5. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #33a02c;"></span>&ensp;Entre 0.1 y 0.3. &emsp;
                        <span style="display: inline-block; width: 12px; height: 12px; background-color: #fb9a99;"></span>&ensp;Entre 0.0 y 0.1. &emsp;
                    </p>
                    """
bins_coverage = [0.0, 0.1, 0.3, 0.5, 0.8, float('inf')]
labels_coverage = ['0.0-0.1', '0.1-0.3', '0.3-0.5', '0.5-0.8', '0.8+']


def convert_df_to_excel(df_data):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:  # pylint: disable=abstract-class-instantiated
        df_data.to_excel(writer, sheet_name='Sheet1', index=False)
    output.seek(0)  # Rewind the buffer to the beginning
    return output.getvalue()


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


def highlight_cells(df_regulatory, df_changes, thresholds, type, ambit):
    if type == "summary":
        if ambit == "Municipal":
            df_changes['Cod Municipio'] = df_changes['Cod Municipio'].astype(
                str)
            df_regulatory['Cod Municipio'] = df_regulatory['Cod Municipio'].astype(
                str)
            df_changes = df_changes[df_changes['Cod Municipio'].isin(
                df_regulatory['Cod Municipio'])]
        if ambit == "Localidad":
            df_changes['Cod Localidad'] = df_changes['Cod Localidad'].astype(
                str)
            df_regulatory['Cod Localidad'] = df_regulatory['Cod Localidad'].astype(
                str)
            df_changes = df_changes[df_changes['Cod Localidad'].isin(
                df_regulatory['Cod Localidad'])]
        if ambit == "Resto de Departamento":
            df_changes['Cod Departamento'] = df_changes['Cod Departamento'].astype(
                str)
            df_regulatory['Cod Departamento'] = df_regulatory['Cod Departamento'].astype(
                str)
            df_changes = df_changes[df_changes['Cod Departamento'].isin(
                df_regulatory['Cod Departamento'])]
        if ambit == "Resto de Municipio":
            df_changes['Cod Municipio'] = df_changes['Cod Municipio'].astype(
                str)
            df_regulatory['Cod Municipio'] = df_regulatory['Cod Municipio'].astype(
                str)
            df_changes = df_changes[df_changes['Cod Municipio'].isin(
                df_regulatory['Cod Municipio'])]
        styled_df = df_regulatory.copy()
        styles = pd.DataFrame('', index=styled_df.index,
                              columns=styled_df.columns)
        for row_idx in range(len(df_regulatory)):
            i = 0
            for col_idx in range(-5, 0):
                i = i + 1
                change_value = df_changes.iloc[row_idx, col_idx]
                threshold = list(thresholds.values())[i - 1]
                # Para 'download' y 'upload'
                if (col_idx == -5 or col_idx == -4) and change_value < threshold:
                    styles.iloc[row_idx,
                                col_idx] = 'background-color: lightblue'
                # Para 'ping', 'jitter', y 'packetloss'
                elif (col_idx == -3 or col_idx == -2 or col_idx == -1) and change_value > threshold:
                    styles.iloc[row_idx,
                                col_idx] = 'background-color: lightblue'
        return styles
    if type == "ambit":
        styled_df = df_regulatory.copy()
        styles = pd.DataFrame('', index=styled_df.index,
                              columns=styled_df.columns)
        for row_idx in range(len(df_regulatory)):
            i = 0
            for col_idx in range(-5, 0):
                i = i + 1
                change_value = df_changes.iloc[row_idx, col_idx]
                threshold = list(thresholds.values())[i - 1]
                # Para 'download' y 'upload'
                if (col_idx == -5 or col_idx == -4) and change_value < threshold:
                    styles.iloc[row_idx,
                                col_idx] = 'background-color: lightblue'
                # Para 'ping', 'jitter', y 'packetloss'
                elif (col_idx == -3 or col_idx == -2 or col_idx == -1) and change_value > threshold:
                    styles.iloc[row_idx,
                                col_idx] = 'background-color: lightblue'
        return styles


def ambits_with_drastic_change(df):
    mask = (
        (df['pct_change_downloadspeed'] < pct_change_thresholds['pct_change_downloadspeed']) |
        (df['pct_change_uploadspeed'] < pct_change_thresholds['pct_change_uploadspeed']) |
        (df['pct_change_ping'] > pct_change_thresholds['pct_change_ping']) |
        (df['pct_change_jitter'] > pct_change_thresholds['pct_change_jitter']) |
        (df['pct_change_packetloss'] >
         pct_change_thresholds['pct_change_packetloss'])
    )
    if mask.any():
        return df[mask]
    return pd.DataFrame()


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


def ambits_at_risk_and_non_compliance(df):
    mask = (
        (df['Avg Download'] < DL_THRESHOLD * (1 + THRESHOLD_RISK)) |
        (df['Avg Upload'] < UL_THRESHOLD * (1 + THRESHOLD_RISK)) |
        (df['Avg Ping'] > PG_THRESHOLD * (1 - THRESHOLD_RISK)) |
        (df['Avg Jitter'] > JT_THRESHOLD * (1 - THRESHOLD_RISK)) |
        (df['Avg PacketLoss'] > PL_THRESHOLD * (1 - THRESHOLD_RISK))
    )
    if mask.any():
        return df[mask]
    return pd.DataFrame()


def display_styled_dataframe(df_input, columns, label, type, df_changes, ambit):
    if type == "summary":
        if columns:
            df_input_1 = ambits_at_risk_and_non_compliance(df_input)
            df_input_2 = ambits_with_drastic_change(df_input)
            df_input = pd.concat([df_input_1, df_input_2],
                                 ignore_index=True).drop_duplicates()
            # st.write("1:")
            # st.write(df_input_1)
            # st.write("2:")
            # st.write(df_input_2)
            # st.write("df_input")
            # st.write(df_input)
        if not df_input.empty:
            if ambit == "Municipal":
                df_changes['Cod Municipio'] = df_changes['Cod Municipio'].astype(
                    str)
                df_input['Cod Municipio'] = df_input['Cod Municipio'].astype(
                    str)
                df_changes = df_changes[df_changes['Cod Municipio'].isin(
                    df_input['Cod Municipio'])]
            if ambit == "Localidad":
                df_changes['Cod Localidad'] = df_changes['Cod Localidad'].astype(
                    str)
                df_input['Cod Localidad'] = df_input['Cod Localidad'].astype(
                    str)
                df_changes = df_changes[df_changes['Cod Localidad'].isin(
                    df_input['Cod Localidad'])]
            if ambit == "Resto de Departamento":
                df_changes['Cod Departamento'] = df_changes['Cod Departamento'].astype(
                    str)
                df_input['Cod Departamento'] = df_input['Cod Departamento'].astype(
                    str)
                df_changes = df_changes[df_changes['Cod Departamento'].isin(
                    df_input['Cod Departamento'])]
            if ambit == "Resto de Municipio":
                df_changes['Cod Municipio'] = df_changes['Cod Municipio'].astype(
                    str)
                df_input['Cod Municipio'] = df_input['Cod Municipio'].astype(
                    str)
                df_changes = df_changes[df_changes['Cod Municipio'].isin(
                    df_input['Cod Municipio'])]
            df_changes = pd.concat(
                [df_input.iloc[:, :4], df_input.iloc[:, -6:-1]], axis=1)
            df_input = df_input[columns]
            blue_styles = highlight_cells(
                df_input, df_changes, pct_change_thresholds, "ambit", ambit)
            styled_df = df_input.style.format(
                precision=2).apply(color_cells, axis=0)
            combined_styles = styled_df.apply(lambda x: blue_styles, axis=None)
            st.markdown(label)
            st.dataframe(combined_styles, hide_index=True,
                         width=900 if label == 'Municipal' else None)
    if type == "ambit":
        if columns:
            df_input = ambits_at_risk_and_non_compliance(df_input[columns])
        if not df_input.empty:
            styled_df = df_input.style.format(
                precision=2).apply(color_cells, axis=0)
            blue_styles = highlight_cells(
                df_input, df_changes, pct_change_thresholds, "ambit", "")
            combined_styles = styled_df.apply(lambda x: blue_styles, axis=None)
            st.markdown(label)
            st.dataframe(combined_styles, hide_index=True,
                         width=900 if label == 'Municipal' else None)


def rename_columns(df, ambito_filter):
    if ambito_filter == 'Municipal':
        columnas_renombrar = {
            'date': 'Fecha',
            'dpto_name': 'Departamento',
            # 'dpto_code': 'Cód. Departamento',
            'mpio_name': 'Municipio',
            'dpto_mpio_code': 'Cod Municipio',
            'avg_pre_downloadspeed': 'Avg Download',
            'avg_pre_uploadspeed': 'Avg Upload',
            'avg_pre_ping': 'Avg Ping',
            'avg_pre_jitter': 'Avg Jitter',
            'avg_pre_packetloss': 'Avg PacketLoss'
        }

    if ambito_filter == 'Localidad':
        columnas_renombrar = {
            'date': 'Fecha',
            'dpto_name': 'Departamento',
            # 'dpto_code': 'Cód. Departamento',
            'mpio_name': 'Municipio',
            # 'dpto_mpio_code': 'Cód. Municipio',
            'locd_name': 'Localidad',
            'locd_code': 'Cod Localidad',
            'avg_pre_downloadspeed': 'Avg Download',
            'avg_pre_uploadspeed': 'Avg Upload',
            'avg_pre_ping': 'Avg Ping',
            'avg_pre_jitter': 'Avg Jitter',
            'avg_pre_packetloss': 'Avg PacketLoss'
        }

    if ambito_filter == 'Resto de departamento':
        columnas_renombrar = {
            'date': 'Fecha',
            'dpto_name': 'Departamento',
            'dpto_code': 'Cod Departamento',
            'avg_pre_downloadspeed': 'Avg Download',
            'avg_pre_uploadspeed': 'Avg Upload',
            'avg_pre_ping': 'Avg Ping',
            'avg_pre_jitter': 'Avg Jitter',
            'avg_pre_packetloss': 'Avg PacketLoss'
        }

    if ambito_filter == 'Resto de municipio':
        columnas_renombrar = {
            'date': 'Fecha',
            'dpto_name': 'Departamento',
            # 'dpto_code': 'Cód. Departamento',
            'mpio_name': 'Municipio',
            'dpto_mpio_code': 'Cod Municipio',
            'avg_pre_downloadspeed': 'Avg Download',
            'avg_pre_uploadspeed': 'Avg Upload',
            'avg_pre_ping': 'Avg Ping',
            'avg_pre_jitter': 'Avg Jitter',
            'avg_pre_packetloss': 'Avg PacketLoss'
        }

    columnas_a_incluir = [
        col for col in df.columns if col in columnas_renombrar]
    nuevo_df = df[columnas_a_incluir].copy()
    nuevo_df.rename(columns=columnas_renombrar, inplace=True)
    return nuevo_df


def rename_error_columns(df):
    columnas_renombrar = {
        'metric': 'Métrica',
        'avg_downloadspeed': 'Download',
        'avg_uploadspeed': 'Upload',
        'avg_ping': 'Ping',
        'avg_jitter': 'Jitter',
        'avg_packetloss': 'PacketLoss'
    }
    columnas_adicionales = [col for col in ['scope', 'subscope'] if col in df.columns]
    columnas_a_incluir = [
        col for col in df.columns if col in columnas_renombrar
    ]
    columnas_adicionales.extend(columnas_a_incluir)
    nuevo_df = df[columnas_adicionales].copy()
    nuevo_df.rename(columns=columnas_renombrar, inplace=True)
    
    return nuevo_df


def plot_pie_chart(data, metric_name, kpi_name, bins, labels, inverse=False):
    if metric_name == 'MAE' or metric_name == 'RMSE':
        if kpi_name == 'Download' or kpi_name == 'Upload':
            unit = 'Mbps'
        elif kpi_name == 'Ping' or kpi_name == 'Jitter':
            unit = 'ms'
        elif kpi_name == 'PacketLoss':
            unit = '%'
    elif metric_name == 'MSE':
        if kpi_name == 'Download' or kpi_name == 'Upload':
            unit = 'Mbps²'
        elif kpi_name == 'Ping' or kpi_name == 'Jitter':
            unit = 'ms²'
        elif kpi_name == 'PacketLoss':
            unit = '%²'
    else:
        unit = '%'

    color_palette = ['#a6cee3', '#1f78b4', '#b2df8a', '#33a02c', '#fb9a99']
    if inverse:
        color_palette = color_palette[::-1]
    category_counts = pd.cut(data, bins=bins, labels=labels).value_counts().reset_index()
    category_counts.columns = ['Intervalo', 'Cantidad']
    category_counts['Intervalo'] = pd.Categorical(category_counts['Intervalo'], categories=labels, ordered=True)
    category_counts = category_counts.sort_values('Intervalo', ascending=True)
    color_range = color_palette[:len(labels)]  
    chart = alt.Chart(category_counts).mark_arc(innerRadius=40).encode(
        theta=alt.Theta(field="Cantidad", type="quantitative"),
        color=alt.Color(
            field="Intervalo", 
            type="nominal", 
            sort=labels, 
            legend=None,
            scale=alt.Scale(domain=labels, range=color_range)
        ),
        tooltip=["Intervalo", "Cantidad"]
    ).transform_calculate(
        order="indexof(datum.Intervalo, ['0-3', '3-6', '6-10', '10-20', '20+'])"
    ).encode(
        order="order:O"
    ).properties(
        title=alt.TitleParams(
            text=f"Distribución de {metric_name} para {kpi_name} ({unit})",
            fontSize=11,  
            font="Arial",  
            anchor="middle"  
        ),
        width=200,  
        height=200
    )
    col_graphic, col_table = st.columns([1, 0.9])
    with col_graphic:
        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        st.altair_chart(chart, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with col_table:
        legend_table = pd.DataFrame({
            'Intervalo': labels,
            'Cantidad de ámbitos': category_counts['Cantidad']
        }).reset_index(drop=True)

        if inverse:
            legend_table = legend_table.iloc[::-1]

        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        st.dataframe(
            legend_table.style.set_table_styles([
                {'selector': 'th', 'props': [('text-align', 'center')]},
                {'selector': 'td', 'props': [('text-align', 'center')]}
            ]),
            use_container_width=True, hide_index=True
        )
        st.markdown("</div>", unsafe_allow_html=True)


def show_summary_prediction(df_summary, ambit_errors):
    st.markdown('Resumen cantidad ámbitos con predicción de incumplimiento')
    df_summary = df_summary[df_summary['fecha'] == month_filter]
    df_summary['ambito'] = df_summary.apply(classify, axis=1)
    df_summary['dpto_mpio_code'] = pd.to_numeric(
        df_summary['dpto_mpio_code'], errors='coerce').astype('Int64')
    df_summary['locd_code'] = pd.to_numeric(
        df_summary['locd_code'], errors='coerce').astype('Int64')
    df_summary = df_summary.rename(columns={
        'fecha': 'Fecha', 'dpto_code': 'Cod Departamento', 'dpto_name': 'Departamento',
        'dpto_mpio_code': 'Cod Municipio', 'mpio_name': 'Municipio', 'locd_code': 'Cod Localidad',
        'locd_name': 'Localidad', 'quarter_avg_dl': 'Avg Download', 'quarter_avg_ul': 'Avg Upload',
        'quarter_avg_pg': 'Avg Ping', 'quarter_avg_jt': 'Avg Jitter', 'quarter_avg_pl': 'Avg PacketLoss',
        'ambito': 'Tipo de Ámbito'})
    df_summary_count = df_summary.copy()
    df_summary_count['DL_incumple'] = df_summary_count['Avg Download'] < DL_THRESHOLD
    df_summary_count['UL_incumple'] = df_summary_count['Avg Upload'] < UL_THRESHOLD
    df_summary_count['PG_incumple'] = df_summary_count['Avg Ping'] > PG_THRESHOLD
    df_summary_count['JT_incumple'] = df_summary_count['Avg Jitter'] > JT_THRESHOLD
    df_summary_count['PL_incumple'] = df_summary_count['Avg PacketLoss'] > PL_THRESHOLD
    df_summary_count['incumplimiento'] = (
        df_summary_count[['DL_incumple', 'UL_incumple', 'PG_incumple', 'JT_incumple', 'PL_incumple']].sum(axis=1)
    )
    result = df_summary_count.groupby('Tipo de Ámbito').agg(
        cantidad_total=('Tipo de Ámbito', 'size'),
        cantidad_incumplen=('incumplimiento', 'sum'),
        DL_incumple=('DL_incumple', 'sum'),
        UL_incumple=('UL_incumple', 'sum'),
        PG_incumple=('PG_incumple', 'sum'),
        JT_incumple=('JT_incumple', 'sum'),
        PL_incumple=('PL_incumple', 'sum'),
        # cantidad_drasticos=('drastico', 'sum'),
        # DL_drastic=('DL_drastic', 'sum'),
        # UL_drastic=('UL_drastic', 'sum'),
        # PG_drastic=('PG_drastic', 'sum'),
        # JT_drastic=('JT_drastic', 'sum'),
        # PL_drastic=('PL_drastic', 'sum'),

    ).reset_index()
    
    result = result.rename(columns={'cantidad_total': 'Cantidad Ámbitos', 'cantidad_incumplen': 'Cantidad Incumplimientos',
                                    'DL_incumple': 'Incumplimiento Thp DL', 'UL_incumple': 'Incumplimiento Thp UL',
                                    'PG_incumple': 'Incumplimiento Ping', 'JT_incumple': 'Incumplimiento Jitter',
                                    'PL_incumple': 'Incumplimiento Packetloss'})
    
    st.markdown('**Cantidad de Incumplimientos**')
    st.dataframe(result, hide_index=True)
    st.markdown('')
    st.markdown(
        '**Detalle de ámbitos con predicción de riesgo e incumplimiento regulatorio**')
    color_text = '<p style="font-size: 15px;"><span style="color: red;">&#x1f534;&#xfe0e;</span>&ensp;Ámbito \
                    incumpliendo &emsp;<span style="color: orange;">&#x1f534;&#xfe0e;</span>&ensp;Ámbito en riesgo de \
                    incumplimiento &emsp;<span style="color: lightblue;">&#x1f534;&#xfe0e;</span>&ensp;Variación (> 25% vs mes anterior) &emsp;</p>'
    st.markdown(color_text, unsafe_allow_html=True)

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

    for scope in scopes:
        df_scope = df_summary[scope['filter']].copy()
        df_changes = pd.concat([df_scope.iloc[:, :9], df_scope.iloc[:, -6:-1]], axis=1)
        display_styled_dataframe(df_scope, scope['columns'], scope['label'], "summary", df_changes, scope['label'])
    
    #---------------------------------------------------------------------------------------------#
    st.divider()
    st.write('**Descargar reporte de todas las predicciones para este mes**')
    excel_data = convert_df_to_excel(df_summary.iloc[:, :-1])
    st.download_button("Descargar", excel_data,
                    f"Predicción_cumplimiento_regulatorio_{df_summary['Fecha'].max()}.xlsx",
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key='download-summary')
    #---------------------------------------------------------------------------------------------#
    st.divider()
    st.markdown('**Rendimiento del modelo**')
    st.text("")
    metric_values = ambit_errors['metric'].unique()
    split_dataframes = {}
    for value in metric_values:
        split_dataframes[value] = ambit_errors[ambit_errors['metric'] == value]
    #---------------------------------------------------------------------------------------------#
    for metric_name, df in split_dataframes.items():
        if metric_name == 'COVERAGE':
            metric_name = 'Coverage'
        df = rename_error_columns(df)
        with st.expander(f"**Detalles de {metric_name}**", expanded=False):
            st.markdown('')
            # Convenciones
            if metric_name == 'MAE':
                bins = bins_mae
                labels = labels_mae
                inverse = False
                st.markdown(f"<div style='text-align: left; font-size: 14px; line-height: 1.2;'>{definition_mae}</div>", unsafe_allow_html=True)
                st.markdown('')
                st.markdown('')
                st.markdown(f"<div style='text-align: left;'>{conventions_mae}</div>", unsafe_allow_html=True)
            if metric_name == 'MSE':
                bins = bins_mse
                labels = labels_mse
                inverse = False
                st.markdown(f"<div style='text-align: left; font-size: 14px; line-height: 1.2;'>{definition_mse}</div>", unsafe_allow_html=True)
                st.markdown('')
                st.markdown('')
                st.markdown(f"<div style='text-align: left;'>{conventions_mse}</div>", unsafe_allow_html=True)
            if metric_name == 'RMSE':
                bins = bins_rmse
                labels = labels_rmse
                inverse = False
                st.markdown(f"<div style='text-align: left; font-size: 14px; line-height: 1.2;'>{definition_rmse}</div>", unsafe_allow_html=True)
                st.markdown('')
                st.markdown('')
                st.markdown(f"<div style='text-align: left;'>{conventions_rmse}</div>", unsafe_allow_html=True)
            if metric_name == 'SMAPE':
                bins = bins_smape
                labels = labels_smape
                inverse = False
                st.markdown(f"<div style='text-align: left; font-size: 14px; line-height: 1.2;'>{definition_smape}</div>", unsafe_allow_html=True)
                st.markdown('')
                st.markdown('')
                st.markdown(f"<div style='text-align: left;'>{conventions_smape}</div>", unsafe_allow_html=True)
            if metric_name == 'Coverage':
                bins = bins_coverage
                labels = labels_coverage
                inverse = True
                st.markdown(f"<div style='text-align: left; font-size: 14px; line-height: 1.2;'>{definition_coverage}</div>", unsafe_allow_html=True)
                st.markdown('')
                st.markdown('')
                st.markdown(f"<div style='text-align: left;'>{conventions_coverage}</div>", unsafe_allow_html=True)


            last_5_columns = df.iloc[:, -5:]
            columns = last_5_columns.columns
            col1, col2 = st.columns([1, 1])
            with col1:
                plot_pie_chart(last_5_columns[columns[0]], metric_name, columns[0], bins, labels, inverse)
            with col2:  
                plot_pie_chart(last_5_columns[columns[1]], metric_name, columns[1], bins, labels,inverse)
            col3, col4 = st.columns([1, 1])
            with col3:
                plot_pie_chart(last_5_columns[columns[2]], metric_name, columns[2], bins, labels, inverse)
            with col4:
                plot_pie_chart(last_5_columns[columns[3]], metric_name, columns[3], bins, labels, inverse)


            col5, col6 = st.columns([1, 1])
            with col5:
                plot_pie_chart(last_5_columns[columns[4]], metric_name, columns[4], bins, labels, inverse)
            with col6:
                st.text("")      
                st.markdown(f"<div style='text-align: center; font-size: 14px; line-height: 1.2;'><b>Promedio {metric_name}</b></div>", unsafe_allow_html=True)
                st.markdown('')
                df['scope'] = df['scope'].fillna('Vacío')
                df['subscope'] = df['subscope'].fillna('Vacío')
                numerical_columns = df.select_dtypes(include=['number'])
                df_numerical = df[['scope', 'subscope']].join(numerical_columns)
                grouped_averages = df_numerical.groupby(['scope', 'subscope']).mean()
                grouped_averages.reset_index(inplace=True)
                new_index_names = ['Localidad', 'Resto de municipio', 'Municipal', 'Resto de departamento']
                grouped_averages.index = new_index_names
                grouped_averages.drop(columns=['scope', 'subscope'], inplace=True)
                correct_order = ambitos[1:]
                grouped_averages = grouped_averages.loc[correct_order]
                st.dataframe(grouped_averages, use_container_width=True)


def show_ambit_prediction(df_regulatory, df_history, df_predictions, ambito_filter, ambit_errors):
    st.markdown('')
    st.write(
        '**Detalle de ámbito con predicción de riesgo e incumplimiento regulatorio**')
    color_text = '<p style="font-size: 15px;"><span style="color: red;">&#x1f534;&#xfe0e;</span>&ensp;Ámbito \
                incumpliendo &emsp;<span style="color: orange;">&#x1f534;&#xfe0e;</span>&ensp;Ámbito en riesgo de \
                incumplimiento &emsp;<span style="color: lightblue;">&#x1f534;&#xfe0e;</span>&ensp;Variación (> 25% vs mes anterior)&emsp;</p>'
    st.markdown(color_text, unsafe_allow_html=True)
    df_regulatory_renamed = rename_columns(df_regulatory.copy(), ambito_filter)
    df_changes = pd.concat(
        [df_regulatory.iloc[:, 0], df_regulatory.iloc[:, -5:]], axis=1)
    display_styled_dataframe(df_regulatory_renamed,
                             None, ambito_filter, "ambit", df_changes, "")

    st.divider()
    st.write('##### Cumplimiento Mensual Velocidad Carga y Descarga 📈')
    if type(df_history.avg_downloadspeed) == float:
        df_history.avg_downloadspeed = df_history.avg_downloadspeed.round(2)
    if type(df_history.avg_uploadspeed) == float:
        df_history.avg_uploadspeed = df_history.avg_uploadspeed.round(2)
    df_predictions.avg_pre_downloadspeed = df_predictions.avg_pre_downloadspeed.round(
        2)
    df_predictions.avg_pre_uploadspeed = df_predictions.avg_pre_uploadspeed.round(
        2)
    df_history_speed = pd.melt(df_history, id_vars=['date'], value_vars=[
                               'avg_downloadspeed', 'avg_uploadspeed'], var_name='Metric', value_name='Avg_Speed')
    df_predictions_speed = pd.melt(df_predictions, id_vars=['date'], value_vars=[
        'avg_pre_downloadspeed', 'avg_pre_uploadspeed'], var_name='Metric', value_name='Avg_Speed')
    df_history_speed['type'] = 'Reales'
    df_predictions_speed['type'] = 'Predicción'
    df_combined_speed = pd.concat([df_history_speed, df_predictions_speed])
    fig_dl_avg_day = px.line(df_combined_speed, x="date",
                             y="Avg_Speed",
                             color='Metric',
                             line_dash='type',
                             template='plotly_white',
                             color_discrete_map={
                                 'avg_downloadspeed': 'blue',
                                 'avg_uploadspeed': 'red',
                                 'avg_pre_downloadspeed': 'green',
                                 'avg_pre_uploadspeed': 'purple'},
                             line_dash_map={
                                 'Reales': 'solid',
                                 'Predicción': 'solid'})
    fig_dl_avg_day.add_shape(type="rect",
                             line=dict(color="gray", width=2, dash="dot"),
                             xref="x domain", x0=DL_THRESHOLD, x1=0, y0=DL_THRESHOLD, y1=DL_THRESHOLD,
                             layer="below")
    fig_dl_avg_day.add_shape(type="rect",
                             line=dict(color="pink", width=2, dash="dot"),
                             xref="x domain", x0=UL_THRESHOLD, x1=0, y0=UL_THRESHOLD, y1=UL_THRESHOLD,
                             layer="below")
    fig_dl_avg_day.update_layout(
        xaxis_title="Fecha",
        yaxis_title="Velocidad Promedio (Mbps)",
    )
    st.plotly_chart(fig_dl_avg_day, use_container_width=True)
    ambit_dl_ul_errors = ambit_errors.iloc[:, [0, -5, -4]]
    ambit_dl_ul_errors["avg_downloadspeed"] = ambit_dl_ul_errors["avg_downloadspeed"].round(3)
    ambit_dl_ul_errors["avg_uploadspeed"] = ambit_dl_ul_errors["avg_uploadspeed"].round(3)
    ambit_dl_ul_errors = rename_error_columns(ambit_dl_ul_errors.set_index("metric")).T
    with st.expander("Ver métricas de error a las que está sujeta la predicción actual."):
        col1, col2 = st.columns([1, 1.5], gap='medium')
        with col1:
            if not ambit_dl_ul_errors.empty:
                st.dataframe(ambit_dl_ul_errors, use_container_width=True)
            else:
                st.markdown(
                    "<div style='text-align: center; font-size: 14px;'>No hay métricas de error disponibles para este ámbito.</div>", 
                    unsafe_allow_html=True
                )
        with col2:
            st.markdown('')
            st.markdown(
                f"""
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'><b>Definiciones:</b></p>
                """, 
                unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{mae_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{mse_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{rmse_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{smape_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{coverage_info}</p>
                """, 
                unsafe_allow_html=True
            )
    #---------------------------------------------------------------------------------------------#
    st.write('#### Ping y Jitter 📈')
    if type(df_history.avg_ping) == float:
        df_history.avg_ping = df_history.avg_ping.round(2)
    if type(df_history.avg_jitter) == float:
        df_history.avg_jitter = df_history.avg_jitter.round(2)
    df_history_pj = pd.melt(df_history, id_vars=['date'], value_vars=[
                            'avg_ping', 'avg_jitter'], var_name='Metric', value_name='Avg_Time')
    df_predictions.avg_ping = df_predictions.avg_pre_ping.round(2)
    df_predictions.avg_jitter = df_predictions.avg_pre_jitter.round(2)
    df_predictions_pj = pd.melt(df_predictions, id_vars=['date'], value_vars=[
        'avg_pre_ping', 'avg_pre_jitter'], var_name='Metric', value_name='Avg_Time')
    df_history_pj['type'] = 'Reales'
    df_predictions_pj['type'] = 'Predicción'
    df_combined_pj = pd.concat([df_history_pj, df_predictions_pj])
    fig_pj_avg_day = px.line(df_combined_pj,
                             x="date",
                             y="Avg_Time",
                             color='Metric',
                             line_dash='type',
                             template='plotly_white',
                             color_discrete_map={
                                 'avg_ping': 'blue',
                                 'avg_jitter': 'red',
                                 'avg_pre_ping': 'green',
                                 'avg_pre_jitter': 'purple'},
                             line_dash_map={
                                 'Reales': 'solid',
                                 'Predicción': 'solid'})
    fig_pj_avg_day.update_layout(
        xaxis_title="Fecha",
        yaxis_title="Tiempo Promedio (ms)",
    )
    fig_pj_avg_day.add_shape(type="rect",
                             line=dict(color="gray", width=2, dash="dot"),
                             xref="x domain", x0=PG_THRESHOLD, x1=0, y0=PG_THRESHOLD, y1=PG_THRESHOLD,
                             layer="below")
    fig_pj_avg_day.add_shape(type="rect",
                             line=dict(color="pink", width=2, dash="dot"),
                             xref="x domain", x0=JT_THRESHOLD, x1=0, y0=JT_THRESHOLD, y1=JT_THRESHOLD,
                             layer="below")


    st.plotly_chart(fig_pj_avg_day, use_container_width=True)
    ambit_pg_jt_errors = ambit_errors.iloc[:, [0, -3, -2]]
    ambit_pg_jt_errors["avg_ping"] = ambit_pg_jt_errors["avg_ping"].round(3)
    ambit_pg_jt_errors["avg_jitter"] = ambit_pg_jt_errors["avg_jitter"].round(3)
    ambit_pg_jt_errors = rename_error_columns(ambit_pg_jt_errors.set_index("metric")).T
    with st.expander("Ver métricas de error a las que está sujeta la predicción actual."):
        col1, col2 = st.columns([1, 1.5], gap='medium')
        with col1:
            if not ambit_pg_jt_errors.empty:
                st.dataframe(ambit_pg_jt_errors, use_container_width=True)
            else:
                st.markdown(
                    "<div style='text-align: center; font-size: 14px;'>No hay métricas de error disponibles para este ámbito.</div>", 
                    unsafe_allow_html=True
                )
        with col2:
            st.markdown('')
            st.markdown(
                f"""
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>Definiciones:</p>
                """, 
                unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{mae_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{mse_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{rmse_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{smape_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{coverage_info}</p>
                """, 
                unsafe_allow_html=True
            )
    #---------------------------------------------------------------------------------------------#
    st.write('#### PacketLoss 📈')
    if type(df_history.avg_packetloss) == float:
        df_history.avg_packetloss = df_history.avg_packetloss.round(2)
    df_predictions.avg_packetloss = df_predictions.avg_pre_packetloss.round(2)
    df_history['type'] = 'Reales'
    df_predictions['type'] = 'Predicción'
    df_history = df_history.rename(
        columns={'avg_packetloss': 'avg_packetloss_combined'})
    df_predictions = df_predictions.rename(
        columns={'avg_pre_packetloss': 'avg_packetloss_combined'})
    df_combined = pd.concat([df_history[['date', 'avg_packetloss_combined', 'type']],
                            df_predictions[['date', 'avg_packetloss_combined', 'type']]])
    fig_pl_avg_combined = px.line(df_combined,
                                  x="date",
                                  y="avg_packetloss_combined",
                                  color="type",
                                  template='plotly_white',
                                  color_discrete_map={
                                    'Reales': 'blue',
                                    'Predicción': 'green'},
                                  line_dash_map={
                                      'Reales': 'solid',
                                      'Predicción': 'solid'})
    fig_pl_avg_combined.update_layout(
        xaxis_title="Fecha",
        yaxis_title="Pérdida de Paquetes (%)",
    )
    fig_pl_avg_combined.add_shape(type="rect",
                             line=dict(color="gray", width=2, dash="dot"),
                             xref="x domain", x0=PL_THRESHOLD, x1=0, y0=PL_THRESHOLD, y1=PL_THRESHOLD,
                             layer="below")
    st.plotly_chart(fig_pl_avg_combined, use_container_width=True)
    ambit_pl_errors = ambit_errors.iloc[:, [0, -1]]
    ambit_pl_errors["avg_packetloss"] = ambit_pl_errors["avg_packetloss"].round(3)
    ambit_pl_errors = rename_error_columns(ambit_pl_errors.set_index("metric")).T
    with st.expander("Ver métricas de error a las que está sujeta la predicción actual."):
        col1, col2 = st.columns([1, 1.5], gap='medium')
        with col1:
            if not ambit_pl_errors.empty:
                st.dataframe(ambit_pl_errors, use_container_width=True)
            else:
                st.markdown(
                    "<div style='text-align: center; font-size: 14px;'>No hay métricas de error disponibles para este ámbito.</div>", 
                    unsafe_allow_html=True
                )
        with col2:
            st.markdown(
                f"""
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>Definiciones:</p>
                """, 
                unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{mae_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{mse_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{rmse_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{smape_info}</p>
                <p style='font-size: 12px; margin: 0.5; line-height: 0;'>{coverage_info}</p>
                """, 
                unsafe_allow_html=True
            )

def click_button():
    st.session_state.clicked = True


month_filter = st.sidebar.selectbox(
    'Seleccione Mes',  db.get_predict_months()['date'].unique())
selected_filters = []
ambito_filter = st.sidebar.selectbox('Ambito', ambitos)
selected_filters.append(ambito_filter)

month_names = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
               "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

my_months = pd.to_datetime(db.get_predict_months()['date'].unique())
oldest_date = min(my_months)
older_month = (oldest_date - relativedelta(months=1)).strftime('%Y-%m')
older_month_dt = datetime.strptime(older_month, '%Y-%m')
first_older_month = (
    older_month_dt - relativedelta(months=2)).strftime('%Y-%m')
date_ini = f"{first_older_month}-01"

if 'clicked' not in st.session_state:
    df_pred = db.get_regulatory_prediction(month_filter)
    ambit_errors = db.get_error_metrics_ambit(ambito_filter, "")
    show_summary_prediction(df_pred, ambit_errors)
    st.session_state.clicked = False

if ambito_filter == 'Municipal':
    df_mpio = db.get_ambit_filter_list('medux_x', ambito_filter)
    df_mpio['new_mpio'] = df_mpio['municipio'] + ' - ' + df_mpio['dpto_name']
    mpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_mpio.new_mpio.unique()))
    selected_filters.append(mpio_filter)
    df_quarter = db.get_quarter_summary(
        ambito_filter, mpio_filter, date_ini)
elif ambito_filter == 'Localidad':
    df_locd = db.get_ambit_filter_list('medux_x', ambito_filter)
    mpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_locd.municipio.unique()))
    locd_filter = st.sidebar.selectbox('Localidad', list(
        df_locd[df_locd.municipio == mpio_filter].localidad.unique()))
    selected_filters.append(mpio_filter)
    selected_filters.append(locd_filter)

    df_quarter = db.get_quarter_summary(
        ambito_filter, locd_filter.split(' - ')[1], date_ini)
elif ambito_filter == 'Resto de departamento':
    df_rdpto = db.get_ambit_filter_list('medux_x', ambito_filter)
    depto_filter = st.sidebar.selectbox(
        'Departamento', list(df_rdpto.departamento.unique()))
    selected_filters.append(depto_filter)

    df_quarter = db.get_quarter_summary(
        ambito_filter, depto_filter, date_ini)
elif ambito_filter == 'Resto de municipio':
    df_rmpio = db.get_ambit_filter_list('medux_x', ambito_filter)
    rmpio_filter = st.sidebar.selectbox(
        'Municipio', list(df_rmpio.municipio.unique()))
    selected_filters.append(rmpio_filter)
    df_quarter = db.get_quarter_summary(
        ambito_filter, rmpio_filter, date_ini)
elif ambito_filter == 'Zona satelital':
    df_satel = db.get_ambit_filter_list('medux_x', ambito_filter)
    satel_filter = st.sidebar.selectbox(
        'Departamento', list(df_satel.municipio.unique()))
    selected_filters.append(satel_filter)
    df_satel = db.get_ambit_filter_list('medux_x', ambito_filter)
    satel_filter = st.sidebar.selectbox(
        'Departamento', list(df_satel.municipio.unique()))
    selected_filters.append(satel_filter)

st.sidebar.button('Filtrar', on_click=click_button)

make_sidebar_down()

if st.session_state.clicked:
    if ambito_filter == 'Todos':
        df_pred = db.get_regulatory_prediction(month_filter)
        ambit_errors = db.get_error_metrics_ambit(ambito_filter, "")
        show_summary_prediction(df_pred, ambit_errors)
    elif ambito_filter == 'Municipal':
        df = db.get_ambit_regulatory_prediction(ambito_filter, mpio_filter)
        df_history = db.get_ambit_summary_model(ambito_filter, mpio_filter)
        df_predictions = db.get_ambit_prediction(ambito_filter, mpio_filter)
        ambit_errors = db.get_error_metrics_ambit(ambito_filter, mpio_filter)
        show_ambit_prediction(df, df_history, df_predictions, ambito_filter, ambit_errors)
    elif ambito_filter == 'Localidad':
        df = db.get_ambit_regulatory_prediction(
            ambito_filter, locd_filter.split(' - ')[1])
        df_history = db.get_ambit_summary_model(
            ambito_filter, locd_filter.split(' - ')[1])
        df_predictions = db.get_ambit_prediction(
            ambito_filter, locd_filter.split(' - ')[1])
        ambit_errors = db.get_error_metrics_ambit(ambito_filter, locd_filter.split(' - ')[1])
        show_ambit_prediction(df, df_history, df_predictions, ambito_filter, ambit_errors)
    elif ambito_filter == 'Resto de departamento':
        df = db.get_ambit_regulatory_prediction(ambito_filter, depto_filter)
        df_history = db.get_ambit_summary_model(ambito_filter, depto_filter)
        df_predictions = db.get_ambit_prediction(ambito_filter, depto_filter)
        ambit_errors = db.get_error_metrics_ambit(ambito_filter, depto_filter)
        show_ambit_prediction(df, df_history, df_predictions, ambito_filter, ambit_errors)
    elif ambito_filter == 'Resto de municipio':
        df = db.get_ambit_regulatory_prediction(ambito_filter, rmpio_filter)
        df_history = db.get_ambit_summary_model(ambito_filter, rmpio_filter)
        df_predictions = db.get_ambit_prediction(ambito_filter, rmpio_filter)
        ambit_errors = db.get_error_metrics_ambit(ambito_filter, rmpio_filter)
        show_ambit_prediction(df, df_history, df_predictions, ambito_filter, ambit_errors)
    st.session_state.clicked = False
