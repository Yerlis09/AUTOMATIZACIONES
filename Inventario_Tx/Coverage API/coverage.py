from ast import literal_eval
import os
import re
import time
import pandas as pd
import numpy as np
import datetime
import shapely.geometry as geom
from shapely.prepared import prep
import geog
from geopy import distance
from PIL import Image
from sqlalchemy import create_engine, text

import config as cfg    # importamos las variables de config
# importamos la función para desencriptar las credencialescl
from decrypt import decrypt


Image.MAX_IMAGE_PIXELS = None  # Para poder procesar imagenes grandes

# Create a database connection using SQLAlchemy
engine = create_engine(
    f"postgresql://{decrypt(cfg.DB_USER)}:{decrypt(cfg.DB_PASS)}@{cfg.HOST}:{cfg.PORT}/{cfg.DATABASE}")


def circle_polygon(lat, lon, radius, n_points=20):
    """
    Returns a circular polygon with the given center coordinates and radius.

    Args:
        lat (float): The latitude of the center point.
        lon (float): The longitude of the center point.
        radius (float): The radius of the circle in kilometers.
        n_points (int): The number of vertices to use for the polygon. (default=20)

    Returns:
        circle : shapely.geometry.Polygon object
            A polygon object representing the circle with the specified parameters.
    """
    p = geom.Point([lon, lat])
    angles = np.linspace(0, 360, n_points)
    p_coords = np.array(p.coords)
    polygon = geog.propagate(p_coords, angles, radius)
    circle = geom.Polygon(polygon)
    return circle


def near_sectors(sitios, poligono, lat, lon):
    """
    Returns a pandas DataFrame containing the coordinates of points within a given polygon and their distances from a 
    reference point (lat, lon) in meters.

    Args:
        sitios (pandas.DataFrame): A DataFrame containing at least two columns named 'Latitud' and 'Longitud' with 
            float values representing the coordinates of points.
        poligono (shapely.geometry.Polygon): A polygon that represents the area of interest.
        lat (float): The latitude of the reference point.
        lon (float): The longitude of the reference point.

    Returns:
        pandas.DataFrame: A DataFrame containing the same columns as 'sitios' plus two additional columns 'coords'
        and 'dist'. The column 'coords' contains tuples with the latitude and longitude of each point. The column 
        'dist' contains the distance between each point and the reference point in meters.
    """
    points = list(zip(sitios['longitud'], sitios['latitud']))
    points_geo = [geom.Point(lon, lat) for lon, lat in points]
    prepared_polygon = prep(poligono)
    hits = filter(prepared_polygon.contains, points_geo)
    puntos = list((x.y, x.x) for x in hits)

    distancias = []
    for x in puntos:
        distancias.append(distance.geodesic((lat, lon), x).m)

    sitios['coords'] = list(zip(sitios.latitud, sitios.longitud))
    dist_dict = {puntos[i]: distancias[i] for i in range(len(puntos))}
    sitios['dist'] = sitios['coords'].map(dist_dict)
    sitios.dropna(subset=['dist'], inplace=True)
    return sitios


def get_px_color(path, in_lat, in_lon, bounds):
    im = Image.open(path).convert("RGBA")
    north, south, east, west = bounds[0], bounds[1], bounds[2], bounds[3]
    pixel_dist_ns = (north - south) / im.height
    pixel_dist_ew = (east - west) / im.width

    # Calculate distances (in pixels) between coverage PNG N,W coordinates and user input coordinates
    # (coordinates in pixels relative to upper left (0, 0) PNG coverage image)
    n_dist = abs((north - in_lat) / pixel_dist_ns)
    w_dist = abs((west - in_lon) / pixel_dist_ew)

    # Get pixel color im.getpixel(x, y)
    px_color = im.getpixel((w_dist, n_dist))
    return px_color


def query_database(tech):
    # Consultar diccionarios de coverturas georeferenciadas de la BD
    with engine.connect() as conn:
        if tech == 'OG':
            query = f"""SELECT georef
                        FROM inventario.cov_georef_info
                        WHERE tech = 'UNIRED'"""
            query_result = conn.execute(text(query)).fetchone()
            georef = literal_eval(query_result[0])
        elif tech == 'LTE':
            query1 = f"""SELECT georef
                FROM inventario.cov_georef_info
                WHERE tech = '{tech}'"""
            query_result1 = conn.execute(text(query1)).fetchone()
            georef1 = literal_eval(query_result1[0])
            
            query2 = f"""SELECT georef
                FROM inventario.cov_georef_info
                WHERE tech = 'UNIRED'"""
            query_result2 = conn.execute(text(query2)).fetchone()
            georef2 = literal_eval(query_result2[0])

            georef = georef1.copy()
            georef.update(georef2)
        else:
            query = f"""SELECT georef
            FROM inventario.cov_georef_info
            WHERE tech = '{tech}'"""
            query_result = conn.execute(text(query)).fetchone()
            georef = literal_eval(query_result[0])

    if tech == 'OG':
        query = f"""
                SELECT distinct codigo_unired as site, codigo_unired, departamento, municipio, latitud, longitud, mes
                FROM inventario.mapper_unired
                WHERE tech_5g = 'NO'
                GROUP BY site, codigo_unired, departamento, municipio, latitud, longitud, mes
                ORDER BY site;""" 
    elif tech == 'UNIRED':
        query = f"""
                SELECT distinct codigo_unired as site, site_name as nombre, departamento, municipio, latitud, longitud, mes
                FROM inventario.exclusion_unired_sites
                ORDER BY site;"""
    elif tech == 'LTE':
        query1 = f"""
                SELECT distinct sitio as site, nombre, latitud, longitud, id_regional
                FROM inventario.mapper_nacional
                WHERE tecnologia = '{tech}' and
                    sector ~ '^[0-9]+$' -- Check if the text is a numeric value
                    AND CAST(sector AS INTEGER) < 100   -- Exclude TIGO Sectors
                    AND sitio NOT LIKE '%%_558%%' -- Exclude Indoor Sectors
                GROUP BY site, nombre, latitud, longitud, id_regional
                ORDER BY site;"""
        query2 = f"""
                SELECT distinct codigo_unired as site, departamento, municipio, latitud, longitud
                FROM inventario.union_unired_sites
                ORDER BY site;"""
    else:    
        query = f"""
                SELECT distinct sitio as site, nombre, latitud, longitud, id_regional
                FROM inventario.mapper_nacional
                WHERE tecnologia = '{tech}' and
                    sector ~ '^[0-9]+$' -- Check if the text is a numeric value
                    AND CAST(sector AS INTEGER) < 100   -- Exclude TIGO Sectors
                    AND sitio NOT LIKE '%%_558%%' -- Exclude Indoor Sectors
                GROUP BY site, nombre, latitud, longitud, id_regional
                ORDER BY site;"""

    with engine.connect() as conn:
        if tech == 'LTE':
            map_data1 = pd.read_sql(text(query1), conn)
            map_data2 = pd.read_sql(text(query2), conn)
            map_data2["nombre"] = map_data2['departamento'] + ", " + map_data2['municipio']
            map_data2 = map_data2.drop(columns=['departamento', 'municipio'])

            map_data2_renamed = map_data2.rename(columns={
                'nombre': 'nombre_2',
                'latitud': 'latitud_2',
                'longitud': 'longitud_2',
                'site': 'site'  
            })
            map_data = pd.merge(map_data1, map_data2_renamed, on='site', how='outer')
            map_data['nombre'] = map_data['nombre'].fillna(map_data['nombre_2'])
            map_data['latitud'] = map_data['latitud'].fillna(map_data['latitud_2'])
            map_data['longitud'] = map_data['longitud'].fillna(map_data['longitud_2'])
            map_data = map_data.drop(columns=['nombre_2', 'latitud_2', 'longitud_2'])
            print(map_data)

        else:
            map_data = pd.read_sql(text(query), conn)

    georef_rows = []
    for region, files in georef.items():
        for fname, bounds in files.items():
            georef_rows.append({
                "region": region,
                "file":   fname,
                "north":  bounds["north"],
                "south":  bounds["south"],
                "east":   bounds["east"],
                "west":   bounds["west"],
            })
    df_georef = pd.DataFrame(georef_rows)

    df_map = map_data.copy()  

    excel_path = "coverage_export.xlsx"
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df_georef.to_excel(writer, sheet_name="georef", index=False)
        df_map   .to_excel(writer, sheet_name="map_data", index=False)

    print(f"✅ Exportado Excel en: {excel_path}")
    return georef, map_data


def calc_cobertura(lat, lon, tech, georef, map_data):

    #print(lat)
    #print(lon)
    
    map_data.latitud = pd.to_numeric(map_data.latitud, errors='coerce')
    map_data.longitud = pd.to_numeric(map_data.longitud, errors='coerce')

    #print(map_data.latitud)
    #print(map_data.longitud)

    # Encontrar los sitios dentro del radio del poligono circular de la coordenada dada
    map_data_temp = map_data.copy()
    filtered_df = near_sectors(
        map_data_temp, circle_polygon(lat, lon, cfg.RADIO_PRED*1000), lat, lon)
    # seleccionar los 6 sitios mas cercanos
    filtered_df = filtered_df.nsmallest(6, 'dist')
    filtered_df.reset_index(inplace=True)

    if filtered_df.shape[0] != 0:
        # GENERAR IMAGEN DE COBERTURA
        # Determinar la regional a la que corresponden las coordenadas ingresadas
        cov_px_color_list = []
        cov_msg = 'Sin cobertura'

        for reg in georef.keys():
            cov_png = georef[reg]
            for key in cov_png:
                north = cov_png[key]['north']
                south = cov_png[key]['south']
                east = cov_png[key]['east']
                west = cov_png[key]['west']
                png_bounds = [(north, east), (south, east),
                              (south, west), (north, west)]
                # Validar en que imagen de cobertura se ubican las coordenadas ingresadas
                if geom.Polygon(png_bounds).contains(geom.Point(lat, lon)):
                    if reg in cfg.reg_path_dif:
                        png_path = cfg.OUT_PATH + tech + '/' + reg + '/' + key
                    else:
                        png_path = cfg.OUT_PATH + tech + '/' + reg + '/files/' + key
                    cov_px_color_list.append(get_px_color(
                        png_path, lat, lon, [north, south, east, west]))

        if len(cov_px_color_list) > 0:
            # Buscar el color en el diccionario
            cov_msg_list = []
            for cov_px_color in cov_px_color_list:
                for key, value in cfg.cov_color.items():
                    if cov_px_color in value:
                        cov_msg = key.split(',')
                        cov_msg_list.append([(f'{cov_msg[0]}: {cov_msg[1]}') if tech == 'LTE' or tech == 'UNIRED' or tech == 'NR' else (
                            f'{cov_msg[0]}: {cov_msg[2]}'), int(cov_msg[3])])
                        break
                else:
                    cov_msg_list.append(['Color no definido', 9999])
            # Use the min function with a lambda expression to compare by the second element of each sublist
            cov_with_lowest_value = min(
                cov_msg_list, key=lambda x: x[1])
            # Access the first element of the sublist with the second lowest value
            cov_msg = cov_with_lowest_value[0]
            return filtered_df, cov_msg
        else:
            return None, None
    else:
        return None, None

def get_encendido():
    query = "SELECT * FROM inventario.encendido_sitios_unired"
    try:
        with engine.connect() as conn:
            data = pd.read_sql(text(query), conn)
        return data
    except:
        return pd.DataFrame()

def convertir_fecha(fecha):
    if isinstance(fecha, datetime.date):
        fecha = fecha.strftime('%Y-%m-%d')
    fecha_obj = datetime.datetime.strptime(fecha, '%Y-%m-%d')
    mes_abrev = fecha_obj.strftime('%b').lower()
    anio_abrev = str(fecha_obj.year)[2:]
    return f'{mes_abrev}-{anio_abrev}'

def process_coordinates(json_data):
    tech_list = json_data['tech']
    info_db = {}
    info_db_2 = {}
    for tech in tech_list:
        info_db[f'geo_ref_{tech}'], info_db[f'df_db_{tech}'] = query_database(tech)
        
        if tech == "UNIRED":
            info_db_2[f'geo_ref_UNIRED'], info_db_2[f'df_db_UNIRED'] = query_database("OG")

    result = []

    for key, item in json_data["coords"].items():
        cov_dict = {
            "key": key,
            'latitude': item['latitude'],
            'longitude': item['longitude'],
        }
        for tech in tech_list:
            if item['latitude'] != 9999:
                site_df, cov_msg = calc_cobertura(
                    item['latitude'], item['longitude'], tech, info_db[f'geo_ref_{tech}'], info_db[f'df_db_{tech}'])

                if tech == "UNIRED":
                    site_df_2, cov_msg_2 = calc_cobertura(
                        item['latitude'], item['longitude'], tech, info_db_2[f'geo_ref_UNIRED'], info_db_2[f'df_db_UNIRED'])

                if cov_msg:
                    if tech == 'LTE':
                        coverage, signal_level = cov_msg.split(':')
                        site_code = site_df.loc[0]['site']            
                        site_name = site_df.loc[0]['nombre']
                        site_distance = site_df.loc[0]['dist']

                        cov_dict[f'{tech}_coverage'] = coverage
                        cov_dict[f'{tech}_signal_level'] = signal_level.strip()
                        cov_dict[f'{tech}_site_code'] = site_code
                        cov_dict[f'{tech}_site_name'] = site_name
                        cov_dict[f'{tech}_site_distance'] = round(site_distance, 2)

                    elif tech == 'UNIRED':
                       
                        coverage, signal_level = cov_msg.split(':')
                        site_code = site_df.loc[0]['site']
                        site_name = site_df.loc[0]['nombre']
                        site_distance = site_df.loc[0]['dist']

                        cov_dict[f'{tech}_coverage'] = coverage
                        cov_dict[f'{tech}_signal_level'] = signal_level.strip()
                        cov_dict[f'{tech}_site_code'] = site_code
                        cov_dict[f'{tech}_site_name'] = site_name
                        cov_dict[f'{tech}_site_distance'] = round(site_distance, 2)
                        cov_dict[f'{tech}_deployment_month'] = site_df.loc[0]['mes']
                        print("--------------------------------------------------------")
                        print(cov_dict)
                    
                    else:
                        coverage, signal_level = cov_msg.split(':')
                        site_code = site_df.loc[0]['site']
                        site_name = site_df.loc[0]['nombre']
                        site_distance = site_df.loc[0]['dist']

                        cov_dict[f'{tech}_coverage'] = coverage
                        cov_dict[f'{tech}_signal_level'] = signal_level.strip()
                        cov_dict[f'{tech}_site_code'] = site_code
                        cov_dict[f'{tech}_site_name'] = site_name
                        cov_dict[f'{tech}_site_distance'] = round(site_distance, 2)
                else:
                    cov_dict[f'{tech}_coverage'] = 'Sin cobertura'

                    if tech == "UNIRED":
                        map_data_0 = get_encendido()
                        if site_df_2:
                            site_code = site_df_2.loc[0]['site']
                            if site_code in map_data_0['id_unired'].values:
                                deployment_month = map_data_0[map_data_0['id_unired'] == site_code]['fecha_encendido'].iloc[0].date()
                                cov_dict[f'{tech}_coverage'] = 'Actualizado'
                                cov_dict[f'{tech}_deployment_month'] = convertir_fecha(deployment_month)

                    cov_dict[f'{tech}_signal_level'] = ''
                    cov_dict[f'{tech}_site_code'] = ''
                    cov_dict[f'{tech}_site_name'] = ''
                    cov_dict[f'{tech}_site_distance'] = ''
            else:
                cov_dict[f'{tech}_coverage'] = 'Coordenada inválida'
                cov_dict[f'{tech}_signal_level'] = ''
                cov_dict[f'{tech}_site_code'] = ''
                cov_dict[f'{tech}_site_name'] = ''
                cov_dict[f'{tech}_site_distance'] = ''
        result.append(cov_dict)
    print("result : ")
    print(result)
    return result


def check_coordinates_format(latitude, longitude):
    # Regular expressions for latitude and longitude validation
    latitude_pattern = r"^[-+]?([1-8]?\d(\.\d+)?|90(\.0+)?)"
    longitude_pattern = r"^[-+]?(180(\.0+)?|((1[0-7]\d)|([1-9]?\d))(\.\d+)?)$"

    # Convert latitude and longitude to string format for validation
    lat_str = str(latitude)
    lon_str = str(longitude)

    # Check if the latitude and longitude are within valid ranges
    if re.match(latitude_pattern, lat_str) and re.match(longitude_pattern, lon_str):
        return latitude, longitude
    return 9999, 9999



if __name__ == "__main__":

    #coordenadas = {
    #    "coords": {
    #        "item2": {
    #        "latitude": 6.2404,
    #        "longitude": -75.5929
    #        }
    #    },
    #    "tech": ['NR']
    #}
    #cobertura = process_coordinates(coordenadas)
    #print(cobertura)

    #-3.800360
    #-70.323738

    # Record the start time
    print('Start...')
    start_time = time.time()

    techs = ['UNIRED']
    df = pd.read_excel(
        "C:/Users/RMURCIAGI/Downloads/coordenadas EMG 05112024_CoordUnicas.xlsx")
    df_filtered = df[['latitude', 'longitude']].copy()

    # Apply the function to the DataFrame
    df_filtered[['latitude', 'longitude']] = df_filtered.apply(lambda row: check_coordinates_format(
        row['latitude'], row['longitude']), axis=1, result_type='expand')
    coords_dict = df_filtered.to_dict('index')

    query_dict = {"coords": coords_dict,
                  "tech": techs}
    json_response = process_coordinates(query_dict)

    # Convert API response JSON to DataFrame
    api_df = pd.DataFrame(json_response)
    api_df = api_df[api_df.columns.difference(
        ['key', 'latitude', 'longitude'])]

    # Merge DataFrames based on the "key" column
    merged_df = pd.merge(
        df, api_df, left_index=True, right_index=True, how='left')

    if 'NR' in techs:
            merged_df['NR_site_code'] = merged_df['NR_site_code'] + \
                ' - ' + merged_df['NR_site_name']
            merged_df.drop(
                columns=['NR_site_name'], inplace=True)
            merged_df = merged_df.rename(
                columns={'NRcoverage': 'NR Cobertura', 'NR_signal_level': 'NR Nivel de señal',
                        'NR_site_code': 'NR Sitio más cercano', 'NR_site_distance':
                        'NR Distancia (mts)'})

    if 'UNIRED' in techs:
            merged_df['UNIRED_site_code'] = merged_df['UNIRED_site_code'] + \
                ' - ' + merged_df['UNIRED_site_name']
            merged_df.drop(
                columns=['UNIRED_site_name'], inplace=True)
            merged_df = merged_df.rename(
                columns={'UNIRED_coverage': 'UNIRED Cobertura', 'UNIRED_signal_level': 'UNIRED Nivel de señal',
                        'UNIRED_site_code': 'UNIRED Sitio más cercano', 'UNIRED_site_distance':
                        'UNIRED Distancia (mts)'})

    if 'LTE' in techs:
        #print(merged_df.columns)
        merged_df['LTE_site_code'] = merged_df['LTE_site_code'] + \
            ' - ' + merged_df['LTE_site_name']
        merged_df.drop(
            columns=['LTE_site_name'], inplace=True)
        merged_df = merged_df.rename(
            columns={'LTE_coverage': 'LTE Cobertura', 'LTE_signal_level': 'LTE Nivel de señal',
                     'LTE_site_code': 'LTE Sitio más cercano', 'LTE_site_distance':
                     'LTE Distancia (mts)'})
        
    if 'UMTS' in techs:
        merged_df['UMTS_site_code'] = merged_df['UMTS_site_code'] + \
            ' - ' + merged_df['UMTS_site_name']
        merged_df.drop(
            columns=['UMTS_site_name'], inplace=True)
        merged_df = merged_df.rename(
            columns={'UMTS_coverage': 'UMTS Cobertura', 'UMTS_signal_level': 'UMTS Nivel de señal',
                     'UMTS_site_code': 'UMTS Sitio más cercano', 'UMTS_site_distance':
                     'UMTS Distancia (mts)'})
        
    merged_df.to_excel(
        'C:/Users/RMURCIAGI/Downloads/coordenadas EMG 05112024_CoordUnicas.xlsx - Cobertura.xlsx', index=False)

    # Record the end time
    end_time = time.time()

    # Calculate the elapsed time
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time} seconds")
