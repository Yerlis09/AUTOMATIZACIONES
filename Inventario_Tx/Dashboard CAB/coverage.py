# import sqlite3
from math import sqrt
from base64 import b64encode
from ast import literal_eval
import pandas as pd
import numpy as np
import shapely.geometry as geom
from shapely.prepared import prep
import geog
import folium
from folium import plugins
from folium.plugins import FloatImage
from geopy import distance, Point
from PIL import Image, ImageChops, ImageDraw

import config as cfg    # importamos las variables de config
import database as db

Image.MAX_IMAGE_PIXELS = None  # Para poder procesar imagenes grandes


################## GENERAR MAPA ####################################################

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
    polygon = geog.propagate(p.coords, angles, radius)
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
    points_geo = [geom.Point(i, i) for i in points]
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


def get_concat_h_cut(im1, im2):
    """
    Concatenates two images horizontally and returns the resulting image.

    Args:
        im1 (PIL.Image): The first image to concatenate.
        im2 (PIL.Image): The second image to concatenate.

    Returns:
        PIL.Image: The concatenated image.
    """
    dst = Image.new('RGBA', (im1.width + im2.width,
                    min(im1.height, im2.height)))
    dst.paste(im1, (0, 0))
    dst.paste(im2, (im1.width, 0))
    return dst


def get_concat_v_cut(im1, im2):
    """
    Concatenates two images vertically and returns the resulting image.

    Args:
        im1 (PIL.Image): The first image to concatenate.
        im2 (PIL.Image): The second image to concatenate.

    Returns:
        PIL.Image: The concatenated image.
    """
    dst = Image.new(
        'RGBA', (min(im1.width, im2.width), im1.height + im2.height))
    dst.paste(im1, (0, 0))
    dst.paste(im2, (0, im1.height))
    return dst


def crop_coverage_image(path, in_lat, in_lon, orig_bounds, r):
    """
    Crops an image at a certain distance (r) from the input coordinates (in_lat, in_lon) and saves it to disk.

    Args:
        path (str): The file path of the coverage image.
        in_lat (float): The latitude of the input point.
        in_lon (float): The longitude of the input point.
        orig_bounds (tuple): A tuple containing two tuples representing the north-east and south-west bounds of the 
            coverage image.
        r (float): The radius in km of the circular area around the input point to crop the image. 

    Returns:
        None
    """
    im = Image.open(path).convert("RGBA")
    north = orig_bounds[0][0]
    south = orig_bounds[1][0]
    east = orig_bounds[0][1]
    west = orig_bounds[1][1]
    pixel_dist_ns = (north - south) / im.height
    pixel_dist_ew = (east - west) / im.width

    # Calculate pixel distance (resolution of coverage image)
    dist_w = distance.geodesic((north, east), (north, west)).m
    dist_h = distance.geodesic((north, east), (south, east)).m
    px_res_w = dist_w / im.width
    px_res_h = dist_h / im.height

    # Calculate distances (in pixels) between coverage PNG N,W coordinates and user input coordinates
    # (coordinates in pixels relative to upper left (0, 0) PNG coverage image)
    n_dist = abs((north - in_lat) / pixel_dist_ns)
    w_dist = abs((west - in_lon) / pixel_dist_ew)

    # Offset in pixels to calculate the vertices of a square of r Km of diagonal distance from center
    px_offset_w = r*1000 / px_res_w
    px_offset_h = r*1000 / px_res_h

    # Crop coverage image
    # The top left coordinates correspond to (x, y) = (left, upper), and the bottom right coordinates
    # correspond to (x, y) = (right, lower)
    im_crop = im.crop((w_dist - px_offset_w, n_dist - px_offset_h,
                      w_dist + px_offset_w, n_dist + px_offset_h))
    im_crop.save(cfg.TEMP_PATH + 'crop_img.png')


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


def crop_to_circle(img_path):
    """
    Crops an image to a circular shape and saves it to disk.

    Args:
        img_path (str): The file path of the input image.

    Returns:
        None
    """
    im = Image.open(img_path).convert('RGBA')
    bigsize = (im.size[0] * 3, im.size[1] * 3)
    mask = Image.new('L', bigsize, 0)
    ImageDraw.Draw(mask).ellipse((0, 0) + bigsize, fill=255)
    mask = mask.resize(im.size, Image.Resampling.LANCZOS)
    mask = ImageChops.darker(mask, im.split()[-1])
    im.putalpha(mask)
    im.save(cfg.TEMP_PATH + 'round_img.png')


def generar_mapa(lat, lon, tech):
    if tech == 'LTE':
        map_path = './maps/Map_4G.html'
        tem_path = cfg.OUT_PATH + 'Tematicos/tematico_lte.png'
    else:
        map_path = './maps/Map_3G.html'
        tem_path = cfg.OUT_PATH + 'Tematicos/tematico_umts.png'

    # Consultar diccionarios de coverturas georeferenciadas de la BD Nube
    result = db.get_georef_info(tech)
    if result is None:
        return None, 'No se puede consultar la cobertura en este momento'
    georef = literal_eval(result[0])
    map_data = db.get_mapper_info(tech)
    print("Data antes", map_data.columns)
    if not map_data.empty:
        if tech == 'LTE':
            map_data = map_data[(pd.to_numeric(map_data['sector'], errors='coerce') < 100) &
                                (~map_data['sitio'].str.contains('_558', na=False))]
        else:
            map_data = map_data[(map_data['sector'].apply(lambda x: isinstance(x, str))) &
                                (~map_data['sitio'].str.contains('_558', na=False))]

        # Seleccionar un sector por sitio eliminando duplicados en 'Sitio'
        filtered_df = map_data.copy()
        filtered_df.drop_duplicates(
            subset=['sitio'], keep='first', inplace=True)

        filtered_df.latitud = pd.to_numeric(
            filtered_df.latitud, errors='coerce')
        filtered_df.longitud = pd.to_numeric(
            filtered_df.longitud, errors='coerce')
        
        print("data inter", filtered_df.columns)

        # Encontrar los sitios dentro del radio del poligono circular de la coordenada dada
        filtered_df = near_sectors(filtered_df, circle_polygon(
            lat, lon, cfg.RADIO*1000), lat, lon)
        print("sectores", filtered_df.columns)
        # seleccionar los 8 sitios mas cercanos
        filtered_df = filtered_df.nsmallest(8, 'dist')
        filtered_df.reset_index(inplace=True)

        print("data despies", filtered_df.columns)

        if filtered_df.shape[0] != 0:
            # GENERAR IMAGEN DE COBERTURA
            # Determinar con que imagenes de cobertura se cruza el poligono de cobertura deseado
            # (r km de radio perpendicular al origen)
            origin = Point(lat, lon)
            cov_img = []
            bounds = []
            for angle in range(45, 360, 90):
                destination = distance.geodesic(
                    kilometers=cfg.RADIO*sqrt(2)).destination(origin, angle)
                lat2, lon2 = destination.latitude, destination.longitude
                bounds.append((lat2, lon2))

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
                        cov_px_color_list.append(
                            [get_px_color(png_path, lat, lon, [north, south, east, west]), reg])

            # Buscar el color en el diccionario
            cov_msg_list = []
            for cov_px_color in cov_px_color_list:
                for key, value in cfg.cov_color.items():
                    color = cov_px_color[0]
                    reg = cov_px_color[1]
                    if color in value:
                        cov_msg = key.split(',')
                        cov_msg_list.append([(f'{cov_msg[0]}: {cov_msg[1]}') if tech == 'LTE' else (
                            f'{cov_msg[0]}: {cov_msg[2]}'), int(cov_msg[3]), reg])
                        break
                else:
                    cov_msg_list.append(['Color no definido', 9999], reg)
            if len(cov_msg_list) > 0:
                # Use the min function with a lambda expression to compare by the second element of each sublist
                cov_with_lowest_value = min(cov_msg_list, key=lambda x: x[1])
                # Access the first element of the sublist with the second lowest value
                cov_msg = cov_with_lowest_value[0]
                regional = cov_with_lowest_value[2]

                for reg in georef.keys():
                    cov_png = georef[reg]
                    for key in cov_png:
                        north = cov_png[key]['north']
                        south = cov_png[key]['south']
                        east = cov_png[key]['east']
                        west = cov_png[key]['west']
                        png_bounds = [(north, east), (south, east),
                                      (south, west), (north, west)]
                        if geom.Polygon(bounds).intersects(geom.Polygon(png_bounds)):
                            if reg == regional:
                                cov_img.append(key)

                # Concatenar las imagenes de cobertura
                cov_img.sort()
                cov_png = georef[regional]
                if len(cov_img) == 1:
                    if regional in cfg.reg_path_dif:
                        concat_img = cfg.OUT_PATH + tech + \
                            '/' + regional + '/' + cov_img[0]
                    else:
                        concat_img = cfg.OUT_PATH + tech + '/' + \
                            regional + '/files/' + cov_img[0]
                    concat_bounds = [[cov_png[cov_img[0]]['north'], cov_png[cov_img[0]]['east']],
                                     [cov_png[cov_img[0]]['south'], cov_png[cov_img[0]]['west']]]
                elif (len(cov_img) == 2) and (regional in cfg.reg_concat_list):
                    if regional in cfg.reg_path_dif:
                        im1 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/' + cov_img[0])
                        im2 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/' + cov_img[1])
                    else:
                        im1 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/files/' + cov_img[0])
                        im2 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/files/' + cov_img[1])
                    if cov_img[0][-5:-4] != cov_img[1][-5:-4]:
                        get_concat_h_cut(im1, im2).save(
                            cfg.TEMP_PATH + 'concat_img.png')
                        concat_bounds = [[georef[regional][cov_img[0]]['north'], georef[regional][cov_img[1]]['east']],
                                         [georef[regional][cov_img[0]]['south'], georef[regional][cov_img[0]]['west']]]
                    else:
                        get_concat_v_cut(im1, im2).save(
                            cfg.TEMP_PATH + 'concat_img.png')
                        concat_bounds = [[georef[regional][cov_img[0]]['north'], georef[regional][cov_img[0]]['east']],
                                         [georef[regional][cov_img[1]]['south'], georef[regional][cov_img[1]]['west']]]
                elif (len(cov_img) == 4) and (regional in cfg.reg_concat_list):
                    if regional in cfg.reg_path_dif:
                        im1 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/' + cov_img[0])
                        im2 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/' + cov_img[1])
                        im3 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/' + cov_img[2])
                        im4 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/' + cov_img[3])
                        img_h1 = get_concat_h_cut(im1, im2)
                        img_h2 = get_concat_h_cut(im3, im4)
                        get_concat_v_cut(img_h1, img_h2).save(
                            cfg.TEMP_PATH + 'concat_img.png')
                    else:
                        im1 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/files/' + cov_img[0])
                        im2 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/files/' + cov_img[1])
                        im3 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/files/' + cov_img[2])
                        im4 = Image.open(cfg.OUT_PATH + tech + '/' +
                                         regional + '/files/' + cov_img[3])
                        img_h1 = get_concat_h_cut(im1, im2)
                        img_h2 = get_concat_h_cut(im3, im4)
                        get_concat_v_cut(img_h1, img_h2).save(
                            cfg.TEMP_PATH + 'concat_img.png')
                    concat_bounds = [[georef[regional][cov_img[0]]['north'], georef[regional][cov_img[1]]['east']],
                                     [georef[regional][cov_img[2]]['south'], georef[regional][cov_img[2]]['west']]]

                # Recortar la imagen de cobertura
                if len(cov_img) in [1 ,2, 4]:
                    if len(cov_img) == 1:
                        crop_coverage_image(concat_img, lat, lon,
                                            concat_bounds, cfg.RADIO)
                        crop_to_circle(cfg.TEMP_PATH + 'crop_img.png')
                    elif (len(cov_img) > 1) and (regional in cfg.reg_concat_list):
                        crop_coverage_image(
                            cfg.TEMP_PATH + 'concat_img.png', lat, lon, concat_bounds, cfg.RADIO)
                        crop_to_circle(cfg.TEMP_PATH + 'crop_img.png')

            # GENERAR MAPA
            cov_map = folium.Map(
                [lat, lon], tiles='cartodbpositron', zoom_start=13, control_scale=True)

            # Adicionar marcador de ubicación
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(f"""<strong>Ubicación</strong><br>
                                <strong>Lat:</strong> {str(lat)}<br>
                                <strong>Lon:</strong> {str(lon)}<br>
                                <strong>Cobertura</strong>: {cov_msg}""", max_width="150"),
                icon=folium.Icon(color='green'),
            ).add_to(cov_map)

            dat = len(map_data)
            print("ul", dat)
            # Dibujar los sectores en capas por banda
            sectores = map_data[map_data.sitio.isin(
                list(filtered_df.sitio.unique()))].copy()
            dist = sectores.columns
            print("dist", dist)
            print("ulti_", sectores) 
            sectores['beam_width'] = sectores['beam_width'].replace([
                                                                    '#ND'], 60)
            sectores['azimut_sector'] = pd.to_numeric(
                sectores['azimut_sector'], errors='coerce')
            sectores['latitud'] = pd.to_numeric(
                sectores['latitud'], errors='coerce')
            sectores['longitud'] = pd.to_numeric(
                sectores['longitud'], errors='coerce')
            sectores['beam_width'] = pd.to_numeric(
                sectores['beam_width'], errors='coerce')
            sectores = sectores.replace('#ND', np.NaN)
            sectores.dropna(subset=['latitud', 'longitud',
                            'azimut_sector', 'banda'], inplace=True)

            for band in list(sectores['banda'].unique()):
                sectores_filtrados = sectores[sectores['banda'] == band]

                # Crear capa para cada banda
                band_layer = 'lband_' + \
                    str(band) + ' = folium.FeatureGroup(name="' + \
                    tech + ' ' + str(band) + '").add_to(cov_map)'
                exec(band_layer)

                # Dibujar los sectores en el mapa
                for sector in sectores_filtrados.itertuples():

                    if tech == 'LTE':
                        popup_info = 'PCI'
                        popup_value = str(sector.pci)
                    else:
                        popup_info = 'PSC'
                        popup_value = str(sector.scrcode)

                    # Dibujar sectores en mapa html (folium)
                    l_map = f'lband_{band}'
                    if sector.beam_width == 360:
                        start_angle = sector.azimut_sector
                        stop_angle = sector.azimut_sector + 360
                        radius = 50
                    else:
                        start_angle = sector.azimut_sector + \
                            (sector.beam_width / 2)
                        stop_angle = sector.azimut_sector - \
                            (sector.beam_width / 2)
                        radius = cfg.sector_cfg[tech][band][0]
                    semi = plugins.SemiCircle((sector.latitud, sector.longitud),
                                       radius=radius,
                                       start_angle=start_angle,
                                       stop_angle=stop_angle,
                                       color=cfg.sector_cfg[tech][band][1],
                                       fill_color=cfg.sector_cfg[tech][band][1],
                                       opacity=0.8,
                                       popup=f"""<strong>Sector:</strong> {sector.mtx_site_id} <br>
                                                <strong>Nombre:</strong> {sector.nombre} <br>
                                                <strong>Estado:</strong> {sector.estado} <br>
                                                <strong>Latitud:</strong> {sector.latitud} <br>
                                                <strong>Longitud:</strong> {sector.longitud} <br>
                                                <strong>Tecnologia:</strong> {sector.tecnologia} <br>
                                                <strong>Banda:</strong> {str(sector.banda)} ({str(sector.arfcn)})<br>
                                                <strong>{popup_info}:</strong> {popup_value} <br>
                                                <strong>TE:</strong> {str(sector.tilt_electrico)} <br>
                                                <strong>TM:</strong> {str(sector.tilt_mecanico)} <br>
                                                <strong>Azimut:</strong> {str(sector.azimut_sector)} <br>
                                                <strong>Centro Rad:</strong> {str(sector.centro_radiacion)} <br>
                                                <strong>Altura SNM:</strong> {str(sector.altura_snm)} <br>
                                                """).add_to(locals()[l_map])

            print("validar dist", filtered_df.columns)
            # Dibujar las lineas entre la ubicación y los sectores
            dist = folium.FeatureGroup(name='Distancias').add_to(cov_map)
            for row in filtered_df.itertuples():
                folium.PolyLine(
                    [[lat, lon],
                     [row.latitud, row.longitud]],
                    popup=f'Distancia: {int(row.dist)} mts').add_to(dist)
            if len(cov_img) in [1, 2, 4]:
                # Agregar capa de cobertura
                cover = folium.FeatureGroup(
                    name='Pred. Cobertura').add_to(cov_map)
                if (regional in cfg.reg_concat_list) or (len(cov_img) == 1):
                    folium.raster_layers.ImageOverlay(
                        name='Pred. Cobertura',
                        image=cfg.TEMP_PATH + 'round_img.png',
                        bounds=bounds,
                        opacity=0.3,
                        interactive=True,
                        cross_origin=False,
                        zindex=1,
                    ).add_to(cover)
                else:
                    cov_png = georef[regional]
                    for key in cov_img:
                        png_bounds = [(cov_png[key]['north'], cov_png[key]['east']),
                                      (cov_png[key]['south'],
                                       cov_png[key]['east']),
                                      (cov_png[key]['south'],
                                       cov_png[key]['west']),
                                      (cov_png[key]['north'], cov_png[key]['west'])]
                        if regional in cfg.reg_path_dif:
                            img_path = cfg.OUT_PATH + tech + '/' + regional + '/' + key
                        else:
                            img_path = cfg.OUT_PATH + tech + '/' + regional + '/files/' + key
                        folium.raster_layers.ImageOverlay(
                            name='Pred. Cobertura',
                            image=img_path,
                            bounds=png_bounds,
                            opacity=0.3,
                            interactive=True,
                            cross_origin=False,
                            zindex=1,
                        ).add_to(cover)

                # Adicionar imagen tematico
                with open(tem_path, 'rb') as lf:
                    # open in binary mode, read bytes, encode, decode obtained bytes as utf-8 string
                    b64_content = b64encode(lf.read()).decode('utf-8')
                FloatImage(
                    f'data:image/png;base64,{b64_content}', bottom=5, left=0).add_to(cov_map)

            # Determinar los limites del mapa
            # if filtered_df.shape[0] == 1:
            #     fit_coords = filtered_df[['Latitud', 'Longitud']].copy()
            #     fit_coords.loc[len(fit_coords), fit_coords.columns] = lat, lon
            #     sw = fit_coords[['Latitud', 'Longitud']].min().values.tolist()
            #     ne = fit_coords[['Latitud', 'Longitud']].max().values.tolist()
            #     cov_map.fit_bounds([sw, ne])
            # else:
            #     sw = filtered_df[['Latitud', 'Longitud']].min().values.tolist()
            #     ne = filtered_df[['Latitud', 'Longitud']].max().values.tolist()
            #     cov_map.fit_bounds([sw, ne])

            folium.TileLayer('OpenStreetMap').add_to(cov_map)
            folium.TileLayer(
                tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                attr='Esri',
                name='Esri Satellite',
                overlay=False,
                control=True
            ).add_to(cov_map)
            folium.LayerControl(collapsed=False).add_to(cov_map)

            cov_map.save(map_path)
            return (map_path, cov_msg)
        return None, f'No hay sitios {tech} en 5 Km a la redonda de estas coordenadas'
    return None, 'No se puede consultar la cobertura en este momento'


if __name__ == '__main__':
    LATITUD = 3.557958
    LONGITUD = -73.711642
    path_lte, lte_msg = generar_mapa(LATITUD, LONGITUD, 'LTE')
    print(path_lte)
    print(lte_msg)
