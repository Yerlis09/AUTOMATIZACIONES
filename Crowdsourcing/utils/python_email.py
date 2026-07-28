import os
import smtplib
from email.message import EmailMessage
# Import formataddr for formatting sender and recipient details
from email.utils import formataddr

from io import BytesIO
from datetime import datetime
import pandas as pd
import numpy as np
import locale
import zipfile
import tempfile
import xlwt

import config as cfg
import utils.database as db


month_names = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
               "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

THRESHOLD_RISK = 0.2
DL_THRESHOLD = 5
UL_THRESHOLD = 2.6
JT_THRESHOLD = 50
PG_THRESHOLD = 100
PL_THRESHOLD = 5

def style_table(df):
    return df.style.set_table_styles([
        {'selector': 'thead th', 'props': [('background-color', '#0066FF'), ('color', 'white'), ('font-weight', 'bold')]},
        {'selector': 'tbody tr:nth-child(even)', 'props': [('background-color', '#f3f3f3')]},
        {'selector': 'tbody tr:nth-child(odd)', 'props': [('background-color', 'white')]},
        {'selector': 'tbody tr:last-child', 'props': [('border-bottom', '2px solid #dddddd')]},
        {'selector': 'table', 'props': [('border-collapse', 'collapse'), ('min-width', '400px')]},
        {'selector': 'th, td', 'props': [('padding', '12px 15px'), ('text-align', 'center'), ('border', '1px solid #dddddd')]},
    ]).to_html()


def convert_df_to_excel(df_data):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:  # pylint: disable=abstract-class-instantiated
        df_data.to_excel(writer, sheet_name='Sheet1', index=False)
    output.seek(0)  # Rewind the buffer to the beginning
    return output.getvalue()


import xlwings as xw


def convert_df_to_excel_aux(df_data):
    """Convierte el DataFrame a formato XLSX en memoria"""
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df_data.to_excel(writer, sheet_name='Sheet1', index=False)
    output.seek(0)
    return output

def convert_xlsx_to_xlsb(xlsx_data):
    """Convierte el archivo XLSX en memoria a formato XLSB en memoria"""
    # Abre el archivo XLSX desde BytesIO
    with xw.App(visible=False) as app:
        # Crear un libro de trabajo temporal en Excel
        wb = app.books.open(BytesIO(xlsx_data))
        # Crear un buffer en memoria para el archivo XLSB
        output_xlsb = BytesIO()
        # Guardar como XLSB en el buffer de memoria
        wb.save(output_xlsb, file_format='xlsb')
        wb.close()

        # Rewind to the start of the file to read it
        output_xlsb.seek(0)
        return output_xlsb.getvalue()
    # Número máximo de filas por archivo .xls
    max_rows = 65536
    output_files = []

    # Dividir el DataFrame en partes más pequeñas
    for start_row in range(0, len(df_data), max_rows):
        end_row = min(start_row + max_rows, len(df_data))
        df_chunk = df_data.iloc[start_row:end_row]

        output = BytesIO()

        # Crear un libro de Excel en formato .xls
        workbook = xlwt.Workbook()
        sheet = workbook.add_sheet('Sheet1')

        # Escribir los encabezados
        for col_idx, col_name in enumerate(df_chunk.columns):
            sheet.write(0, col_idx, col_name)

        # Escribir los datos del DataFrame, reemplazando NaN por None
        for row_idx, row in df_chunk.iterrows():
            for col_idx, value in enumerate(row):
                if pd.isna(value):
                    value = None
                sheet.write(row_idx + 1, col_idx, value)

        # Guardar el archivo en memoria
        workbook.save(output)
        output.seek(0)

        output_files.append(output.getvalue())

    # Devuelvo una lista de archivos en formato .xls
    return output_files


def compress_excel_from_bytes(excel_bytes, base_filename="reporte"):
    with tempfile.TemporaryDirectory() as tmpdir:
        # Guardar Excel temporalmente
        excel_path = os.path.join(tmpdir, f"{base_filename}.xlsx")
        with open(excel_path, "wb") as f:
            f.write(excel_bytes)

        # Comprimir a ZIP
        zip_path = os.path.join(tmpdir, f"{base_filename}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(excel_path, arcname=f"{base_filename}.xlsx")

        # Leer ZIP resultante
        with open(zip_path, "rb") as f:
            zip_bytes = f.read()

    return zip_bytes

def date_to_words(input_date):
    input_day = input_date.day
    input_month = month_names[input_date.month - 1]
    input_year = input_date.year
    return f"{input_day} de {input_month} de {input_year}"


def get_month_year(fecha):
    try:
        locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')
    except locale.Error:
        try:
            locale.setlocale(locale.LC_TIME, 'Spanish_Spain')
        except locale.Error:
            pass
    month_name = fecha.strftime('%B').lower()
    year = fecha.strftime('%Y')
    return f"{month_name}_{year}"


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


def get_summary_table_pred(df_summary, month):
    df_summary = df_summary[df_summary['fecha'] == month]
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
    #df_summary_count['incumplimiento'] = df_summary_count['DL_incumple'] | df_summary_count['UL_incumple'] | df_summary_count['PG_incumple'] | df_summary_count['JT_incumple'] | df_summary_count['PL_incumple']
    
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
    ).reset_index()
    result = result.rename(columns={'cantidad_total': 'Cantidad Ámbitos', 'cantidad_incumplen': 'Cantidad Incumplimientos',
                                    'DL_incumple': 'Incumplimiento Thp DL', 'UL_incumple': 'Incumplimiento Thp UL',
                                    'PG_incumple': 'Incumplimiento Ping', 'JT_incumple': 'Incumplimiento Jitter',
                                    'PL_incumple': 'Incumplimiento Packetloss'})
    excel_data_real = convert_df_to_excel(df_summary)
    max_date = df_summary['Fecha'].max()
    return result, excel_data_real, max_date


def get_summary_table_real(df_summary):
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
    #df_summary_count['incumplimiento'] = df_summary_count['DL_incumple'] | df_summary_count['UL_incumple'] | df_summary_count['PG_incumple'] | df_summary_count['JT_incumple'] | df_summary_count['PL_incumple']
    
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
        PL_incumple=('PL_incumple', 'sum')
    ).reset_index()
    result = result.rename(columns={'cantidad_total': 'Cantidad Ámbitos', 'cantidad_incumplen': 'Cantidad Incumplimientos',
                                    'DL_incumple': 'Incumplimiento Thp DL', 'UL_incumple': 'Incumplimiento Thp UL',
                                    'PG_incumple': 'Incumplimiento Ping', 'JT_incumple': 'Incumplimiento Jitter',
                                    'PL_incumple': 'Incumplimiento Packetloss'})
    excel_data_real = convert_df_to_excel(df_summary)
    max_date = df_summary['Fecha'].max()
    return result, excel_data_real, max_date


def get_summary_table_sectors(df_summary, date):
    excel_data_sectors = convert_df_to_excel_aux(df_summary)
    #excel_data_sectors = convert_xlsx_to_xlsb(excel_data_sectors)

    df_filtered_copy = df_summary.copy()
    numeric_cols = ['dpto_code', 'dpto_mpio_code', 'locd_code']
    text_cols = ['dpto_name', 'mpio_name', 'locd_name', 'scope', 'subscope']
    df_filtered_copy[numeric_cols] = df_filtered_copy[numeric_cols].fillna(-1)
    df_filtered_copy[text_cols] = df_filtered_copy[text_cols].fillna('Z_SIN_DATO')
    result = df_filtered_copy.rename(columns={'dpto_code': 'Código Departamento', 'dpto_name': 'Departamento',
                                    'dpto_mpio_code': 'Código Municipio', 'mpio_name': 'Municipio', 
                                    'locd_code': 'Código Localidad','locd_name': 'Localidad',
                                    'scope': 'Scope', 'subscope': 'Subscope',
                                    'lteenbid': 'Estación', 'ltesectorid': 'Sector ID', 'cellid': 'Celda',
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
                   'Scope', 'Subscope', 'Estación', 'Sector ID', 'Celda', 'Cantidad de muestras', 'Total por ámbito', 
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
    text_cols = ['Departamento', 'Municipio', 'Localidad', 'Scope', 'Subscope']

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
                        'Sector ID',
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
                        'Sector ID',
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
                        'Sector ID',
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
                        'Sector ID',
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
                        'Sector ID',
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
                        'Sector ID',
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
    
    df_scopes_list = []

    for scope in scopes:
        df_scope = result[scope['filter']].copy()
        df_scope = df_scope[scope['columns']]
        df_scopes_list.append(df_scope)
        #print(df_scope)
    
    df_scopes_0 = top_10_kpi_violations(df_scopes_list[0])
    df_scopes_1 = top_10_kpi_violations(df_scopes_list[1])
    df_scopes_2 = top_10_kpi_violations(df_scopes_list[2])
    df_scopes_3 = top_10_kpi_violations(df_scopes_list[3])
    df_scopes_4 = top_10_kpi_violations(df_scopes_list[4])
    df_scopes_5 = top_10_kpi_violations(df_scopes_list[5])

    return df_scopes_0, df_scopes_1, df_scopes_2, df_scopes_3, df_scopes_4, df_scopes_5, excel_data_sectors, date


def top_10_kpi_violations(df):
    # Limpieza de nombres de columnas
    df.columns = df.columns.str.strip()

    # Separamos columnas fijas y columnas de KPI
    kpi_columns = df.columns[-10:]
    fixed_columns = df.columns[:-10].tolist()

    # Extraemos base de KPIs
    kpi_names = set()
    for col in kpi_columns:
        for prefix in ["Muestras incumpliendo", "Porcentaje Incump."]:
            if col.startswith(prefix):
                base = col.replace(prefix, "").strip()
                kpi_names.add(base)
    kpi_names = list(kpi_names)

    # Creamos lista para guardar los dataframes
    unified_rows = []

    for kpi in kpi_names:
        col_muestras = f"Muestras incumpliendo {kpi}"
        col_porcentaje = f"Porcentaje Incump. {kpi}"

        if col_muestras not in df.columns or col_porcentaje not in df.columns:
            continue  # omitimos si no están ambas

        # Extraemos subset y renombramos
        subset = df[fixed_columns + [col_muestras, col_porcentaje]].copy()
        subset["Muestras incumpliendo"] = subset[col_muestras]
        subset["Porcentaje Incump."] = subset[col_porcentaje]
        subset["KPI"] = kpi

        # Eliminamos columnas originales específicas de ese KPI
        subset = subset.drop(columns=[col_muestras, col_porcentaje])

        # Guardamos
        unified_rows.append(subset)

    # Unimos todos
    df_unificado = pd.concat(unified_rows, ignore_index=True)

    # Ordenamos por Porcentaje Incump.
    df_sorted = df_unificado.sort_values(by="Porcentaje Incump.", ascending=False)

    # Top 10
    df_top_10 = df_sorted.head(10)

    return df_top_10

    

def send_email(html_real_table, attachment_data_real, attachment_date_real, html_pred_table, attachment_data_pred, attachment_date_pred, html_table_sectors_0, html_table_sectors_1, html_table_sectors_2, html_table_sectors_3, html_table_sectors_4, html_table_sectors_5, attachment_data_sectors, attachment_date_sectors):
    # Format sender with display name
    sender_formatted = formataddr((cfg.EMAIL_SENDER_NAME, cfg.EMAIL_SENDER))
    #recipients = cfg.cumplimiento_red + cfg.rf_bogota + cfg.rf_costa + cfg.rf_noroccidente + cfg.rf_nororiente + \
    #    cfg.rf_suroccidente + cfg.rf_suroriente
    recipients = cfg.recipients
    cc_recipients = cfg.cc_recipients

    msg = EmailMessage()
    msg['Subject'] = "Dashboard Cumplimiento Indicadores MinTIC Calidad Móvil"
    msg['From'] = sender_formatted  # Set the formatted sender
    msg['To'] = ', '.join(recipients)
    msg['Cc'] = ', '.join(cc_recipients)

    msg.set_content(f"""Buen día.

    A continuación se presentarán dos tablas con relación a la información obtenida a través de Crowdsourcing: 
                    
    En la primera tabla se presenta la cantidad de ámbitos en situación de incumplimiento de algún KPI, según el cálculo regulatorio de los datos reales correspondiente al {date_to_words(attachment_date_real)}.

    En la segunda tabla se presentan los resultados de las predicciones hasta el {date_to_words(attachment_date_pred)}.

    Reporte Cumplimiento Regulatorio
    Datos reales, {date_to_words(attachment_date_real)}
    Datos de la predicción, {date_to_words(attachment_date_pred)}

    Resumen Reporte de Sectores, ámbito municipal, {date_to_words(attachment_date_sectors)}

    Adicionalmente, se adjuntan dos archivos de Excel con la información correspondiente a cada uno de los ámbitos, uno para datos reales y otro para los datos de la predicción.
    IMPORTANTE: Este reporte no es el mismo T2.6 que Medux genera para el envio al MinTIC, pero es similar, ya que es generado con la información descargada directamente de Medux.
    
    Para conocer información más detallada, por favor ingrese al Dashboard de Crowdsourcing a través del siguiente enlace: http://10.203.222.115:8501/
    Para ver el reporte T2.6 generado por Medux, por favor dirigirse a https://portal-co.medux.app/telefonica/dashboards
        
    Cordial saludo,
    Automatización AIOPs Red Calidad O&M
    
    ** ESTE ES UN MENSAJE GENERADO AUTOMÁTICAMENTE **""")

    msg.add_alternative(f"""
    <style>
        .body {{
            font-family: Arial, sans-serif;
            line-height: 1.5;
            margin: 20px;
        }}
        .p {{
            margin: 10px 0;
        }}
        .strong {{
            color: #0056b3;
        }}
        .styled-table {{
            margin: 25px 0;
            font-size: 0.9em;
            font-family: Arial, sans-serif;
            min-width: 600px;
            border: 1px solid #888888;
            text-align: center;
            vertical-align: middle;
            border-collapse: collapse;  /* Eliminar espacio entre bordes de celdas */
        }}
        .styled-table thead tr {{
            background-color: #0066FF;  /* Azul Telefónica */
            color: #ffffff;  
            font-weight: bold;
            border: 1px solid #888888;
        }}
        .styled-table th, .styled-table td {{
            padding: 8px 10px;
            border: 1px solid #888888;
            text-align: center;  
        }}
        .styled-table tbody tr {{
            background-color: #ffffff;
            border: 1px solid #888888;
        }}
        .styled-table tbody tr:nth-of-type(even) {{
            background-color: #f9f9f9;
        }}
        .styled-table tbody tr:last-of-type {{
            border-bottom: 2px solid #888888;
        }}
        .link {{
            color: #0066FF;
            text-decoration: none;
            font-weight: bold;
        }}
        .link:hover {{
            text-decoration: underline;
        }}
    </style>      

    <div>
        <p>
        Buen día.
        </p>
        <p>
        A continuación se presentarán dos tablas con relación a la información obtenida a través de Crowdsourcing:  
        </p>
        <p>
        En la primera tabla se presenta la cantidad de ámbitos en situación de incumplimiento de algún KPI, según el cálculo regulatorio de los datos reales correspondiente al {date_to_words(attachment_date_real)}.
        </p>
        <p>
        En la segunda tabla se presentan los resultados de las predicciones hasta el {date_to_words(attachment_date_pred)}.
        </p>
    </div>    
    <div>
        <h3>Reporte Cumplimiento Regulatorio</h3>
        <h4>Datos reales, {date_to_words(attachment_date_real)}</h4>
        {html_real_table}
        <h4>Datos de la predicción, {date_to_words(attachment_date_pred)}</h4>
        {html_pred_table}
    </div>
    <div>
        <h3>Reporte de Sectores, {date_to_words(attachment_date_sectors)}</h3>
        <h4>Municipal</h4>
        {html_table_sectors_0}
        <h4>Localidad</h4>
        {html_table_sectors_1}     
        <h4>Resto de municipio</h4>
        {html_table_sectors_2}   
        <h4>Resto de departamento</h4>
        {html_table_sectors_3}  
        <h4>Zona Satelital</h4>
        {html_table_sectors_4}  
        <h4>Ninguno</h4>
        {html_table_sectors_5}  
    </div>
    <div>
        <p>Adicionalmente, se adjuntan dos archivos de Excel con la información correspondiente a cada uno de los ámbitos, uno para datos reales y otro para los datos de la predicción.<br>
        <br>IMPORTANTE: Este reporte no es el mismo T2.6 que Medux genera para el envio al MinTIC, pero es similar, ya que es generado con la información descargada directamente de Medux.<br>
        <br>Para conocer información más detallada, por favor ingrese al
        <a href="http://10.203.222.115:8501/" class="link" target="_blank">Dashboard de Crowdsourcing</a>.<br>
        Para ver el reporte T2.6 generado por Medux, por favor dirigirse a <a href="https://portal-co.medux.app/telefonica/dashboards" class="link" target="_blank">Portal Medux Dashboards</a>
        </p>
        <br>
        <p>Cordial saludo,</p>
        <p><strong>Automatización AIOPs Red Calidad O&M</strong><br>
        <br>** ESTE ES UN MENSAJE GENERADO AUTOMÁTICAMENTE **
    </div>
    """, subtype='html')

    msg.add_attachment(
        attachment_data_real,  
        maintype='application',
        subtype='vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        filename=f"calculo_regulatorio_{attachment_date_real.strftime('%d_%m_%y')}.xlsx"
    )

    msg.add_attachment(
        attachment_data_pred, 
        maintype='application',
        subtype='vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        filename=f"prediccion_calculo_regulatorio_{attachment_date_pred.strftime('%d_%m_%y')}.xlsx"
    )

    #msg.add_attachment(
        #compress_excel_from_bytes(attachment_data_sectors),  
        #attachment_data_sectors,
        #maintype='application',
        #subtype='vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        #filename=f"reporte_sectores_{attachment_date_sectors.strftime('%d_%m_%y')}.xlsx"
    #)

    with smtplib.SMTP(cfg.EMAIL_HOST, cfg.EMAIL_PORT) as s:
        s.send_message(msg)


if __name__ == '__main__':

    now = datetime.now()
    year = now.year
    previous_month = (now.month - 2) % 12 or 12
    year_ini = now.year if now.month > 2 else now.year - 1
    month_ini = previous_month
    date_ini = f"{year_ini}-{month_ini:02d}-01"
    
    predict_month = db.get_predict_months().max()
    earlier_predict_month = predict_month['date']

    df_real = db.get_ambit_summary_compliance(date_ini)
    df_pred = db.get_regulatory_prediction(earlier_predict_month)

    summary_table_real, excel_data_real, act_date_real = get_summary_table_real(df_real)
    summary_table_pred, excel_data_pred, act_date_pred = get_summary_table_pred(df_pred, earlier_predict_month)

    html_table_read = summary_table_real.to_html(index=False, classes='styled-table', border=0, header=True)
    html_table_pred = summary_table_pred.to_html(index=False, classes='styled-table', border=0, header=True)
    
    send_email(html_table_read, excel_data_real, act_date_real, html_table_pred, excel_data_pred, act_date_pred)
