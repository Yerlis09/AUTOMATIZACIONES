from ast import literal_eval
from datetime import datetime, timedelta
import sqlite3
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
import pandas as pd

import config as cfg
from decrypt import decrypt

# Create connection to PostgreSQL
engine = create_engine(
    f'postgresql://{decrypt(cfg.DB_USER)}:{decrypt(cfg.DB_PASS)}@{cfg.HOST}:{cfg.PORT}/{cfg.DATABASE}')

def save_new_unired_to_sql(df, name):
    if name == "union":
        res = "union_unired_sites"
    if name == "exclusion":
        res = "exclusion_unired_sites"
    try:
        with engine.connect() as conn:
            df.to_sql(name=res, con=engine, schema='inventario',  if_exists='replace', index=False)
    except Exception as e:
        print(f"Error al guardar el DataFrame en la base de datos: {e}")
        return None

def save_encendido_to_sql(df):
    try:
        with engine.connect() as conn:
            df.to_sql(name="encendido_sitios_unired", con=engine, schema='inventario',  if_exists='replace', index=False)
    except Exception as e:
        print(f"Error al guardar el DataFrame en la base de datos: {e}")
        return None

def get_regionales():
    # Establish a connection and execute the query
    with engine.connect() as conn:
        # Execute a SELECT query to retrieve data from your table
        query = conn.execute(text("SELECT * FROM cab.grupos"))

        # Fetch all rows from the result set
        rows = query.fetchall()
    regionales = [t[1] for t in rows]
    return regionales


def get_assigned_incidents(regional=None):
    with engine.connect() as conn:
        if regional:
            query_sql = f"""
            SELECT cab.incidentes.numero_incidente, cab.estados.estado_name, cab.grupos.grupo_name,
                cab.incidentes.fecha_creacion, cab.incidentes.resumen, cab.incidentes.tipificacion,
                cab.incidentes.cliente, cab.incidentes.originador, cab.incidentes.linea_que_presenta_la_falla,
                cab.incidentes.notas, cab.incidentes.latitud, cab.incidentes.longitud, cab.incidentes.fecha_reasignado,
                cab.incidentes.fecha_escalado
            FROM cab.incidentes
            INNER JOIN cab.estados ON cab.incidentes.estado = cab.estados.estado_id
            INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.incidentes.estado IN (3, 5, 6) AND cab.grupos.grupo_name = 'INGENIERIA RF {regional}';"""
        else:
            query_sql = """
            SELECT cab.incidentes.numero_incidente, cab.estados.estado_name, cab.grupos.grupo_name,
                cab.incidentes.fecha_creacion, cab.incidentes.resumen, cab.incidentes.tipificacion,
                cab.incidentes.cliente, cab.incidentes.originador, cab.incidentes.linea_que_presenta_la_falla,
                cab.incidentes.notas, cab.incidentes.latitud, cab.incidentes.longitud, cab.incidentes.fecha_reasignado,
                cab.incidentes.fecha_escalado
            FROM cab.incidentes
            INNER JOIN cab.estados ON cab.incidentes.estado = cab.estados.estado_id
            INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.incidentes.estado IN (3, 5, 6);"""
        # Execute the query and retrieve data into a Pandas DataFrame
        df_assigned = pd.read_sql_query(text(query_sql), conn)
    return df_assigned


def get_assigned_resume(regional=None):
    with engine.connect() as conn:
        if regional:
            query_sql = f"""
            SELECT cab.grupos.grupo_name as regional, cab.assigned_inc.cantidad, cab.assigned_inc.fecha
            FROM cab.assigned_inc
            INNER JOIN cab.grupos ON cab.assigned_inc.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.grupos.grupo_name = '{regional}';"""
        else:
            query_sql = """
            SELECT cab.grupos.grupo_name as regional, cab.assigned_inc.cantidad, cab.assigned_inc.fecha
            FROM cab.assigned_inc
            INNER JOIN cab.grupos ON cab.assigned_inc.grupo_asignado = cab.grupos.grupo_id;"""
        # Execute the query and retrieve data into a Pandas DataFrame
        df_assigned_hist = pd.read_sql_query(text(query_sql), conn)
    return df_assigned_hist


def get_escaladed_incidents(regional=None):
    with engine.connect() as conn:
        if regional:
            query_sql = f"""
            SELECT cab.grupos.grupo_name as regional, COUNT(cab.incidentes.numero_incidente) AS cantidad, EXTRACT(WEEK FROM TO_DATE(cab.incidentes.fecha_escalado, 'YYYY-MM-DD')) AS semana
            FROM cab.incidentes
            INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.incidentes.fecha_escalado IS NOT NULL AND cab.grupos.grupo_name = '{regional}'
            GROUP BY semana, regional;"""
        else:
            query_sql = """
            SELECT cab.grupos.grupo_name as regional, COUNT(cab.incidentes.numero_incidente) AS cantidad, EXTRACT(WEEK FROM TO_DATE(cab.incidentes.fecha_escalado, 'YYYY-MM-DD')) AS semana
            FROM cab.incidentes
            INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.incidentes.fecha_escalado IS NOT NULL
            GROUP BY semana, regional;"""
        # Execute the query and retrieve data into a Pandas DataFrame
        df_escaladed_hist = pd.read_sql_query(text(query_sql), conn)
    return df_escaladed_hist


def get_resolved_incidents(regional=None):
    with engine.connect() as conn:
        if regional:
            query_sql = f"""
            SELECT cab.grupos.grupo_name as regional, COUNT(cab.incidentes.numero_incidente) AS cantidad, EXTRACT(WEEK FROM cab.incidentes.fecha_resolucion) AS semana
            FROM cab.incidentes
            INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.incidentes.estado IN (1, 2) AND cab.incidentes.fecha_resolucion IS NOT NULL AND cab.incidentes.fecha_resolucion >= '2024-01-01 00:00:00' AND cab.grupos.grupo_name = '{regional}'
            GROUP BY semana, cab.grupos.grupo_name
            ORDER BY semana;"""
        else:
            query_sql = """
            SELECT cab.grupos.grupo_name as regional, COUNT(cab.incidentes.numero_incidente) AS cantidad, EXTRACT(WEEK FROM cab.incidentes.fecha_resolucion) AS semana
            FROM cab.incidentes
            INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.incidentes.estado IN (1, 2) AND cab.incidentes.fecha_resolucion IS NOT NULL AND cab.incidentes.fecha_resolucion >= '2024-01-01 00:00:00'
            GROUP BY semana, cab.grupos.grupo_name
            ORDER BY semana;"""
        # Execute the query and retrieve data into a Pandas DataFrame
        df_resolved_hist = pd.read_sql_query(text(query_sql), conn)
    return df_resolved_hist


def get_average_days_elapsed(regional=None):
    with engine.connect() as conn:
        if regional:
            query_sql = f"""
            SELECT TO_CHAR(fecha_creacion, 'YYYY-MM') AS month,
                AVG(EXTRACT(EPOCH FROM (fecha_resolucion - fecha_creacion)) / 86400) AS average_days_elapsed
            FROM cab.incidentes
            INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
            WHERE cab.grupos.grupo_name = '{regional}' AND cab.incidentes.fecha_creacion >= '2023-03-01 00:00:00'
            GROUP BY month
            HAVING AVG(EXTRACT(EPOCH FROM (fecha_resolucion - fecha_creacion)) / 86400) IS NOT NULL
            ORDER BY month;"""
        else:
            query_sql = """
            SELECT TO_CHAR(fecha_creacion, 'YYYY-MM') AS month,
                AVG(EXTRACT(EPOCH FROM (fecha_resolucion - fecha_creacion)) / 86400) AS average_days_elapsed
            FROM cab.incidentes
            WHERE cab.incidentes.fecha_creacion >= '2023-03-01 00:00:00'
            GROUP BY month
            HAVING AVG(EXTRACT(EPOCH FROM (fecha_resolucion - fecha_creacion)) / 86400) IS NOT NULL
            ORDER BY month;"""
        # Execute the query and retrieve data into a Pandas DataFrame
        df_days_elapsed = pd.read_sql_query(text(query_sql), conn)
    return df_days_elapsed


def get_cinums(cellids_list):
    """
    Get CINUMs based on a list of cell IDs. 
    """
    # Construct the SQL query
    query_template = "SELECT cell_id as int_cellid, cinum as cellname FROM inventario.mapper_nacional WHERE "
    conditions = " OR ".join(
        [f"(cell_id = '{ci}' AND tecnologia = '{tech}')" for ci, tech in cellids_list])
    sql_query = query_template + conditions

    with engine.connect() as conn:
        sql_query = pd.read_sql_query(text(sql_query), conn)

    return sql_query


def get_cellnames(cinums_list):
    """
    Get cell names based on a list of cell IDs.

    Parameters:
    - cellids_list: a list of cell IDs to retrieve names for

    Returns:
    - cell_name: a list of tuples containing cell_id and cinum for the given cell IDs
    """
    sql_query = f"""
    SELECT cinum, mtx_site_id || ' - ' || nombre AS cellname
    FROM inventario.mapper_nacional
    WHERE cinum in ('{"', '".join(str(element) for element in cinums_list)}');"""

    with engine.connect() as conn:
        sql_query = pd.read_sql_query(text(sql_query), conn)

    return sql_query


def get_coordinates(cinum):
    sql_query = f"""SELECT latitud, longitud FROM inventario.mapper_nacional WHERE cinum = '{cinum}';"""

    with engine.connect() as conn:
        sql_query = pd.read_sql_query(text(sql_query), conn)
    return sql_query


def insert_log_event(service_id, records=1, user='system', incident=''):
    incident_value = 'NULL' if not incident else f"'{incident}'"
    sql_query = f"""INSERT INTO cab.use_log(date, service, records, username, incident)
    VALUES('{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}', {service_id}, {records}, '{user}', {incident_value});"""

    with engine.connect() as conn:
        conn.execute(text(sql_query))
        conn.commit()


def get_encendido():
    query = "SELECT * FROM inventario.encendido_sitios_unired"
    try:
        with engine.connect() as conn:
            data = pd.read_sql(text(query), conn)
        return data
    except:
        return pd.DataFrame()
    

def get_georef_info(tech):
    try:
        with engine.connect() as conn:
            # Consultar diccionarios de coverturas georeferenciadas de la BD
            result = conn.execute(
                text(f"SELECT georef FROM inventario.cov_georef_info WHERE tech = '{tech}'")).fetchone()
            return result
    except:
        return None


def get_mapper_info(tech):
    if tech == 'OG':
        query = f"""
                SELECT distinct codigo_sitio as site, codigo_unired, departamento, municipio, latitud, longitud, mes
                FROM inventario.mapper_unired
                WHERE tech_5g = 'NO'
                GROUP BY site, codigo_unired, departamento, municipio, latitud, longitud, mes
                ORDER BY site;"""  
    elif  tech == 'UNIRED':
        query = f"""
                SELECT *
                FROM inventario.exclusion_unired_sites
                GROUP BY site, codigo_unired, departamento, municipio, latitud, longitud, mes
                ORDER BY site;"""
    else:
        query = f"""SELECT MTX_Site_ID, Sitio, Sector, Nombre, Tecnologia, Banda, Latitud, Longitud, Altura_SNM,
                AZIMUT_SECTOR, Beam_Width, Centro_Radiacion, Tilt_Mecanico, Tilt_Electrico, Vendor, PCI, SCRCODE, ARFCN,
                Estado, Id_Regional, DEPTO, MUNIC, Cod_Ubicacion
                FROM inventario.mapper_nacional
                WHERE Tecnologia = '{tech}'
                ORDER BY MTX_Site_ID;"""
    try:
        with engine.connect() as conn:
            map_data = pd.read_sql(text(query), conn)

        return map_data
    except:
        return pd.DataFrame()


def get_acbt_info_site(site):
    query = f"""SELECT eutrancellfdd, alta_carga__bajo_th
                FROM cab.lte_bbh_week
                WHERE eutrancellfdd LIKE :site
                AND alta_carga__bajo_th = 1;"""
    try:
        with engine.connect() as conn:
            acbt_df = pd.read_sql(text(query), conn, params={"site": f"%{site}%"})
        items_acbt = ", ".join(acbt_df["eutrancellfdd"].tolist())
        if items_acbt == "":
            return "Ninguno"
        else:
            return items_acbt
    except Exception as e:
        print(f"Error al ejecutar la consulta: {e}")
        return pd.DataFrame()


def get_acbt_info(cells):
    cells = "', '".join(cells).join(["'", "'"])
    query = f"""SELECT week, eutrancellfdd, users_rrconnected_avg, throughputcell_dl_mbps,
            prb_dl_avail,  prb_dl_used, cqi, banda_bw, alta_carga, bajo_throughput, alta_carga__bajo_th
            FROM cab.lte_bbh_week
            WHERE eutrancellfdd IN ({cells});"""
    try:
        with engine.connect() as conn:
            acbt_df = pd.read_sql(text(query), conn)
        return acbt_df
    except:
        return pd.DataFrame()


def get_acbt_info_sqlite(cells):
    cells = "', '".join(cells).join(["'", "'"])
    query = f"""SELECT year, week, eutrancellfdd, users_rrconnected_avg, throughputcell_dl_mbps,
            prb_dl_avail,  prb_dl_used, cqi, banda_bw, alta_carga, bajo_throughput, alta_carga__bajo_th
            FROM lte_bbh_week
            WHERE eutrancellfdd IN ({cells});"""
    # Abrir conexión a DB SQLite
    conn = sqlite3.connect(cfg.DB_NAME + '.sqlite', check_same_thread=False)
    acbt_df = pd.read_sql(query, conn)
    return acbt_df


def get_latest_incidents():
    yesterday = datetime.now() - timedelta(days=1)
    yesterday = yesterday.strftime('%Y-%m-%d')
    query = f"""
    SELECT cab.incidentes.numero_incidente, cab.grupos.grupo_name, cab.incidentes.linea_que_presenta_la_falla, cab.incidentes.latitud, cab.incidentes.longitud
    FROM cab.incidentes
    INNER JOIN cab.estados ON cab.incidentes.estado = cab.estados.estado_id
    INNER JOIN cab.grupos ON cab.incidentes.grupo_asignado = cab.grupos.grupo_id
    WHERE cab.incidentes.fecha_escalado  = '{yesterday}';"""
    try:
        with engine.connect() as conn:
            inc_df = pd.read_sql(text(query), conn)
            return inc_df
    except OperationalError:
        return "Error al conectar con la base de datos"


if __name__ == '__main__':
    # regs = get_regionales()
    # df = get_assigned_incidents('SURORIENTE')
    # print(regs)
    # print(df.head())

    # cname = get_cellname(['7F1D901', '7F1D904', 'abcdfg'])
    # print(cname)

    insert_log_event(7, 1, 'aurautomat')

    # data = get_acbt_info(['MLL_TCAL_540614_006', 'MLE_TBOG_520433_004'])
    # print(data)

    # df = get_mapper_info('LTE')
    # print(df.head())

    # df = get_acbt_info_sqlite(
    #     ['MLE_TMET_520595_001', 'MLB_TMET_510068_002', 'MLB_TMET_510344_001'])
    # print(df.head())

    # result_query = get_georef_info('LTE')
    # georef = literal_eval(result_query[0])
    # print(georef)
    
    # print(get_coordinates('MLE_TBOG_520231_004'))

    # print(get_latest_incidents())
