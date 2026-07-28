# pylint: disable=no-member
import logging
import re
from datetime import datetime, timedelta

import requests

from apps.maximo.models import LteBbhWeek, SysInfo
from apps.utils.crypto_tool import decrypt


def normalize_iso_datetime(date_str: str) -> str | None:
    """
    Normaliza un string de fecha ISO 8601 removiendo la zona horaria
    y conservando solo 'YYYY-MM-DDTHH:MM:SS'.

    Args:
        date_str (str): Fecha en formato ISO
        (puede incluir zona horaria como '+00:00', '-05:00', 'Z', etc.)

    Returns:
        Optional[str]: Cadena normalizada sin zona horaria, o None si el formato no es válido.
    """
    if not isinstance(date_str, str):
        return None

    # Se Utiliza una expresión regular para extraer la parte 'YYYY-MM-DDTHH:MM:SS' de la fecha
    match = re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", date_str)
    return match.group(0) if match else None


def get_maximo_credentials() -> dict | None:
    """
    Consulta la tabla cab.sys_info para obtener las credenciales de Maximo.

    Prioriza el campo 'encrypted' (desencriptado vía función `decrypt`).

    Returns:
        dict: Un diccionario con las siguientes claves:
            - user (str | None): Usuario de maximo
            - password (str | None): Contraseña de maximo
            - url_desa (str | None): URL api para obtener info de incidentes en desarrollo
            - url_prod (str | None): URL para obtener info de incidentes en producción
            - error (str | None): Mensaje de error si ocurre algún problema
    """
    try:
        credentials = SysInfo.objects.filter(
            platform="maximo", is_active=True
        )  # pylint: disable=no-member
        if not credentials.exists():
            raise ValueError("No hay registros activos para 'remedy'.")

        credentials_data = {
            reg.credential_name: (
                decrypt(reg.value_encrypt) if reg.value_encrypt else None
            )
            for reg in credentials
        }
        return credentials_data
    except Exception as e:
        logging.exception(f"Exception al obtener las credenciales {e}")
        return None


def filter_incidents(incidents_cinum: list, num_months: int = 3) -> list:
    """
    Filtra una lista de incidentes para incluir solo aquellos cuya fecha "spi:affectedstart" esté dentro de los últimos `num_months` meses
    y cuyo campo "classstructure" contenga la palabra "PERFORMANCE" o "OUTAGE".

    Args:
        incidents_cinum (list): Lista de diccionarios de incidentes, cada uno debe tener
            las claves "spi:affectedstart" (cadena de fecha ISO) y "classstructure" (cadena).
        num_months (int, opcional): Número de meses hacia atrás desde la fecha actual.
            Por defecto es 3.

    Returns:
        list: Lista filtrada de incidentes que cumplen ambos criterios.
    """
    if not incidents_cinum:
        return []

    # Calcular la fecha límite hacia atrás (hace `num_months`)
    today = datetime.now()
    date_limit = today.replace(day=1) - timedelta(days=1)  # Fin del mes anterior
    for _ in range(num_months - 1):
        date_limit = date_limit.replace(day=1) - timedelta(days=1)

    filtered = []
    for item in incidents_cinum:
        try:
            # Parsear fecha de inicio del incidente
            fecha = datetime.strptime(
                item.get("spi:affectedstart", ""), "%Y-%m-%dT%H:%M:%S"
            )
            # Obtener tipo de incidente
            estructura = item.get("classstructure", "")

            # Filtrar por fecha y palabra clave "PERFORMANCE" y "OUTAGE"
            if (
                fecha >= date_limit
                and "PERFORMANCE" in estructura
                or "OUTAGE" in estructura
            ):
                filtered.append(item)
        except (ValueError, TypeError):
            continue  # Ignora registros con fecha inválida

        return filtered


def get_incident_list_by_cinum(cinum: str):
    """
    Recupera una lista de incidentes desde la API de Maximo filtrados por el CINUM especificado.

    Args:
        cinum (str): El CINUM (número de activo) por el cual filtrar los incidentes.

    Returns:
        list | dict:
            - Lista de diccionarios de incidentes procesados si la consulta es exitosa.
            - Diccionario con clave 'error' si ocurre algún error (credenciales, HTTP, timeout, proxy, etc.).
            - Lista vacía si no se encuentran incidentes para el CINUM.

    Notas:
        - Construye una consulta OSLC a la API de Maximo usando el CINUM proporcionado.
        - Procesa la respuesta para extraer y limpiar los datos relevantes del incidente, incluyendo:
            - Extraer la descripción del campo classstructure si es una lista.
            - Normalizar el campo de fecha spi:affectedstart.
        - El proxy está deshabilitado para la petición.
        - Maneja errores de timeout, proxy y otros de forma controlada.
    """
    oslc_where = f'REP_MULTIASSETLOCCI.CINUM="{cinum}"'

    query_params = {
        "savedQuery": "INCIDENT:RESTQCINUM",
        "oslc.select": "ticketid,description,status,cinum,hierarchypath,affectedstart,affectedfinish,\
            rel.classstructure{description},rel.incidentmultiassetloci_afec{multiid,duration,cinum}",
        "opmodeor": 1,
        "oslc.where": oslc_where,
    }

    cred = get_maximo_credentials()
    if cred is None:
        raise ValueError("No se cargaron las credenciales.")

    url = cred.get("URL_PROD")
    for key, value in query_params.items():
        url += f"{key}={value}&"

    proxies = {"http": None, "https": None}  # Desactiva el proxy
    try:
        response = requests.request(
            "GET",
            url,
            headers={},
            data={},
            auth=(cred.get("MAXIMO_USER"), cred.get("MAXIMO_PASS")),
            timeout=60,
            proxies=proxies,
        )

        if response.status_code == 401:
            return {"error": response.json().get("title", "Acceso no autorizado")}

        if response.status_code != 200:
            return {"error": f"HTTP Error {response.status_code}: {response.text}"}

        response_data = response.json()

        if not response_data.get("rdfs:member"):
            return []

        raw_items = response_data["rdfs:member"]
        cleaned_items = []
        for item in raw_items:
            cleaned_item = item.copy()
            # Extraer descripción de classstructure
            if "classstructure" in cleaned_item and isinstance(
                cleaned_item["classstructure"], list
            ):
                if cleaned_item["classstructure"]:
                    cleaned_item["classstructure"] = cleaned_item["classstructure"][
                        0
                    ].get("description", "")

            # Normalizar fecha de inicio
            if "spi:affectedstart" in cleaned_item and isinstance(
                cleaned_item["spi:affectedstart"], str
            ):
                cleaned_item["spi:affectedstart"] = normalize_iso_datetime(
                    cleaned_item["spi:affectedstart"]
                )
            cleaned_items.append(cleaned_item)
        return cleaned_items
    except requests.exceptions.Timeout:
        return {"error": "MAXIMO Get Info Timeout"}
    except requests.exceptions.ProxyError:
        return {"error": "MAXIMO Get Info Proxy Error"}
    except Exception as e:
        return {"error": f"Unexpected error in MAXIMO Get Info: {str(e)}"}


def get_info_maximo_inc(cells: dict) -> list | None:
    """
    Consulta y procesa incidentes de Maximo para un conjunto de celdas servidoras, filtrando solo aquellos de tipo "PERFORMANCE" u "OUTAGE" ocurridos en los últimos 3 meses.

    Args:
        cells (dict): Diccionario que debe contener la clave 'cinums' con una lista de CINUMs de celdas servidoras.

    Returns:
        list | dict: Lista de diccionarios con los datos procesados de los incidentes (artículo, ticket, estado, descripción, fecha de inicio y tipo).
        Si ocurre un error o la entrada es inválida, retorna un diccionario con la clave 'error' y el mensaje correspondiente.

    Notas:
        - Solo se incluyen incidentes cuyo campo "classstructure" contenga "PERFORMANCE" u "OUTAGE" y cuya fecha "spi:affectedstart" esté dentro de los últimos 3 meses.
        - Si no se encuentran incidentes o la entrada es inválida, retorna una lista vacía o un error.
    """
    # Define una lista para almacenar los datos procesados
    processed_data: list = []

    try:
        # Validar entrada
        if not isinstance(cells, dict) or "cinums" not in cells:
            return {"error": "Entrada inválida"}

        list_cinums = cells.get("cinums", [])
        if not isinstance(list_cinums, list) or not list_cinums:
            return {"error": "No se encontraron celdas servidoras en la clave 'cinums'"}

        maximo_records = []

        # Consultar incidentes por cada cinum
        for cinum in list_cinums:
            if not cinum:
                continue
            incidents_cinum = get_incident_list_by_cinum(cinum)

            if incidents_cinum:
                list_incidents = filter_incidents(incidents_cinum)
                maximo_records.extend(list_incidents)

        if maximo_records:
            # Procesar y formatear resultados
            for item in maximo_records:
                processed_data.append(
                    {
                        "Articulo": item.get("spi:cinum", ""),
                        "Ticket": item.get("spi:ticketid", ""),
                        "Estado": item.get("spi:status", ""),
                        "Descripción": item.get("spi:description", ""),
                        "Fecha Inicio": item.get("spi:affectedstart", ""),
                        "Tipo": item.get("classstructure", ""),
                    }
                )
            return processed_data
    except Exception as e:
        return {"error": f"Falló la consulta de información en Maximo: {e}"}


def normalizar_report_acbt(queryset, cinums_dato, cinums_voz) -> list | None:
    """
    Procesa y normaliza los datos del queryset ACBT, clasificando cada celda como 'Voz' o 'Datos' según pertenezca a las listas cinums_voz o cinums_dato.
    Filtra y retorna solo los registros que cumplen con los criterios AC-BT o BC-BT.

    Args:
        queryset: Queryset con los datos de celdas.
        cinums_dato (list): Lista de CINUMs de datos.
        cinums_voz (list): Lista de CINUMs de voz.

    Returns:
        list | None: Lista de diccionarios normalizados o None si no hay datos válidos.
    """
    try:
        records = list(queryset)
        if not records:
            logging.exception(
                "No se encontraron registros ACBT para los CINUMs consultados"
            )
            return None

        processed_data: list = []
        for row in records:
            try:
                alta_carga = int(row.get("alta_carga") or 0)
                bajo_throughput = int(row.get("bajo_throughput") or 0)
                acbt = int(row.get("alta_carga_bajo_th") or 0)
                bcbt = 1 if alta_carga == 0 and bajo_throughput == 1 else 0

                if acbt == 1 or bcbt == 1:
                    processed_data.append(
                        {
                            "Semana": row.get("week"),
                            "Celda": row.get("eutrancellfdd"),
                            "Servidora": (
                                "Voz"
                                if row.get("eutrancellfdd") in cinums_voz
                                else (
                                    "Datos"
                                    if row.get("eutrancellfdd") in cinums_dato
                                    else None
                                )
                            ),
                            "Users RRC Conn (Avg)": round(
                                row.get("users_rrconnected_avg") or 0, 1
                            ),
                            "Tph Cell DL (Mbps)": round(
                                row.get("throughputcell_dl_mbps") or 0, 1
                            ),
                            "PRB DL Avail": round(row.get("prb_dl_avail") or 0, 1),
                            "PRB DL Used": round(row.get("prb_dl_used") or 0, 1),
                            "CQI": round(row.get("cqi") or 0, 1),
                            "Banda-BW": row.get("banda_bw", ""),
                            "AC-BT": True if acbt else False,
                            "BC-BT": True if bcbt else False,
                        }
                    )
            except Exception as e:
                logging.exception(f"Error procesando fila ACBT: {e}")
                continue  # ignora filas mal formateadas

        if not processed_data:
            logging.exception("No hay registros que cumplan criterios ACBT/BCBT")
            return None

        return processed_data

    except Exception as e:
        logging.exception(f"Falló la normalización del reporte ACBT: {str(e)}")
        return None


def get_acbt_bcbt_info(
    cells: dict,
) -> list | None:
    """
    Consulta información ACBT y BC-BT para un conjunto de celdas servidoras, clasificando cada una como 'Voz' o 'Datos' según corresponda.

    Args:
        cells (dict): Diccionario con las claves 'cinums_voz' y 'cinums_datos', cada una con una lista de CINUMs.

    Returns:
        list | None: Lista de diccionarios normalizados con la información ACBT/BC-BT, o None si no hay datos válidos.
    """
    try:
        # Validar entrada
        if not isinstance(cells, dict):
            logging.exception("Entrada inválida")
            return None

        cinums_datos = cells.get("cinums_datos", [])
        cinums_voz = cells.get("cinums_voz", [])
        list_cinums = cinums_voz + cinums_datos
        if not isinstance(list_cinums, list) or not list_cinums:
            logging.exception("Lista 'cinums' vacía o inválida")
            return None

        # Consulta ORM
        queryset = LteBbhWeek.objects.consultar_acbt_info(cells=list_cinums)
        return normalizar_report_acbt(queryset, cinums_datos, cinums_voz)

    except Exception as e:
        logging.exception(f"Falló la consulta de información ACBT: {str(e)}")
        return None
