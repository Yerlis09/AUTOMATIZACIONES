import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
import logging

# To decrypt credentials
from utils.decrypt import decrypt


# Create a database connection
engine = create_engine(
    f'postgresql://{decrypt(st.secrets.db_credentials_interferencias.DB_USER)}:{decrypt(st.secrets.db_credentials_interferencias.DB_PASSWORD)}@{st.secrets.db_credentials_interferencias.HOST}:{st.secrets.db_credentials_interferencias.PORT}/{st.secrets.db_credentials_interferencias.DATABASE}')


month_names = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
               "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def get_predict_months():
    sql_query = """
        SELECT DISTINCT("date")
        FROM medux_x.regulatory_prediction
        ORDER BY "date" ASC;"""

    # Ejecutar la consulta y devolver los resultados como un DataFrame.
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    return df_query


# def get_regulatory_prediction(month_ini):
#     sql_query = f"""
#         SELECT "date" as fecha,
#             dpto_code,
#             dpto_name,
#             dpto_mpio_code,
#             mpio_name,
#             locd_code,
#             locd_name,
#             "scope",
#             subscope,
#             avg_pre_downloadspeed as quarter_avg_dl,
#             avg_pre_uploadspeed as quarter_avg_ul,
#             avg_pre_ping as quarter_avg_pg,
#             avg_pre_jitter as quarter_avg_jt,
#             avg_pre_packetloss as quarter_avg_pl
#         FROM medux_x.regulatory_prediction
#         WHERE "date" = '{month_ini}';"""

#     # Ejecutar la consulta y devolver los resultados como un DataFrame.
#     with engine.connect() as conn:
#         df_query = pd.read_sql_query(sql_query, conn)

#     return df_query

def get_regulatory_prediction(month_ini):
    sql_query = f"""
        SELECT "date" as fecha,
            dpto_code,
            dpto_name,
            dpto_mpio_code,
            mpio_name,
            locd_code,
            locd_name,
            "scope",
            subscope,
            avg_pre_downloadspeed as quarter_avg_dl,
            avg_pre_uploadspeed as quarter_avg_ul,
            avg_pre_ping as quarter_avg_pg,
            avg_pre_jitter as quarter_avg_jt,
            avg_pre_packetloss as quarter_avg_pl,
            pct_change_downloadspeed,
            pct_change_uploadspeed,
            pct_change_ping,
            pct_change_jitter,
            pct_change_packetloss
        FROM medux_x.regulatory_prediction
        WHERE "date" = '{month_ini}';"""

    # Ejecutar la consulta y devolver los resultados como un DataFrame.
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    return df_query


def get_ambit_prediction(ambit, ambit_name):
    # Define the SQL query templates
    query_templates = {
        'Municipal': """
            SELECT date, dpto_name, mpio_name, avg_pre_downloadspeed, avg_pre_uploadspeed, avg_pre_ping, avg_pre_jitter, avg_pre_packetloss
            FROM medux_x.prediction
            WHERE scope = 'Municipal' AND
                  subscope IS NULL AND 
                  mpio_name = '{}' AND
                  dpto_name = '{}'
            ORDER BY date;""",

        'Localidad': """
            SELECT date, dpto_name, mpio_name, locd_name, avg_pre_downloadspeed, avg_pre_uploadspeed, avg_pre_ping, avg_pre_jitter, avg_pre_packetloss
            FROM medux_x.prediction
            WHERE scope = 'Municipal' AND
                  subscope = 'Localidad' AND
                  locd_code = '{}'
            ORDER BY date;""",

        'Resto de departamento': """
            SELECT date, dpto_name, avg_pre_downloadspeed, avg_pre_uploadspeed, avg_pre_ping, avg_pre_jitter, avg_pre_packetloss
            FROM medux_x.prediction
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND
                  dpto_name = '{}'
            ORDER BY date;""",

        'Resto de municipio': """
            SELECT date, dpto_name, mpio_name, avg_pre_downloadspeed, avg_pre_uploadspeed, avg_pre_ping, avg_pre_jitter, avg_pre_packetloss
            FROM medux_x.prediction
            WHERE scope = 'Municipal' AND
                  subscope = 'Resto de municipio' AND
                  mpio_name = '{}'
            ORDER BY date;"""
    }

    # Special handling for 'Municipal' ambit with specific ambit_name
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        ambit_params = ('PIENDAMÓ - TUNÍA', 'CAUCA')
    elif ambit == 'Municipal':
        ambit_params = tuple(ambit_name.split(' - '))
    else:
        ambit_params = (ambit_name,)

    # Select the appropriate query template
    sql_query_template = query_templates.get(ambit)
    if sql_query_template is None:
        raise ValueError(f"Invalid ambit value: {ambit}")

    # Format the SQL query with parameters
    sql_query = sql_query_template.format(*ambit_params)

    # Execute the query and return the result as a DataFrame
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    return df_query


def get_ambit_regulatory_prediction(ambit, ambit_name):
    # Define the SQL query templates
    query_templates = {
        'Municipal': """
            SELECT date, dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope,
            avg_pre_downloadspeed, 
            avg_pre_uploadspeed,
            avg_pre_ping, 
            avg_pre_jitter, 
            avg_pre_packetloss,
            pct_change_downloadspeed,
            pct_change_uploadspeed,
            pct_change_ping,
            pct_change_jitter,
            pct_change_packetloss
            FROM medux_x.regulatory_prediction
            WHERE scope = 'Municipal' AND
                  subscope IS NULL AND 
                  mpio_name = '{}' AND
                  dpto_name = '{}'
            ORDER BY date;""",

        'Localidad': """
            SELECT date, dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope,
            avg_pre_downloadspeed, 
            avg_pre_uploadspeed,
            avg_pre_ping, 
            avg_pre_jitter, 
            avg_pre_packetloss,
            pct_change_downloadspeed,
            pct_change_uploadspeed,
            pct_change_ping,
            pct_change_jitter,
            pct_change_packetloss
            FROM medux_x.regulatory_prediction
            WHERE scope = 'Municipal' AND
                  subscope = 'Localidad' AND
                  locd_code = '{}'
            ORDER BY date;""",

        'Resto de departamento': """
            SELECT date, dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope,
            avg_pre_downloadspeed, 
            avg_pre_uploadspeed, 
            avg_pre_ping, 
            avg_pre_jitter, 
            avg_pre_packetloss,
            pct_change_downloadspeed,
            pct_change_uploadspeed,
            pct_change_ping,
            pct_change_jitter,
            pct_change_packetloss
            FROM medux_x.regulatory_prediction
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND
                  dpto_name = '{}'
            ORDER BY date;""",

        'Resto de municipio': """
            SELECT date, dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope,
            avg_pre_downloadspeed, 
            avg_pre_uploadspeed, 
            avg_pre_ping, 
            avg_pre_jitter, 
            avg_pre_packetloss,
            pct_change_downloadspeed,
            pct_change_uploadspeed,
            pct_change_ping,
            pct_change_jitter,
            pct_change_packetloss
            FROM medux_x.regulatory_prediction
            WHERE scope = 'Municipal' AND
                  subscope = 'Resto de municipio' AND
                  mpio_name = '{}'
            ORDER BY date;"""
    }

    # Special handling for 'Municipal' ambit with specific ambit_name
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        ambit_params = ('PIENDAMÓ - TUNÍA', 'CAUCA')
    elif ambit == 'Municipal':
        ambit_params = tuple(ambit_name.split(' - '))
    else:
        ambit_params = (ambit_name,)

    # Select the appropriate query template
    sql_query_template = query_templates.get(ambit)
    if sql_query_template is None:
        raise ValueError(f"Invalid ambit value: {ambit}")

    # Format the SQL query with parameters
    sql_query = sql_query_template.format(*ambit_params)

    # Execute the query and return the result as a DataFrame
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    return df_query


def get_ambit_filter_list(schema, ambito):
    # Define the queries in a dictionary mapping to their respective 'ambito' values
    queries = {
        'Municipal': f"""
            SELECT DISTINCT(mpio_name) AS Municipio, dpto_name
            FROM {schema}.ambit_summary
            WHERE scope = 'Municipal' and subscope IS NULL
            ORDER BY mpio_name;""",
        'Localidad': f"""
            SELECT DISTINCT (CONCAT(locd_name, ' - ', locd_code)) AS Localidad,
                mpio_name As Municipio,
                dpto_name AS Departamento
            FROM {schema}.ambit_summary
            WHERE scope = 'Municipal' AND subscope = 'Localidad'
            ORDER BY mpio_name;""",
        'Resto de departamento': f"""
            SELECT DISTINCT (dpto_name) AS Departamento
            FROM {schema}.ambit_summary
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL)
            ORDER BY dpto_name;""",
        'Resto de municipio': f"""
            SELECT DISTINCT (mpio_name) AS Municipio
            FROM {schema}.ambit_summary
            WHERE scope = 'Municipal' AND subscope = 'Resto de municipio'
            ORDER BY mpio_name;""",
        'Zona satelital': f"""
            SELECT DISTINCT (mpio_name) AS Municipio, dpto_name,subscope
            FROM {schema}.ambit_summary
            WHERE scope = 'Zona satelital'
            ORDER BY dpto_name, mpio_name, subscope;""",
    }

    # Retrieve the appropriate query based on the 'ambito' value
    query = queries.get(ambito)

    # Raise an error if 'ambito' is invalid
    if query is None:
        raise ValueError(f"Invalid ambito value: {ambito}")

    # Execute the query and return the result as a DataFrame
    with engine.connect() as conn:
        return pd.read_sql_query(query, conn)


def check_and_add_column(df, columns):
    for column_name in columns:
        if column_name not in df.columns:
            df[column_name] = "No data"


def get_summary():
    # SQL query to retrieve data from the "records_summary" table
    sql_query = "SELECT * FROM medux.records_summary;"
    # Execute the query and retrieve data into a Pandas DataFrame
    df = pd.read_sql_query(sql_query, engine.connect())
    return df


def get_ambit_summary_medux(ambit, ambit_name):
    munic = None
    depto = None
    # Special handling for specific case
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        munic = 'PIENDAMÓ - TUNÍA'
        depto = 'CAUCA'
    elif ambit == 'Municipal':
        munic, depto = ambit_name.split(' - ')

    # Define the SQL queries in a dictionary
    queries = {
        'Municipal': f"""
            SELECT date, dpto_name, mpio_name, dpto_mpio_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope IS NULL AND 
                  mpio_name = '{munic}' AND
                  dpto_name = '{depto}'
            ORDER BY date;""",
        'Localidad': f"""
            SELECT date, dpto_name, mpio_name, locd_name, locd_code, scope, subscope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope = 'Localidad' AND
                  locd_code = '{ambit_name}'
            ORDER BY date;""",
        'Resto de departamento': f"""
            SELECT date, dpto_name, dpto_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux.ambit_summary
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND
                  dpto_name = '{ambit_name}'
            ORDER BY date;""",
        'Resto de municipio': f"""
            SELECT date, dpto_name, mpio_name, dpto_mpio_code, scope, subscope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope = 'Resto de municipio' AND
                  mpio_name = '{ambit_name}'
            ORDER BY date;""",
        'Zona satelital': f"""
            SELECT date, dpto_name, dpto_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux.ambit_summary
            WHERE scope = 'Zona satelital'
                  dpto_name = '{ambit_name}'
            ORDER BY date;""",
    }

    # Retrieve the appropriate SQL query based on the 'ambit' value
    sql_query = queries.get(ambit)

    # Raise an error if 'ambit' is invalid
    if sql_query is None:
        raise ValueError(f"Invalid ambit value: {ambit}")

    # Execute the query and retrieve data into a Pandas DataFrame
    with engine.connect() as conn:
        df = pd.read_sql_query(sql_query, conn)

    return df


def get_months(database):
    # Define the base SQL query
    base_query = """
        SELECT DISTINCT DATE_PART('month', date) AS month, DATE_PART('year', date) AS year
        FROM {}.{}
        ORDER BY year DESC, month DESC;
    """

    # Determine the table based on the database
    if database == 'medux':
        table_name = "medux.records_summary"
    else:
        table_name = "medux_x.ambit_summary"

    # Format the query with the appropriate table name
    sql_query = base_query.format(*table_name.split('.'))

    # Execute the query and retrieve distinct months
    with engine.connect() as conn:
        result = conn.execute(text(sql_query))
        distinct_months = result.fetchall()

    # Create a list of Spanish month names
    months = [
        f'{month_names[int(month[0]) - 1]}_{int(month[1])}' for month in distinct_months]

    return months


# VERIFICAR SI SE USA EN LA NUEVA PAGINA DE AMBITOS


def get_mpios(month):
    # SQL query to retrieve distinct months from the "records_summary" table
    sql_query = f"""
    SELECT DISTINCT mpio_name
    FROM medux.{month};"""

    # Execute the query and retrieve distinct months
    with engine.connect() as conn:
        result = conn.execute(text(sql_query))
        distinct_mpios = result.fetchall()

    return [record[0] for record in distinct_mpios]


def get_records(table):
    sql_query = f"""
    SELECT 
        dpto_code,
        dpto_name,
        dpto_mpio_code,
        mpio_name,
        locd_code,
        locd_name,
        scope,
        subscope,
        lteenbid,
        ltesectorid,
        cellid,

        AVG(downloadspeed) AS avg_downloadspeed,
        AVG(uploadspeed) AS avg_uploadspeed,
        AVG(ping) AS avg_ping,
        AVG(jitter) AS avg_jitter,
        AVG(packetloss) AS avg_packetloss,

        COUNT(*) AS sample_count, 
        
        SUM(CASE WHEN downloadspeed < 5 THEN 1 ELSE 0 END) AS low_download_count, 
        SUM(CASE WHEN uploadspeed < 2.6 THEN 1 ELSE 0 END) AS low_upload_count, 
        SUM(CASE WHEN ping > 100 THEN 1 ELSE 0 END) AS high_ping_count, 
        SUM(CASE WHEN jitter > 50 THEN 1 ELSE 0 END) AS high_jitter_count, 
        SUM(CASE WHEN packetloss > 5 THEN 1 ELSE 0 END) AS high_packetloss_count,

        SUM(COUNT(*)) OVER(
            PARTITION BY dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope
        ) AS total_samples_per_ambit,

        (100.0 * SUM(CASE WHEN downloadspeed < 5 THEN 1 ELSE 0 END))  /NULLIF(SUM(COUNT(*)) OVER(
            PARTITION BY dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope
        ), 0) AS pct_low_download_vs_ambit,

        (100.0 * SUM(CASE WHEN uploadspeed < 2.6 THEN 1 ELSE 0 END)) / NULLIF(SUM(COUNT(*)) OVER(
            PARTITION BY dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope
        ), 0) AS pct_low_upload_vs_ambit,

        (100.0 * SUM(CASE WHEN ping > 100 THEN 1 ELSE 0 END)) / NULLIF(SUM(COUNT(*)) OVER(
            PARTITION BY dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope
        ), 0) AS pct_high_ping_vs_ambit,

        (100.0 * SUM(CASE WHEN jitter > 50 THEN 1 ELSE 0 END)) / NULLIF(SUM(COUNT(*)) OVER(
            PARTITION BY dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope
        ), 0) AS pct_high_jitter_vs_ambit,

        (100.0 * SUM(CASE WHEN packetloss > 5 THEN 1 ELSE 0 END)) / NULLIF(SUM(COUNT(*)) OVER(
            PARTITION BY dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, scope, subscope
        ), 0) AS pct_high_packetloss_vs_ambit

    FROM medux.{table}
    GROUP BY 
        dpto_code,
        dpto_name,
        dpto_mpio_code,
        mpio_name,
        locd_code,
        locd_name,
        scope,
        subscope,
        lteenbid,
        ltesectorid,
        cellid
    ORDER BY 
        dpto_code, dpto_name, dpto_mpio_code, mpio_name, locd_code, locd_name, lteenbid, ltesectorid, cellid;     
    """
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    check_columns = ['mpio_name', 'lteenbid', 'ltesectorid', 'cellid',]

    check_and_add_column(df_query, check_columns)

    columns_to_int = ['ltesectorid', 'lteenbid', 'cellid', 'total_samples_per_ambit', 'dpto_code', 'dpto_mpio_code', 'locd_code']

    df_query[columns_to_int] = df_query[columns_to_int].astype('Int64')
    
    column_order = [
        'dpto_code', 'dpto_name', 'dpto_mpio_code', 'mpio_name', 'locd_code', 'locd_name',
        'scope', 'subscope', 'lteenbid', 'ltesectorid', 'cellid',
        'sample_count', 'total_samples_per_ambit',
        'low_download_count', 'pct_low_download_vs_ambit',
        'low_upload_count', 'pct_low_upload_vs_ambit',
        'high_ping_count', 'pct_high_ping_vs_ambit',
        'high_jitter_count', 'pct_high_jitter_vs_ambit',
        'high_packetloss_count', 'pct_high_packetloss_vs_ambit',
        'avg_downloadspeed', 'avg_uploadspeed', 'avg_ping', 'avg_jitter', 'avg_packetloss'
    ]
    df_query[df_query.filter(like="pct").columns] = df_query.filter(like="pct").round(3)
    df_query = df_query[column_order]

    return df_query


def get_records_by_ambit(table, ambit, ambit_name):
    # Define the SQL query templates
    query_templates = {
        'Municipal': """
            SELECT localdatestring AS date, latitude, longitude, mpio_name, dailyhour, platform, manufacturer,
                modelname, ltesectorid, lteenbid, tac, ltersrp, ltersrq, ltecqi, dpto_code, dpto_name, dpto_mpio_code,
                testtype, ping, jitter, downloadspeed, uploadspeed, packetloss
            FROM medux.{}
            WHERE scope = 'Municipal' AND mpio_name = '{}' AND dpto_name = '{}';""",

        'Localidad': """
            SELECT localdatestring AS date, latitude, longitude, mpio_name, locd_code, locd_name, dailyhour,
                platform, manufacturer, modelname, ltesectorid, lteenbid, tac, ltersrp, ltersrq,
                ltecqi, dpto_code, dpto_name, dpto_mpio_code, testtype, ping, jitter, downloadspeed, uploadspeed,
                packetloss
            FROM medux.{}
            WHERE scope = 'Municipal' AND subscope = 'Localidad' AND locd_code = '{}';""",

        'Resto de departamento': """
            SELECT localdatestring AS date, latitude, longitude, mpio_name, dailyhour, platform, manufacturer,
                modelname, ltesectorid, lteenbid, tac, ltersrp, ltersrq, ltecqi, dpto_code, dpto_name, dpto_mpio_code,
                testtype, ping, jitter, downloadspeed, uploadspeed, packetloss
            FROM medux.{}
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND dpto_name = '{}';""",

        'Resto de municipio': """
            SELECT localdatestring AS date, latitude, longitude, mpio_name, dailyhour, platform, manufacturer,
                modelname, ltesectorid, lteenbid, tac, ltersrp, ltersrq, ltecqi, dpto_code, dpto_name, dpto_mpio_code,
                testtype, ping, jitter, downloadspeed, uploadspeed, packetloss
            FROM medux.{}
            WHERE scope = 'Municipal' AND subscope = 'Resto de municipio' AND mpio_name = '{}';""",
        'Zona satelital': """
            SELECT localdatestring AS date, latitude, longitude, mpio_name, dailyhour, platform, manufacturer,
                modelname, ltesectorid, lteenbid, tac, ltersrp, ltersrq, ltecqi, dpto_code, dpto_name, dpto_mpio_code,
                testtype, ping, jitter, downloadspeed, uploadspeed, packetloss
            FROM medux.{}
            WHERE scope = 'Zona satelital' AND dpto_name = '{}';""",
    }

    # Handle special case for 'Municipal' ambit with specific ambit_name
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        munic, depto = 'PIENDAMÓ - TUNÍA', 'CAUCA'
    elif ambit == 'Municipal':
        munic, depto = ambit_name.split(' - ')
    else:
        munic, depto = None, None

    # Select the appropriate query based on the ambit
    sql_query = query_templates.get(ambit)
    if sql_query is None:
        raise ValueError(f"Invalid ambit value: {ambit}")

    # Format the query with the correct parameters
    if ambit == 'Municipal':
        sql_query = sql_query.format(table, munic, depto)
    else:
        sql_query = sql_query.format(table, ambit_name)

    # Execute the query and retrieve the result as a Pandas DataFrame
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    # List of columns to check and add if they don't exist
    check_columns = ['mpio_name', 'lteenbid', 'ltesectorid',
                     'testtype', 'tac', 'ltersrp', 'ltersrq', 'ltecqi']

    # Verify and add the necessary columns
    check_and_add_column(df_query, check_columns)

    # Convert selected columns to integer
    columns_to_int = ['dailyhour', 'ltesectorid', 'lteenbid', 'tac', 'ltersrp', 'ltersrq', 'ltecqi', 'dpto_code',
                      'dpto_mpio_code', 'ping', 'jitter']
    df_query[columns_to_int] = df_query[columns_to_int].astype('Int64')

    return df_query


def get_past_month_records(table_names, ambit, ambit_name):
    # Define the SQL query templates
    query_templates = {
        'Municipal': """
            SELECT localdatestring AS date, downloadspeed, uploadspeed, ping, jitter, packetloss, ltesectorid, lteenbid
            FROM medux.{}
            WHERE scope = 'Municipal' AND mpio_name = '{}' AND dpto_name = '{}';""",

        'Localidad': """
            SELECT localdatestring AS date, downloadspeed, uploadspeed, ping, jitter, packetloss, ltesectorid, lteenbid
            FROM medux.{}
            WHERE scope = 'Municipal' AND subscope = 'Localidad' AND locd_code = '{}';""",

        'Resto de departamento': """
            SELECT localdatestring AS date, downloadspeed, uploadspeed, ping, jitter, packetloss, ltesectorid, lteenbid
            FROM medux.{}
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND dpto_name = '{}';""",

        'Resto de municipio': """
            SELECT localdatestring AS date, downloadspeed, uploadspeed, ping, jitter, packetloss, ltesectorid, lteenbid
            FROM medux.{}
            WHERE scope = 'Municipal' AND subscope = 'Resto de municipio' AND mpio_name = '{}';""",

        'Zona satelital': """
            SELECT localdatestring AS date, downloadspeed, uploadspeed, ping, jitter, packetloss, ltesectorid, lteenbid
            FROM medux.{}
            WHERE scope = 'Zona satelital' AND dpto_name = '{}';""",
    }

    # Special handling for 'Municipal' ambit with specific ambit_name
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        ambit_params = ('PIENDAMÓ - TUNÍA', 'CAUCA')
    elif ambit == 'Municipal':
        ambit_params = tuple(ambit_name.split(' - '))
    else:
        ambit_params = (ambit_name,)

    # Select the appropriate query template
    sql_query_template = query_templates.get(ambit)
    if sql_query_template is None:
        raise ValueError(f"Invalid ambit value: {ambit}")

    # Execute the query for each table and concatenate the results
    df_query = pd.DataFrame()
    for table in table_names:
        sql_query = sql_query_template.format(table, *ambit_params)
        with engine.connect() as conn:
            result = pd.read_sql_query(sql_query, conn)
        df_query = pd.concat([df_query, result], ignore_index=True)

    return df_query


def get_reg_compliance(month_filter):
    year_query = month_filter.split('_')[1]
    month = month_names.index(month_filter.split('_')[0]) + 1
    sql_query = f"""
    SELECT *
    FROM medux_x.ambit_summary
    WHERE date = (
        SELECT MAX(date)
        FROM medux_x.ambit_summary
        WHERE EXTRACT(MONTH FROM date) = {month} AND
              EXTRACT(YEAR FROM date) = {year_query}
        )
    ORDER BY dpto_name, mpio_name, locd_name;"""
    df_query = pd.read_sql_query(sql_query, engine)
    return df_query


def get_ambit_summary_compliance(date_ini):
    # Define the SQL query templates
    query_templates = {
        'Municipal': f"""
            SELECT MAX(date) AS fecha, c.dpto_name, c.dpto_code, c.mpio_name, c.dpto_mpio_code,
                null as locd_code,
                null as locd_name,
                c."scope",
	            null as subscope,
                ROUND(sum(c.avg_dl_weighted)::numeric, 2) as quarter_avg_dl,
                ROUND(sum(c.avg_ul_weighted)::numeric, 2) as quarter_avg_ul,
                ROUND(sum(c.avg_pg_weighted)::numeric, 2) as quarter_avg_pg,
                ROUND(sum(c.avg_jt_weighted)::numeric, 2) as quarter_avg_jt,
                ROUND(sum(c.avg_pl_weighted)::numeric, 2) as quarter_avg_pl
            FROM (
                WITH sum_table AS (
                    SELECT dpto_mpio_code,
                    SUM(samples_dl_percentil) AS sum_samples_dl,
                    SUM(samples_ul_percentil) AS sum_samples_ul,
                    SUM(samples_pg_percentil) AS sum_samples_pg,
                    SUM(samples_jt_percentil) AS sum_samples_jt,
                    SUM(samples_pl_percentil) AS sum_samples_pl
                    FROM (
                        SELECT *
                        FROM medux_x.ambit_summary
                        WHERE scope = 'Municipal' AND subscope IS NULL
                        AND date IN (
                            SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Municipal' AND subscope IS NULL
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                        ORDER BY date, dpto_name, mpio_name) as cum
                    GROUP BY dpto_mpio_code
                )
                SELECT P.date, P.dpto_name, dpto_code, P.dpto_mpio_code, P.mpio_name, P.scope, P.subscope,
                    ((P.samples_dl_percentil::double precision /S.sum_samples_dl) * P.avg_downloadspeed) AS avg_dl_weighted,
                    ((P.samples_ul_percentil::double precision /S.sum_samples_ul) * P.avg_uploadspeed) AS avg_ul_weighted,
                    ((P.samples_pg_percentil::double precision /S.sum_samples_pg) * P.avg_ping) AS avg_pg_weighted,
                    ((P.samples_jt_percentil::double precision /S.sum_samples_jt) * P.avg_jitter) AS avg_jt_weighted,
                    ((P.samples_pl_percentil::double precision /S.sum_samples_pl) * P.avg_packetloss) AS avg_pl_weighted
                FROM medux_x.ambit_summary AS P
                JOIN sum_table S ON S.dpto_mpio_code = P.dpto_mpio_code
                WHERE scope = 'Municipal' AND subscope IS null
                    AND date IN (
                        SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Municipal' AND subscope IS NULL
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                ORDER BY P.dpto_mpio_code, P.date
                ) AS c
            GROUP BY dpto_name, mpio_name, dpto_code, dpto_mpio_code, "scope";""",

        'Localidad': f"""
            SELECT MAX(date) AS fecha, c.dpto_name, c.dpto_code, c.mpio_name, c.dpto_mpio_code, c.locd_name, c.locd_code,
                c."scope",
	            c.subscope,
                ROUND(sum(c.avg_dl_weighted)::numeric, 2) as quarter_avg_dl,
                ROUND(sum(c.avg_ul_weighted)::numeric, 2) as quarter_avg_ul,
                ROUND(sum(c.avg_pg_weighted)::numeric, 2) as quarter_avg_pg,
                ROUND(sum(c.avg_jt_weighted)::numeric, 2) as quarter_avg_jt,
                ROUND(sum(c.avg_pl_weighted)::numeric, 2) as quarter_avg_pl
            FROM (
                WITH sum_table AS (
                    SELECT locd_code,
                    SUM(samples_dl_percentil) AS sum_samples_dl,
                    SUM(samples_ul_percentil) AS sum_samples_ul,
                    SUM(samples_pg_percentil) AS sum_samples_pg,
                    SUM(samples_jt_percentil) AS sum_samples_jt,
                    SUM(samples_pl_percentil) AS sum_samples_pl
                    FROM (
                        SELECT *
                        FROM medux_x.ambit_summary
                        WHERE scope = 'Municipal' AND subscope = 'Localidad'
                        AND date IN (
                            SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Municipal' AND subscope = 'Localidad'
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                        ORDER BY date, dpto_name, mpio_name) as cum
                    GROUP BY locd_code
                )
                SELECT P.date, P.dpto_name, P.dpto_code, P.mpio_name, P.dpto_mpio_code, P.locd_name, P.locd_code, P."scope", P.subscope,
                    ((P.samples_dl_percentil::double precision /S.sum_samples_dl) * P.avg_downloadspeed) AS avg_dl_weighted,
                    ((P.samples_ul_percentil::double precision /S.sum_samples_ul) * P.avg_uploadspeed) AS avg_ul_weighted,
                    ((P.samples_pg_percentil::double precision /S.sum_samples_pg) * P.avg_ping) AS avg_pg_weighted,
                    ((P.samples_jt_percentil::double precision /S.sum_samples_jt) * P.avg_jitter) AS avg_jt_weighted,
                    ((P.samples_pl_percentil::double precision /S.sum_samples_pl) * P.avg_packetloss) AS avg_pl_weighted
                FROM medux_x.ambit_summary AS P
                JOIN sum_table S ON S.locd_code = P.locd_code
                WHERE scope = 'Municipal' AND subscope = 'Localidad'
                    AND date IN (
                        SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Municipal' AND subscope = 'Localidad'
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                ORDER BY P.dpto_mpio_code, P.date
                ) AS c
            GROUP BY dpto_name, mpio_name, dpto_code, dpto_mpio_code, locd_name, locd_code, "scope", subscope;""",

        'Resto de departamento': f"""
            SELECT MAX(date) AS fecha, c.dpto_name, c.dpto_code,
                null as mpio_name,
                null as dpto_mpio_code,
                null as locd_code,
                null as locd_name,
                c."scope",
	            c.subscope,
                ROUND(sum(c.avg_dl_weighted)::numeric, 2) as quarter_avg_dl,
                ROUND(sum(c.avg_ul_weighted)::numeric, 2) as quarter_avg_ul,
                ROUND(sum(c.avg_pg_weighted)::numeric, 2) as quarter_avg_pg,
                ROUND(sum(c.avg_jt_weighted)::numeric, 2) as quarter_avg_jt,
                ROUND(sum(c.avg_pl_weighted)::numeric, 2) as quarter_avg_pl
            FROM (
                WITH sum_table AS (
                    SELECT dpto_code,
                    SUM(samples_dl_percentil) AS sum_samples_dl,
                    SUM(samples_ul_percentil) AS sum_samples_ul,
                    SUM(samples_pg_percentil) AS sum_samples_pg,
                    SUM(samples_jt_percentil) AS sum_samples_jt,
                    SUM(samples_pl_percentil) AS sum_samples_pl
                    FROM (
                        SELECT *
                        FROM medux_x.ambit_summary
                        WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL)
                        AND date IN (
                            SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL)
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                        ORDER BY date, dpto_name) as cum
                    GROUP BY dpto_code
                )
                SELECT P.date, P.dpto_name, P.dpto_code, P."scope",	P.subscope,
                    ((P.samples_dl_percentil::double precision /S.sum_samples_dl) * P.avg_downloadspeed) AS avg_dl_weighted,
                    ((P.samples_ul_percentil::double precision /S.sum_samples_ul) * P.avg_uploadspeed) AS avg_ul_weighted,
                    ((P.samples_pg_percentil::double precision /S.sum_samples_pg) * P.avg_ping) AS avg_pg_weighted,
                    ((P.samples_jt_percentil::double precision /S.sum_samples_jt) * P.avg_jitter) AS avg_jt_weighted,
                    ((P.samples_pl_percentil::double precision /S.sum_samples_pl) * P.avg_packetloss) AS avg_pl_weighted
                FROM medux_x.ambit_summary AS P
                JOIN sum_table S ON S.dpto_code = P.dpto_code
                WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL)
                    AND date IN (
                        SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL)
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                ORDER BY P.dpto_code, P.date
                ) AS c
            GROUP BY dpto_name, dpto_code, "scope", subscope;""",

        'Resto de municipio': f"""
            SELECT MAX(date) AS fecha, c.dpto_name, c.dpto_code, c.mpio_name, c.dpto_mpio_code,
                null as locd_code,
                null as locd_name,
                c."scope",
	            c.subscope,
                ROUND(sum(c.avg_dl_weighted)::numeric, 2) as quarter_avg_dl,
                ROUND(sum(c.avg_ul_weighted)::numeric, 2) as quarter_avg_ul,
                ROUND(sum(c.avg_pg_weighted)::numeric, 2) as quarter_avg_pg,
                ROUND(sum(c.avg_jt_weighted)::numeric, 2) as quarter_avg_jt,
                ROUND(sum(c.avg_pl_weighted)::numeric, 2) as quarter_avg_pl
            FROM (
                WITH sum_table AS (
                    SELECT dpto_mpio_code,
                    SUM(samples_dl_percentil) AS sum_samples_dl,
                    SUM(samples_ul_percentil) AS sum_samples_ul,
                    SUM(samples_pg_percentil) AS sum_samples_pg,
                    SUM(samples_jt_percentil) AS sum_samples_jt,
                    SUM(samples_pl_percentil) AS sum_samples_pl
                    FROM (
                        SELECT *
                        FROM medux_x.ambit_summary
                        WHERE scope = 'Municipal' and subscope = 'Resto de municipio'
                        AND date IN (
                            SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Municipal' and subscope = 'Resto de municipio'
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                        ORDER BY date, dpto_name, mpio_name) as cum
                    GROUP BY dpto_mpio_code
                )
                SELECT P.date, P.dpto_name, dpto_code, P.dpto_mpio_code, P.mpio_name, P."scope", P.subscope,
                    ((P.samples_dl_percentil::double precision /S.sum_samples_dl) * P.avg_downloadspeed) AS avg_dl_weighted,
                    ((P.samples_ul_percentil::double precision /S.sum_samples_ul) * P.avg_uploadspeed) AS avg_ul_weighted,
                    ((P.samples_pg_percentil::double precision /S.sum_samples_pg) * P.avg_ping) AS avg_pg_weighted,
                    ((P.samples_jt_percentil::double precision /S.sum_samples_jt) * P.avg_jitter) AS avg_jt_weighted,
                    ((P.samples_pl_percentil::double precision /S.sum_samples_pl) * P.avg_packetloss) AS avg_pl_weighted
                FROM medux_x.ambit_summary AS P
                JOIN sum_table S ON S.dpto_mpio_code = P.dpto_mpio_code
                WHERE scope = 'Municipal' and subscope = 'Resto de municipio'
                    AND date IN (
                        SELECT MAX(date) as max_date
                            FROM medux_x.ambit_summary
                            WHERE scope = 'Municipal' and subscope = 'Resto de municipio'
                                AND date >= '{date_ini}'
                            GROUP BY EXTRACT(MONTH FROM date)
                            ORDER BY max_date
                            LIMIT 3)
                ORDER BY P.dpto_mpio_code, P.date
                ) AS c
            GROUP BY dpto_name, mpio_name, dpto_code, dpto_mpio_code, "scope", subscope;""",
    }
    df_mpio = pd.read_sql_query(query_templates['Municipal'], engine)
    df_mpio['ambito'] = 'Ámbito Municipio / solo'
    df_locd = pd.read_sql_query(query_templates['Localidad'], engine)
    df_locd['ambito'] = 'Ámbito Formado por Comuna y/o Localidad'
    df_rdpto = pd.read_sql_query(
        query_templates['Resto de departamento'], engine)
    df_rdpto['ambito'] = 'Ámbito Resto de departamento'
    df_rmpio = pd.read_sql_query(query_templates['Resto de municipio'], engine)
    df_rmpio['ambito'] = 'Ámbito Resto de municipio'
    df_summary = pd.concat(
        [df_mpio, df_locd, df_rdpto, df_rmpio], ignore_index=True)
    return df_summary


def get_ambit_summary(ambit, ambit_name, month_filter):
    # Extract year and month from the month_filter
    year_query = month_filter.split('_')[1]
    month = month_names.index(month_filter.split('_')[0]) + 1

    # Define the SQL query templates
    query_templates = {
        'Municipal': """
            SELECT date, dpto_name, mpio_name, dpto_mpio_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope IS NULL AND 
                  mpio_name = '{}' AND
                  dpto_name = '{}' AND
                  EXTRACT(MONTH FROM date) = {} AND
                  EXTRACT(YEAR FROM date) = {}
            ORDER BY date;""",

        'Localidad': """
            SELECT date, dpto_name, mpio_name, locd_name, locd_code, scope, subscope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope = 'Localidad' AND
                  locd_code = '{}' AND
                  EXTRACT(MONTH FROM date) = {} AND
                  EXTRACT(YEAR FROM date) = {}
            ORDER BY date;""",

        'Resto de departamento': """
            SELECT date, dpto_name, dpto_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND
                  dpto_name = '{}' AND
                  EXTRACT(MONTH FROM date) = {} AND
                  EXTRACT(YEAR FROM date) = {}
            ORDER BY date;""",

        'Resto de municipio': """
            SELECT date, dpto_name, mpio_name, dpto_mpio_code, scope, subscope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope = 'Resto de municipio' AND
                  mpio_name = '{}' AND
                  EXTRACT(MONTH FROM date) = {} AND
                  EXTRACT(YEAR FROM date) = {}
            ORDER BY date;""",

        'Zona satelital': """
            SELECT date, dpto_name, dpto_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Zona satelital' AND
                  dpto_name = '{}' AND
                  EXTRACT(MONTH FROM date) = {} AND
                  EXTRACT(YEAR FROM date) = {}
            ORDER BY date;""",
    }

    # Special handling for 'Municipal' ambit with specific ambit_name
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        ambit_params = ('PIENDAMÓ - TUNÍA', 'CAUCA')
    elif ambit == 'Municipal':
        ambit_params = tuple(ambit_name.split(' - '))
    else:
        ambit_params = (ambit_name,)

    # Select the appropriate query template
    sql_query_template = query_templates.get(ambit)
    if sql_query_template is None:
        raise ValueError(f"Invalid ambit value: {ambit}")

    # Format the SQL query with parameters
    sql_query = sql_query_template.format(*ambit_params, month, year_query)

    # Execute the query and return the result as a DataFrame
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    return df_query


def get_ambit_filter_list_model(ambito):
    # Define the queries in a dictionary mapping to their respective 'ambito' values
    queries = {
        'Municipal': """
            SELECT DISTINCT(mpio_name), dpto_code, dpto_name, dpto_mpio_code, locd_code, locd_name, "scope", subscope
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' and subscope IS NULL
            ORDER BY mpio_name;""",
        'Localidad': """
            SELECT DISTINCT(locd_name), mpio_name, dpto_code, dpto_name, dpto_mpio_code, locd_code, "scope", subscope
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND subscope = 'Localidad'
            ORDER BY locd_name;""",
        'Resto de departamento': """
            SELECT DISTINCT(dpto_name), mpio_name, dpto_code, dpto_mpio_code, locd_code, locd_name, "scope", null as subscope
            FROM medux_x.ambit_summary
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL)
            ORDER BY dpto_name;""",
        'Resto de municipio': """
            SELECT DISTINCT(mpio_name), dpto_code, dpto_name, dpto_mpio_code, locd_code, locd_name, "scope", subscope
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND subscope = 'Resto de municipio'
            ORDER BY mpio_name;""",
        'Zona satelital': """
            SELECT DISTINCT(dpto_name), mpio_name, dpto_code, dpto_mpio_code, locd_code, locd_name, "scope", null as subscope
            FROM medux_x.ambit_summary
            WHERE scope = 'Zona satelital'
            ORDER BY dpto_name;""",
    }

    # Retrieve the appropriate query based on the 'ambito' value
    query = queries.get(ambito)

    # Raise an error if 'ambito' is invalid
    if query is None:
        raise ValueError(f"Invalid ambito value: {ambito}")

    # Execute the query and return the result as a DataFrame
    with engine.connect() as conn:
        return pd.read_sql_query(query, conn)


def get_ambit_summary_model(ambit, ambit_name, month='2023-11-01'):
    # Define the SQL query templates
    query_templates = {
        'Municipal': """
            SELECT date, dpto_name, mpio_name, dpto_mpio_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope IS NULL AND 
                  mpio_name = '{}' AND
                  dpto_name = '{}' AND
                  date >= '{}'
            ORDER BY date;""",

        'Localidad': """
            SELECT date, dpto_name, mpio_name, locd_name, locd_code, scope, subscope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope = 'Localidad' AND
                  locd_code = '{}' AND
                  date >= '{}'
            ORDER BY date;""",

        'Resto de departamento': """
            SELECT date, dpto_name, dpto_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND
                  dpto_name = '{}' AND
                  date >= '{}'
            ORDER BY date;""",

        'Resto de municipio': """
            SELECT date, dpto_name, mpio_name, dpto_mpio_code, scope, subscope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND
                  subscope = 'Resto de municipio' AND
                  mpio_name = '{}' AND
                  date >= '{}'
            ORDER BY date;""",

        'Zona satelital': """
            SELECT date, dpto_name, dpto_code, scope, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter, avg_packetloss
            FROM medux_x.ambit_summary
            WHERE scope = 'Zona satelital' AND
                  dpto_name = '{}' AND
                  date >= '{}'
            ORDER BY date;""",
    }

    # Special handling for 'Municipal' ambit with specific ambit_name
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        ambit_params = ('PIENDAMÓ - TUNÍA', 'CAUCA')
    elif ambit == 'Municipal':
        ambit_params = tuple(ambit_name.split(' - '))
    else:
        ambit_params = (ambit_name,)

    # Select the appropriate query template
    sql_query_template = query_templates.get(ambit)
    if sql_query_template is None:
        raise ValueError(f"Invalid ambit value: {ambit}")

    # Format the SQL query with parameters
    sql_query = sql_query_template.format(*ambit_params, month)

    # Execute the query and return the result as a DataFrame
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    return df_query


def get_quarter_summary(ambit, ambit_name, date_ini):
    # Extract municipality and department names
    if ambit == 'Municipal' and ambit_name == 'PIENDAMÓ - TUNÍA - CAUCA':
        munic = 'PIENDAMÓ - TUNÍA'
        depto = 'CAUCA'
    elif ambit == 'Municipal':
        munic, depto = ambit_name.split(' - ')
    else:
        munic = None
        depto = None

    # Define SQL query templates
    sql_templates = {
        'Municipal': f"""
            SELECT *
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND subscope IS NULL AND mpio_name = '{munic}' AND dpto_name = '{depto}'
            AND date IN (
                SELECT MAX(date) as max_date
                FROM medux_x.ambit_summary
                WHERE scope = 'Municipal' AND subscope IS NULL AND mpio_name = '{munic}' AND dpto_name = '{depto}'
                AND date >= '{date_ini}'
                GROUP BY EXTRACT(MONTH FROM date)
                ORDER BY max_date
                LIMIT 3)
            ORDER BY date;""",

        'Localidad': f"""
            SELECT *
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND subscope = 'Localidad' AND locd_code = '{ambit_name}'
            AND date IN (
                SELECT MAX(date) as max_date
                FROM medux_x.ambit_summary
                WHERE scope = 'Municipal' AND subscope = 'Localidad' AND locd_code = '{ambit_name}'
                AND date >= '{date_ini}'
                GROUP BY EXTRACT(MONTH FROM date)
                ORDER BY max_date
                LIMIT 3)
            ORDER BY date;""",

        'Resto de departamento': f"""
            SELECT *
            FROM medux_x.ambit_summary
            WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND dpto_name = '{ambit_name}'
            AND date IN (
                SELECT MAX(date) as max_date
                FROM medux_x.ambit_summary
                WHERE scope = 'Resto de departamento' AND (subscope = '' OR subscope is NULL) AND dpto_name = '{ambit_name}'
                AND date >= '{date_ini}'
                GROUP BY EXTRACT(MONTH FROM date)
                ORDER BY max_date
                LIMIT 3)
            ORDER BY date;""",

        'Resto de municipio': f"""
            SELECT *
            FROM medux_x.ambit_summary
            WHERE scope = 'Municipal' AND subscope = 'Resto de municipio' AND mpio_name = '{ambit_name}'
            AND date IN (
                SELECT MAX(date) as max_date
                FROM medux_x.ambit_summary
                WHERE scope = 'Municipal' AND subscope = 'Resto de municipio' AND mpio_name = '{ambit_name}'
                AND date >= '{date_ini}'
                GROUP BY EXTRACT(MONTH FROM date)
                ORDER BY max_date
                LIMIT 3)
            ORDER BY date;""",

        'Zona satelital': f"""
            SELECT *
            FROM medux_x.ambit_summary
            WHERE scope = 'Zona satelital' AND dpto_name = '{ambit_name}'
            AND date IN (
                SELECT MAX(date) as max_date
                FROM medux_x.ambit_summary
                WHERE scope = 'Zona satelital' AND dpto_name = '{ambit_name}'
                AND date >= '{date_ini}'
                GROUP BY EXTRACT(MONTH FROM date)
                ORDER BY max_date
                LIMIT 3)
            ORDER BY date;""",
    }

    # Format the SQL query based on the scope
    sql_query = sql_templates[ambit].format(
        munic=munic if 'munic' in locals() else '',
        depto=depto if 'depto' in locals() else '',
        ambit_name=ambit_name,
        date_ini=date_ini
    )

    # Execute the query and return the result as a DataFrame
    with engine.connect() as conn:
        df_query = pd.read_sql_query(sql_query, conn)

    return df_query


def get_test_data(query_type, filter_condition=None):
    df_result = pd.DataFrame()
    months = get_months('medux')
    index = months.index('Noviembre_2023')
    where_clause = ''  # No filter condition for platform

    for month in months[:index]:
        # Adjust SELECT and WHERE clause based on the query type
        if query_type == 'domain':
            select_column = 'domain'
            where_clause = f"WHERE {select_column} LIKE '%%telefonica%%'" if filter_condition else ''
        elif query_type == 'platform':
            select_column = 'platform'

        # Construct the SQL query
        query = f"""
        SELECT DATE_TRUNC('day', localdatestring) AS date, {select_column},
            COUNT(localdatestring) AS total_test,
            AVG(downloadspeed) AS avg_downloadspeed,
            AVG(uploadspeed) AS avg_uploadspeed
        FROM medux.{month}
        {where_clause}
        GROUP BY DATE_TRUNC('day', localdatestring), {select_column}
        ORDER BY date;
        """

        # Execute the query and concatenate the results
        df_query = pd.read_sql_query(query, engine)
        df_result = pd.concat([df_result, df_query])

    return df_result


# def get_domain_summary(month):
#     sql_templates = {
#         'Municipal': f"""

#             SELECT DATE_TRUNC('day', localdatestring) AS date, domain,
#                 dpto_code,
#                 dpto_name,
#                 dpto_mpio_code,
#                 mpio_name,
#                 null AS locd_code,
#                 null AS locd_name,
#                 "scope",
#                 null AS subscope,
#                 COUNT(localdatestring) AS total_test,
#                 AVG(downloadspeed) AS avg_downloadspeed,
#                 AVG(uploadspeed) AS avg_uploadspeed,
#                 AVG(ping) AS avg_ping,
#                 AVG(jitter) AS avg_jitter,
#                 AVG(packetloss) AS avg_packetloss
#             FROM medux.{month}
#             WHERE domain LIKE '%%telefonica%%' and (subscope = '' OR subscope is NULL)
#             GROUP BY DATE_TRUNC('day', localdatestring),
#                 domain,
#                 dpto_code,
#                 dpto_name,
#                 dpto_mpio_code,
#                 mpio_name,
#                 "scope"
#             ORDER BY date;""",

#         'Resto de departamento': f"""
#             SELECT DATE_TRUNC('day', localdatestring) AS date, domain,
#                 dpto_code,
#                 dpto_name,
#                 null as dpto_mpio_code,
#                 null as mpio_name,
#                 null as locd_code,
#                 null as locd_name,
#                 "scope",
#                 subscope,
#                 COUNT(localdatestring) AS total_test,
#                 AVG(downloadspeed) AS avg_downloadspeed,
#                 AVG(uploadspeed) AS avg_uploadspeed,
#                 AVG(ping) AS avg_ping,
#                 AVG(jitter) AS avg_jitter,
#                 AVG(packetloss) AS avg_packetloss
#             FROM medux.{month}
#             WHERE domain LIKE '%%telefonica%%' and scope = 'Resto de departamento' and (subscope = '' OR subscope is NULL)
#             GROUP BY DATE_TRUNC('day', localdatestring),
#                 domain,
#                 dpto_code,
#                 dpto_name,
#                 "scope",
#                 subscope
#             ORDER BY date;""",

#         'Resto de municipio': f"""
#             SELECT DATE_TRUNC('day', localdatestring) AS date, domain,
#                 dpto_code,
#                 dpto_name,
#                 dpto_mpio_code,
#                 mpio_name,
#                 null as locd_code,
#                 null as locd_name,
#                 "scope",
#                 subscope,
#                 COUNT(localdatestring) AS total_test,
#                 AVG(downloadspeed) AS avg_downloadspeed,
#                 AVG(uploadspeed) AS avg_uploadspeed,
#                 AVG(ping) AS avg_ping,
#                 AVG(jitter) AS avg_jitter,
#                 AVG(packetloss) AS avg_packetloss
#             FROM medux.{month}
#             WHERE domain LIKE '%%telefonica%%' and scope = 'Municipal' and subscope = 'Resto de municipio'
#             GROUP BY DATE_TRUNC('day', localdatestring),
#                 domain,
#                 dpto_code,
#                 dpto_name,
#                 dpto_mpio_code,
#                 mpio_name,
#                 "scope",
#                 subscope
#             ORDER BY date;""",

#         'Localidad': f"""
#             SELECT DATE_TRUNC('day', localdatestring) AS date, domain,
#                 dpto_code,
#                 dpto_name,
#                 dpto_mpio_code,
#                 mpio_name,
#                 locd_code,
#                 locd_name,
#                 "scope",
#                 subscope,
#                 COUNT(localdatestring) AS total_test,
#                 AVG(downloadspeed) AS avg_downloadspeed,
#                 AVG(uploadspeed) AS avg_uploadspeed,
#                 AVG(ping) AS avg_ping,
#                 AVG(jitter) AS avg_jitter,
#                 AVG(packetloss) AS avg_packetloss
#             FROM medux.{month}
#             WHERE domain LIKE '%%telefonica%%' and scope = 'Municipal' and subscope = 'Localidad'
#             GROUP BY DATE_TRUNC('day', localdatestring),
#                 domain,
#                 dpto_code,
#                 dpto_name,
#                 dpto_mpio_code,
#                 mpio_name,
#                 locd_code,
#                 locd_name,
#                 "scope",
#                 subscope
#             ORDER BY date;"""
#     }


# Functions to get Medux data and save it in a database

def get_max_date(table):
    with engine.connect() as conn:
        result = conn.execute(text(f'SELECT MAX(date) from {table};'))
        bd_max_date = result.fetchone()
        bd_max_date = bd_max_date[0].strftime('%Y-%m-%d')
        return bd_max_date


def check_table_exists(table_name, schema):
    if schema == 'medux':
        create_table_query = f"""
                    CREATE TABLE {schema}.{table_name} (
                        Accuracy FLOAT,
                        Latitude FLOAT,
                        Longitude FLOAT,
                        City VARCHAR,
                        timestamp VARCHAR,
                        UniqueID VARCHAR,
                        DailyHour INT,
                        HourRange VARCHAR,
                        Platform VARCHAR,
                        Manufacturer VARCHAR,
                        Model VARCHAR,
                        ModelName VARCHAR,
                        SdkVersion VARCHAR,
                        AppVersion VARCHAR,
                        OSVersion VARCHAR,
                        CellID INTEGER,
                        LteSectorId INT,
                        LteENBId INTEGER,
                        TAC INT,
                        LteRsrp INT,
                        LteRsrq INT,
                        LteCqi INT,
                        DPTO_CODE INT,
                        DPTO_NAME VARCHAR,
                        DPTO_MPIO_CODE INT,
                        MPIO_NAME VARCHAR,
                        LOCD_CODE FLOAT,
                        LOCD_NAME VARCHAR,
                        SimOperator INT,
                        MSISDN BIGINT,
                        Scope VARCHAR,
                        SubScope VARCHAR,
                        DownloadTraffic FLOAT,
                        TriggerType VARCHAR,
                        UploadTraffic FLOAT,
                        TotalTraffic FLOAT,
                        TestType VARCHAR,
                        Domain VARCHAR,
                        PacketLoss FLOAT,
                        Ping INT,
                        Jitter INT,
                        DownloadSpeed FLOAT,
                        UploadSpeed FLOAT,
                        TestStatus VARCHAR,
                        localDateString TIMESTAMP);"""
    else:
        create_table_query = f"""CREATE TABLE IF NOT EXISTS {schema}.{table_name} (
                        timestamp varchar,
                        quarter varchar,
                        quartermonth int,
                        uniqueid varchar,
                        msisdn varchar,
                        isp varchar,
                        country varchar,
                        dpto_code int,
                        dpto_name varchar,
                        dpto_mpio_code int,
                        mpio_name varchar,
                        scope varchar,
                        locd_code int,
                        subscope varchar,
                        locd_name varchar,
                        activeconnection varchar,
                        scv int,
                        downloadspeed float,
                        dl_valid int,
                        uploadspeed float,
                        ul_valid int,
                        ping float,
                        pg_valid int,
                        jitter float,
                        jt_valid int,
                        packetloss float,
                        pl_valid int,
                        totaltestcount int,
                        backgroundtestcount int,
                        activeusertestcount int,
                        androidtestcount int,
                        iostestcount int,
                        harmonytestcount int,
                        peaktestcount int,
                        offpeaktestcount int,
                        ltersrp float,
                        ltersrq float,
                        exclusionapplied int,
                        ltecqi float,
                        kpicount int,
                        totalsubscribers_mpio int,
                        minimumsamples_mpio_q int,
                        idealsamples_mpio_q int,
                        totalsubscribers_locd int,
                        minimumsamples_mpio_m int,
                        minimumsamples_locd_q int,
                        minimumsamples_dpto_q int,
                        idealsamples_mpio_m int,
                        idealsamples_locd_q int,
                        idealsamples_dpto_q int,
                        samplegroup varchar,
                        minimumsamples_locd_m int,
                        dl_percentile varchar,
                        idealsamples_locd_m int,
                        minimumsamples_rmpio_q int,
                        akpi_dl_percentile varchar,
                        minimumsamples_dpto_m int,
                        idealsamples_rmpio_q int,
                        ul_percentile varchar,
                        idealsamples_dpto_m int,
                        akpi_ul_percentile varchar,
                        pg_percentile varchar,
                        minimumsamples_rmpio_m int,
                        akpi_pg_percentile varchar,
                        idealsamples_rmpio_m int,
                        jt_percentile varchar,
                        akpi_jt_percentile varchar,
                        pl_percentile varchar,
                        akpi_pl_percentile varchar,
                        localdatestring timestamp,
                        mpg_flag boolean,
                        locd_flag boolean,
                        rdpto_flag boolean,
                        rmpio_flag boolean
                    );
                    """
    try:
        with engine.connect() as conn:
            result = conn.execute(text(f"""SELECT EXISTS (
                                                SELECT 1
                                                    FROM information_schema.tables
                                                    WHERE table_schema = '{schema}'
                                                    AND table_name = '{table_name}'
                                                );"""))
            if not bool(result.fetchone()[0]):
                print(
                    f"The table '{table_name}' does not exist in the database.")
                conn.execute(text(create_table_query))
                conn.commit()
                print(
                    f"Table {table_name} has been created in the database")
            return True
    except Exception as e:
        print(f"Error: {e}")
        return False


def insert_records_summary(table_name, date):
    with engine.connect() as conn:
        conn.execute(
            text(f"""INSERT INTO medux.records_summary (date, total_records, avg_downloadspeed, avg_uploadspeed, avg_ping, avg_jitter)
                SELECT
                    DATE_TRUNC('day', localdatestring) AS date,
                    COUNT(*) AS total_records,
                    AVG(downloadspeed) AS avg_downloadspeed,
                    AVG(uploadspeed) AS avg_uploadspeed,
                    AVG(ping) AS avg_ping,
                    AVG(jitter) AS avg_jitter
                FROM medux.{table_name}
                WHERE DATE(localdatestring) = '{date}'
                GROUP BY DATE_TRUNC('day', localdatestring)
                ORDER BY DATE_TRUNC('day', localdatestring);"""))
        conn.commit()


def insert_ambit_summary(table_name: str, schema: str, date: str, engine):
    """
    Inserta registros agregados en ambit_summary para una fecha dada.
    Es idempotente: borra primero la fecha y luego inserta.
    """

    logging.info(
        f"[AMBITS] Generando ambit_summary | schema={schema} | table={table_name} | date={date}"
    )

    # --------------------------------------------------
    # DELETE previo (idempotencia)
    # --------------------------------------------------
    delete_sql = text(f"""
        DELETE FROM {schema}.ambit_summary
        WHERE date = :date
    """)

    # --------------------------------------------------
    # QUERIES DE INSERCIÓN
    # --------------------------------------------------

    if schema == "medux_x":
        extra_where = "AND mpg_flag = TRUE"
    else:
        extra_where = ""
    summary_queries = [

        # ===============================
        # RESTO DE DEPARTAMENTO
        # ===============================
        text(f"""
        INSERT INTO {schema}.ambit_summary (
            date, dpto_code, dpto_name,
            dpto_mpio_code, mpio_name,
            locd_code, locd_name,
            scope, subscope,
            samples_dl, avg_downloadspeed,
            samples_ul, avg_uploadspeed,
            samples_pg, avg_ping,
            samples_jt, avg_jitter,
            samples_pl, avg_packetloss
        )
        SELECT
            DATE_TRUNC('day', localdatestring) AS date,
            dpto_code,
            dpto_name,
            NULL, NULL, NULL, NULL,
            scope,
            subscope,
            COUNT(downloadspeed),
            AVG(downloadspeed),
            COUNT(uploadspeed),
            AVG(uploadspeed),
            COUNT(ping),
            AVG(ping),
            COUNT(jitter),
            AVG(jitter),
            COUNT(packetloss),
            AVG(packetloss)
        FROM {schema}.{table_name}
        WHERE scope = 'Resto de departamento'
          AND (subscope = '' OR subscope IS NULL)
          AND DATE(localdatestring) = :date
        GROUP BY
            DATE_TRUNC('day', localdatestring),
            dpto_code,
            dpto_name,
            scope,
            subscope
        """),

        # ===============================
        # MUNICIPAL (MPIO)
        # ===============================
        text(f"""
        INSERT INTO {schema}.ambit_summary (
            date, dpto_code, dpto_name,
            dpto_mpio_code, mpio_name,
            locd_code, locd_name,
            scope, subscope,
            samples_dl, avg_downloadspeed,
            samples_ul, avg_uploadspeed,
            samples_pg, avg_ping,
            samples_jt, avg_jitter,
            samples_pl, avg_packetloss
        )
        SELECT
            DATE_TRUNC('day', localdatestring) AS date,
            dpto_code,
            dpto_name,
            dpto_mpio_code,
            mpio_name,
            NULL, NULL,
            scope,
            NULL,
            COUNT(downloadspeed),
            AVG(downloadspeed),
            COUNT(uploadspeed),
            AVG(uploadspeed),
            COUNT(ping),
            AVG(ping),
            COUNT(jitter),
            AVG(jitter),
            COUNT(packetloss),
            AVG(packetloss)
        FROM {schema}.{table_name}
        WHERE scope = 'Municipal'
          {extra_where}
          AND DATE(localdatestring) = :date
        GROUP BY
            DATE_TRUNC('day', localdatestring),
            dpto_code,
            dpto_name,
            dpto_mpio_code,
            mpio_name,
            scope
        """),

        # ===============================
        # RESTO DE MUNICIPIO
        # ===============================
        text(f"""
        INSERT INTO {schema}.ambit_summary (
            date, dpto_code, dpto_name,
            dpto_mpio_code, mpio_name,
            locd_code, locd_name,
            scope, subscope,
            samples_dl, avg_downloadspeed,
            samples_ul, avg_uploadspeed,
            samples_pg, avg_ping,
            samples_jt, avg_jitter,
            samples_pl, avg_packetloss
        )
        SELECT
            DATE_TRUNC('day', localdatestring) AS date,
            dpto_code,
            dpto_name,
            dpto_mpio_code,
            mpio_name,
            NULL, NULL,
            scope,
            subscope,
            COUNT(downloadspeed),
            AVG(downloadspeed),
            COUNT(uploadspeed),
            AVG(uploadspeed),
            COUNT(ping),
            AVG(ping),
            COUNT(jitter),
            AVG(jitter),
            COUNT(packetloss),
            AVG(packetloss)
        FROM {schema}.{table_name}
        WHERE scope = 'Municipal'
          AND subscope = 'Resto de municipio'
          AND DATE(localdatestring) = :date
        GROUP BY
            DATE_TRUNC('day', localdatestring),
            dpto_code,
            dpto_name,
            dpto_mpio_code,
            mpio_name,
            scope,
            subscope
        """),

        # ===============================
        # LOCALIDAD
        # ===============================
        text(f"""
        INSERT INTO {schema}.ambit_summary (
            date, dpto_code, dpto_name,
            dpto_mpio_code, mpio_name,
            locd_code, locd_name,
            scope, subscope,
            samples_dl, avg_downloadspeed,
            samples_ul, avg_uploadspeed,
            samples_pg, avg_ping,
            samples_jt, avg_jitter,
            samples_pl, avg_packetloss
        )
        SELECT
            DATE_TRUNC('day', localdatestring) AS date,
            dpto_code,
            dpto_name,
            dpto_mpio_code,
            mpio_name,
            locd_code,
            locd_name,
            scope,
            subscope,
            COUNT(downloadspeed),
            AVG(downloadspeed),
            COUNT(uploadspeed),
            AVG(uploadspeed),
            COUNT(ping),
            AVG(ping),
            COUNT(jitter),
            AVG(jitter),
            COUNT(packetloss),
            AVG(packetloss)
        FROM {schema}.{table_name}
        WHERE scope = 'Municipal'
          AND subscope = 'Localidad'
          AND DATE(localdatestring) = :date
        GROUP BY
            DATE_TRUNC('day', localdatestring),
            dpto_code,
            dpto_name,
            dpto_mpio_code,
            mpio_name,
            locd_code,
            locd_name,
            scope,
            subscope
        """),
    ]

    # --------------------------------------------------
    # EJECUCIÓN
    # --------------------------------------------------
    try:
        with engine.begin() as conn:
            conn.execute(delete_sql, {"date": date})

            for q in summary_queries:
                conn.execute(q, {"date": date})

        logging.info("[AMBITS] ambit_summary actualizado correctamente")

    except Exception:
        logging.exception("[AMBITS] Error insertando ambit_summary")
        raise

if __name__ == '__main__':
    # df_test = get_ambit_summary('Municipal', 'LETICIA', 'Septiembre')
    # print(df_test)

    # df_test = get_domain_data()
    # print(df_test.head())

    # meses = get_months('medux_x')
    # print(meses)

    # df_test = get_ambit_summary_model('Municipal', 'AGUACHICA - CESAR')
    # print(df_test)

    # df_test = get_quarter_summary(
    #     'Resto de municipio', 'IBAGUÉ', '2024-07-01')
    # print(df_test)

    print(get_ambit_filter_list('medux', 'Zona satelital'))
