# pylint: disable=no-member
import csv
import datetime
import json
import logging
import math
import re
from typing import Any, Dict, List, Optional, Tuple

from django.contrib.gis.geos import Point, Polygon
from django.core.cache import cache
from django.core.files.uploadedfile import UploadedFile
from geopy.distance import geodesic
from openpyxl import load_workbook

from app.coverage_api.models import *
from app.utils import config as cfg
from app.utils.time import day_seconds

# Constants for CSV/XLSX headers
LATITUDE_NAMES = [
    "Lat",
    "lat",
    "latitude",
    "Latitude",
    "Latitud",
    "latitud",
    "LAT",
    "LATITUDE",
    "LATITUD",
]

LONGITUDE_NAMES = [
    "Lon",
    "lon",
    "longitude",
    "Longitude",
    "Longitud",
    "longitud",
    "LON",
    "LONGITUDE",
    "LONGITUD",
]

LAT_PATTERN = r"^[-+]?([1-8]?\d(\.\d+)?|90(\.0+)?)"
LON_PATTERN = r"^[-+]?(180(\.0+)?|((1[0-7]\d)|([1-9]?\d))(\.\d+)?)$"


def is_valid_coordinate(lat: Any, lon: Any) -> Tuple[float, float]:
    """
    Valida lat/lon con regex. Retorna (lat, lon) o (9999, 9999) si inválido.
    """
    try:
        # Convert latitude and longitude to string format for validation
        lat_str, lon_str = str(lat), str(lon)

        # Check if the latitude and longitude are within valid ranges
        if re.match(LAT_PATTERN, lat_str) and re.match(LON_PATTERN, lon_str):
            return float(lat), float(lon)

    except Exception:
        logging.warning(f"Formato inválido de coordenadas: {lat}, {lon}")
    return 9999.0, 9999.0


def extract_coordinates_from_csv(file) -> List[Dict[str, float]]:
    """
    Extrae lat/lon de CSV. Atrapa y registra errores, retorna lista vacía si falla.
    """
    try:
        file.seek(0)
        data = file.read().decode("utf-8").splitlines()
        reader = csv.DictReader(data)
        lat_col = next((h for h in reader.fieldnames if h in LATITUDE_NAMES), None)
        lon_col = next((h for h in reader.fieldnames if h in LONGITUDE_NAMES), None)
        if not lat_col or not lon_col:
            raise ValueError("Columnas de latitud/longitud no encontradas en CSV.")
        coords = []
        for row in reader:
            lat, lon = row.get(lat_col), row.get(lon_col)
            vlat, vlon = is_valid_coordinate(lat, lon)
            if vlat != 9999.0:
                coords.append({"latitude": vlat, "longitude": vlon})
        return coords
    except Exception as e:
        logging.exception(f"Error al leer CSV: {e}")
        return []


def extract_coordinates_from_xlsx(file) -> List[Dict[str, float]]:
    """
    Extrae lat/lon de XLSX. Atrapa errores, retorna lista vacía si falla.
    """
    try:
        file.seek(0)
        wb = load_workbook(file)
        ws = wb.active
        headers = [c.value for c in ws[1]]
        lat_idx = next((i for i, h in enumerate(headers) if h in LATITUDE_NAMES), None)
        lon_idx = next((i for i, h in enumerate(headers) if h in LONGITUDE_NAMES), None)
        if lat_idx is None or lon_idx is None:
            raise ValueError("Columnas de latitud/longitud no encontradas en XLSX.")
        coords = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            vlat, vlon = is_valid_coordinate(row[lat_idx], row[lon_idx])
            if vlat != 9999.0:
                coords.append({"latitude": vlat, "longitude": vlon})
        return coords
    except Exception as e:
        logging.exception(f"Error al leer XLSX: {e}")
        return []


def convertir_fecha(fecha):
    """Convierte fecha a formato "mes-año" (ej. "ene-23")."""
    try:
        if fecha:
            if isinstance(fecha, datetime.date):
                fecha_obj = fecha
            else:
                fecha_obj = datetime.datetime.strptime(fecha, "%Y-%m-%d")
            mes_abrev = fecha_obj.strftime("%b").lower()
            anio_abrev = str(fecha_obj.year)[2:]
            return f"{mes_abrev}-{anio_abrev}"
        else:
            return ""
    except Exception as e:
        logging.exception(f"Error convirtiendo fecha {fecha}: {e}")
        return ""


def build_dict_coords_file(file: UploadedFile, tech: List[str]) -> Dict:
    """
    Construye un dict con las coordenadas del archivo y la lista de tecnologías.

    Args:
        file (UploadedFile): Archivo CSV o Excel con coordenadas.
        tech (List[str]): Lista de tecnologías a procesar.

    Returns:
        Dict: Contiene 'coords' con un dict de items y 'tech_list'.

    Raises:
        ValueError: Si el archivo no tiene formato válido o no contiene coordenadas.
    """
    try:
        coords_list = []
        if file.name.endswith(".csv"):
            coords_list = extract_coordinates_from_csv(file)
        elif file.name.endswith((".xls", ".xlsx")):
            coords_list = extract_coordinates_from_xlsx(file)
        else:
            raise ValueError("Formato de archivo no soportado.")

        # Validar que el archivo contenga al menos una coordenada
        if not coords_list:
            raise ValueError("El archivo no contiene coordenadas")

        return {
            "coords": {f"item{i + 1}": c for i, c in enumerate(coords_list)},
            "tech_list": tech,
        }
    except Exception as e:
        logging.exception(f"Error en build_dict_coords_file: {e}")
        raise


def filter_nearby_sites(map_data, lat, lon, radius_km, max_sites=8):
    """
    Filtra en Python por distancia geodésica usando geopy. y devuelve los sitios más cercanos.

    Args:
        map_data (List[dict]): Datos del mapa con información de sitios.
        lat (float): Latitud del punto de referencia.
        lon (float): Longitud del punto de referencia.
        radius_km (float): Radio de búsqueda en kilómetros.
        max_sites (int): Número máximo de sitios a devolver.

    Returns:
        List[dict]: Lista de sitios cercanos dentro del radio especificado.
    """
    center = (lat, lon)
    nearby = []
    for row in map_data:
        try:
            lat_i, lon_i = float(row["latitud"]), float(row["longitud"])
            d = geodesic(center, (lat_i, lon_i)).m
            if d <= radius_km * 1000:
                r = row.copy()
                r["dist"] = d
                nearby.append(r)
        except Exception as e:
            logging.info(e)
            continue
    nearby.sort(key=lambda x: x["dist"])
    return nearby[:max_sites]


def try_float(value: Any, default: float = None) -> float:
    """Intenta convertir value a float, devolviendo default si falla."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def procesar_sectores(nearby: list, qs_base_f) -> Dict[str, List[Dict]]:
    """
    Filtra raw según nearby, normaliza, agrupa por banda.
    """
    try:
        dist_map = {site["sitio"]: site["dist"] for site in nearby}
        nearby_codes = set(dist_map.keys())

        # Filtrar y asignar dist a cada duplicado
        sectores = []
        for rec in qs_base_f:
            sitio = rec.get("sitio")
            if sitio in nearby_codes:
                sec = rec.copy()
                sec["dist"] = dist_map[sitio]
                sectores.append(sec)

        #  Normalizar campos
        for sec in sectores:
            # beam_width
            bw = sec.get("beam_width")
            sec["beam_width"] = 60.0 if bw == "#ND" else try_float(bw)

            # convertir a float
            sec["azimut_sector"] = try_float(sec.get("azimut_sector"))
            sec["latitud"] = try_float(sec.get("latitud"))
            sec["longitud"] = try_float(sec.get("longitud"))

        # Eliminar inválidos
        campos_req = ["latitud", "longitud", "azimut_sector", "banda"]
        sectores = [
            sec for sec in sectores if all(sec.get(c) is not None for c in campos_req)
        ]

        # Agrupar por banda
        sectores_por_banda: Dict[str, List[Dict]] = {}
        for sec in sectores:
            banda = sec.get("banda")
            if banda is None:
                continue
            sectores_por_banda.setdefault(banda, []).append(sec)

        return sectores_por_banda
    except Exception as e:
        logging.exception(f"Error en procesar_sectores: {e}")
        return {}


def filter_and_prepare_sites(map_data: List[dict]) -> List[dict]:
    """
    1) Filtra sector y sitio según la tecnología
    2) Elimina duplicados por 'sitio', manteniendo el primero
    3) Coerce latitud/longitud a float (o None si falla)
    """
    try:
        seen = set()
        unique = []
        for item in map_data:
            sitio = item.get("sitio")
            if sitio not in seen:
                seen.add(sitio)
                unique.append(item)

        # 3) Coerce latitud/longitud
        for item in unique:
            item["latitud"] = try_float(item.get("latitud"))
            item["longitud"] = try_float(item.get("longitud"))
        return unique
    except Exception as e:
        logging.exception(f"Error en filter_and_prepare_sites: {e}")
        return []


def make_sector_polygon(lat, lon, start_angle, end_angle, radius_m, n_points=16):
    """
    Construye un polígono que aproxima el sector con un arco de n_points vértices usando GEOS Polygon.
    """
    try:
        # Centro en 4326 → transformar a métrico (3857)
        p4326 = Point(lon, lat, srid=4326)
        center_m = p4326.clone().transform(3857, clone=True)

        # 2) Arco en métrico
        pts_m = [center_m]
        for i in range(n_points + 1):
            ang = math.radians(start_angle + (end_angle - start_angle) * i / n_points)
            x = center_m.x + radius_m * math.cos(ang)
            y = center_m.y + radius_m * math.sin(ang)
            pts_m.append(Point(x, y, srid=3857))

        # 3) Volver a 4326 y cerrar
        pts_4326 = [pt.clone().transform(4326, clone=True) for pt in pts_m]
        pts_4326.append(pts_4326[0].clone())

        return Polygon(pts_4326, srid=4326)
    except Exception as e:
        logging.exception(f"Error en make_sector_polygon: {e}")
        raise


def calculate_coverage(tech: str, coords: List[str]) -> Tuple[str, str]:
    """Consulta cobertura según tecnología y coordenadas.

    Args:
        lat (str): Latitud del punto a consultar.
        lon (str): Longitud del punto a consultar.
        tech (str): Tecnología a consultar (ej. "LTE", "UMTS").
        coords (List[str]): Lista de coordenadas a consultar.
    """
    try:
        # coverage según tecnología
        if tech == "UMTS":
            cov = get_nearest_site_by_tech_and_coverage(coords, "", "coverage_3g_mov")
        elif tech == "LTE":
            cov = get_nearest_site_by_tech_and_coverage(coords, "", "coverage_4g_mov")
        elif tech == "UNIRED":
            cov = get_nearest_site_by_tech_and_coverage(coords, "", "coverage_ur_mov")
        elif tech == "NR":
            cov = get_nearest_site_by_tech_and_coverage(coords, "", "coverage_5g_mov")
        else:
            cov = []
        return cov
    except Exception as e:
        logging.exception(f"Error en calculate_coverage ({tech}): {e}")
        return []


def generar_mapa_geoJson(lat, lon) -> dict:
    """
    Orquesta GeoJSON de sitios cercanos y cobertura para LTE y UMTS.

    Args:
        lat (float): Latitud del punto a consultar.
        lon (float): Longitud del punto a consultar.
    Returns:
        dict: GeoJSON con sitios cercanos y cobertura por tecnología.
    Raises:
        ValueError: Si no hay datos de mapper_nacional para la tecnología solicitada.
    """
    try:
        geojson = {}
        for tech in ["LTE", "UMTS"]:
            cache_key = tech + str(1)
            qs_data = cache.get(cache_key)
            if qs_data is None:
                qs_data = MapperNacionalModel.get_mapper_nacional_list(tech)
                if qs_data is None:
                    raise ValueError(f"No hay datos de mapper_nacional para {tech}")
                cache.set(cache_key, qs_data, timeout=day_seconds())

            clean_sites = filter_and_prepare_sites(qs_data)

            # Calcular cobertura: obtiene lista nearby (dicts) y cov_msg (string)
            nearby = filter_nearby_sites(clean_sites, lat, lon, cfg.RADIO, max_sites=8)

            sectores_por_banda = procesar_sectores(nearby, qs_data)

            # Construir lista de Features GeoJSON para sitios cercanos
            features = []
            for banda, sectores in sectores_por_banda.items():
                radius, color = cfg.sector_cfg_hex[tech][str(banda)]
                for s in sectores:
                    az, bw = s["azimut_sector"], s["beam_width"]
                    if az is not None and bw is not None:
                        start, end = (
                            (az, az + 360) if bw == 360 else (az - bw / 2, az + bw / 2)
                        )
                        poly = make_sector_polygon(
                            s["latitud"], s["longitud"], start, end, radius
                        )
                        geom = json.loads(poly.geojson)
                    else:
                        geom = {}

                    banda_compuesta = f'{s.get("banda", "")} ({s.get("arfcn", "")})'
                    features.append(
                        {
                            "type": "Feature",
                            "geometry": geom,
                            "color": color,
                            "Distancia (mt)": s.get("dist"),
                            "properties": {
                                "Sector": s.get("mtx_site_id"),
                                "Nombre": s.get("nombre"),
                                "Estado": s.get("estado"),
                                "Latitud": s.get("latitud"),
                                "Longitud": s.get("longitud"),
                                "Tecnologia": s.get("tecnologia"),
                                "Banda": banda_compuesta,
                                "PCI": s.get("pci"),
                                "TE": s.get("tilt_electrico"),
                                "TM": s.get("tilt_mecanico"),
                                "Azimut": az,
                                "Centro Rad": s.get("centro_radiacion"),
                                "Altura SNM": s.get("altura_snm"),
                            },
                        }
                    )

            # Calcular cobertura y mensaje
            coords = [Point(lon, lat, srid=4326).ewkt]

            cov = calculate_coverage(tech, coords)
            nivel = cov[0]["coverage_level"]
            if nivel > 0.0:
                # Obtener msg de cobertura y nivel de señal
                cov_msg, signal_level = cfg.power_ranges_aura.get(int(nivel)).split(
                    ",", 1
                )
            else:
                cov_msg, signal_level = "Sin cobertura", ""

            cov_msg = f"{cov_msg}: {signal_level}"

            # Retornar GeoJSON y mensaje de cobertura
            geojson[tech] = {
                "type": "FeatureCollection",
                "features": features,
                "coverage_message": cov_msg,
            }

        return geojson
    except Exception as e:
        logging.exception(f"Error en generar_mapa_geoJson: {e}")
        return f"Error generando GeoJSON: {e}"


def build_cov_dict_(
    tech_list: List[str],
    sitio_cerca_list: List[Dict[str, Any]],
    coords: List[Dict[str, float]],
    coverage_list: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Construye un diccionario de cobertura para cada tecnología y coordenada.
    Cada entrada contiene:
        - key: identificador único
        - latitude: latitud de la coordenada
        - longitude: longitud de la coordenada
        - cobertura y sitio cercano para cada tecnología en tech_list.
    Args:
        tech_list (List[str]): Lista de tecnologías a procesar.
        sitio_cerca_list (List[Dict[str, Any]]): Lista de sitios cercanos por tecnología.
        coords (List[Dict[str, float]]): Lista de coordenadas con latitud y longitud.
        coverage_list (List[Dict[str, Any]]): Lista de coberturas por tecnología.
    Returns:
        List[Dict[str, Any]]: Lista de diccionarios con la información de cobertura y sitios cercanos.
    """
    final = []

    for idx, coord in enumerate(coords):
        row = {
            "key": f"item-{idx + 1}",
            "latitude": coord["latitude"],
            "longitude": coord["longitude"],
        }

        # Para cada tecnología, obtenemos el elemento de coverage y sitio_cerca
        for (
            tech,
            cov_block,
            site_block,
        ) in zip(tech_list, coverage_list, sitio_cerca_list):
            # cov_block == {"coverage": [ ... ]}
            # site_block == {"sitio_cerca": [ ... ]}
            cov_items = cov_block.get("coverage", [])
            site_items = site_block.get("sitio_cerca", [])

            # Extraemos el dict que corresponda a esta coordenada (o {} si no existe)
            cov = cov_items[idx] if idx < len(cov_items) else {}
            site = site_items[idx] if idx < len(site_items) else {}

            nivel = cov.get("coverage_level")

            # distancia redondeada o texto
            dist = site.get("site_dist_m")
            if dist is None:
                rounded_dist: Any = ""
            else:
                rounded_dist = round(dist, 2)

            site_code = site.get("site_code", "")

            if nivel > 0:
                cov_msg, signal_level = cfg.power_ranges_aura.get(int(nivel)).split(
                    ",", 1
                )
                # Rellenamos los campos standard
                row[f"{tech}_coverage"] = cov_msg
                row[f"{tech}_signal_level"] = signal_level
                row[f"{tech}_site_code"] = site_code or "No registra"
                row[f"{tech}_site_name"] = site.get("site_name", "No registra")
                row[f"{tech}_site_lugar"] = site.get("nombre", "No registra")
                row[f"{tech}_site_distance"] = rounded_dist
                if tech == "LTE":
                    row[f"ACBT LTE sectores"] = site.get("eutrancellfdd", "No registra")

            else:
                # Si es UNIRED, añadimos mes de despliegue
                # lógica especial UNIRED
                if tech == "UNIRED":
                    row[f"{tech}_coverage"] = "Actualizado"
                    row[f"{tech}_signal_level"] = ""
                    row[f"{tech}_site_code"] = ""
                    row[f"{tech}_site_name"] = ""
                    row[f"{tech}_site_lugar"] = ""
                    row[f"{tech}_site_distance"] = ""
                    row[f"{tech}_deployment_month"] = convertir_fecha(
                        site.get("fecha_encendido", "")
                    )
                else:
                    row[f"{tech}_coverage"] = "Nivel < 0"
                    row[f"{tech}_signal_level"] = "No registra"
                    row[f"{tech}_site_code"] = site_code or "No registra"
                    row[f"{tech}_site_name"] = site.get("site_name", "No registra")
                    row[f"{tech}_site_lugar"] = site.get("nombre", "No registra")
                    row[f"{tech}_site_distance"] = rounded_dist or 0.0
                    if tech == "LTE":
                        row[f"ACBT LTE sectores"] = site.get(
                            "eutrancellfdd", "No registra"
                        )
        final.append(row)

    return final


def process_site_by_and_coverage(json_data):
    """Procesa la información de sitios y cobertura a partir de los datos JSON proporcionados.
    Args:
        json_data (dict): Datos JSON que contienen 'tech_list' y 'coords'.
    Returns:
        List[Dict[str, Any]]: Lista de diccionarios con la información de cobertura y sitios cercanos.
    Raises:
        KeyError: Si faltan claves en los datos JSON.
        Exception: Si ocurre un error inesperado durante el procesamiento."""
    try:
        tech_list = json_data["tech_list"]
        coords_list = list(json_data["coords"].values())
        # Convertir coordenadas a formato geography
        coords = [
            Point(pt["longitude"], pt["latitude"], srid=4326).ewkt for pt in coords_list
        ]

        sitio_cerca = []
        coverage_list = []

        for tech in tech_list:
            # nearest site
            sc = get_nearest_site_by_tech_and_coverage(coords, tech, "")
            sitio_cerca.append({"sitio_cerca": sc})
            cov = calculate_coverage(tech, coords)
            coverage_list.append({"coverage": cov})

        # Construimos el dict final pasándole también coords
        return build_cov_dict_(tech_list, sitio_cerca, coords_list, coverage_list)
    except Exception as e:
        logging.exception(f"Error en process_site_by_and_coverage: {e}")
        return [{"error": str(e)}]
