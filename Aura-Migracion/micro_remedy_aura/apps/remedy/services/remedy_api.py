import datetime
import logging
import re

import requests

from apps.remedy.services.app_status import *


def extract_coordinates(text_string: str) -> tuple:
    """
    Extrae latitud y longitud de un texto dado usando validación por expresiones regulares.

    Args:
        text_string (str): Cadena de entrada donde buscar las coordenadas.

    Returns:
        Tuple[Optional[str], Optional[str]]: (latitud, longitud) si se encuentran y son válidas,
        de lo contrario None.
    """
    latitude_pattern = r"^([+-]?)(90(\.\d+)?|[1-8]?\d(\.\d+)?)$"
    longitude_pattern = r"^([+-]?)(180(\.\d+)?|1[0-7]\d(\.\d+)?|\d{1,2}(\.\d+)?)$"
    lat_long_matches = re.findall(r"(-?\d+\.\d+)", text_string)

    if len(lat_long_matches) >= 2:
        lat_str, lon_str = lat_long_matches[0], lat_long_matches[1]
        if re.match(latitude_pattern, lat_str) and re.match(longitude_pattern, lon_str):
            return lat_str, lon_str

    return None


def extract_customer_name_and_line(text_string: str) -> tuple:
    """
    Extrae el nombre del cliente y el número de línea telefónica de un texto dado usando expresiones regulares.

    Args:
        text_string (str): Texto de entrada que contiene la información del cliente y del teléfono.

    Returns:
        Tuple[str, str]: Una tupla con el nombre del cliente y el número de teléfono como cadenas.
    """
    pattern_customer_name = r"Nombre del [cC]liente:\s+(.+)"
    pattern_phone_number = (
        r"(?:Numero celular que presenta la falla|Linea que presenta la falla):\s+(\d+)"
    )

    customer_name = ""
    phone_number = ""

    try:
        match_cname = re.search(pattern_customer_name, text_string)
        match_pnumber = re.search(pattern_phone_number, text_string)

        if match_cname:
            customer_name = match_cname.group(1)
        if match_pnumber:
            phone_number = match_pnumber.group(1)

    except Exception as e:
        logging.exception(f"Error extracting customer name and phone number: {e}")

    return customer_name, phone_number


def split_text(text_string: str) -> list:
    """
    Divide un texto en dos partes usando el primer delimitador encontrado ('-' o '=>').

    Args:
        text_string (str): Cadena de texto a dividir.

    Returns:
        List[str]: Una lista con las dos partes resultantes. Si no se encuentra delimitador,
        la segunda parte estará vacía.
    """
    try:
        if "-" in text_string:
            return [part.strip() for part in text_string.split("-", 1)]
        if "=>" in text_string:
            return [part.strip() for part in text_string.split("=>", 1)]
        return [text_string.strip(), ""]
    except Exception as e:
        logging.exception(f"Error splitting text: {e}")
        return [text_string.strip(), ""]


def authenticate_with_remedy(credentials: dict, max_retries: int = 3) -> dict | None:
    """Autentica contra la API de Remedy utilizando credenciales proporcionadas y maneja reintentos en caso de errores temporales.
        credentials (dict): Diccionario con las credenciales necesarias para autenticarse. Debe contener las claves:
            - "REMEDY_USER": Usuario de Remedy.
            - "REMEDY_PASS": Contraseña de Remedy.
            - "REMEDY_URL_LOGIN": URL del endpoint de autenticación de Remedy.
        max_retries (int, opcional): Número máximo de intentos en caso de fallos temporales como timeouts o errores de conexión. Por defecto es 3.
        dict | None: Diccionario con el resultado de la autenticación. Estructura:
            - "status" (str): "success" si la autenticación fue exitosa, "timeout" si hubo un error de tiempo de espera, o "timeout" tras múltiples intentos fallidos.
            - "detail" (str | None): Mensaje descriptivo del resultado o None si fue exitoso.
            - "token_key" (dict | None): Token u objeto devuelto por Remedy si la autenticación fue exitosa, o None en caso contrario.
    Raises:
        ValueError: Si las credenciales no fueron proporcionadas.
    """

    if credentials is None:
        raise ValueError("No se cargaron las credenciales.")

    payload = {
        "values": {
            "username": credentials.get("REMEDY_USER"),
            "password": credentials.get("REMEDY_PASS"),
        }
    }

    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    }

    # Intentar autenticación con Remedy, reintentando hasta max_retries en caso de fallos temporales
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.request(
                "POST",
                url=credentials.get("REMEDY_URL_LOGIN"),
                headers=headers,
                json=payload,
                timeout=10,
            )

            if response.status_code == 200:
                return {
                    "status": "success",
                    "detail": None,
                    "token_key": response.json().get("values"),
                }

        except requests.exceptions.Timeout:
            logging.info("remedy service timeout error")
            return {
                "status": "timeout",
                "detail": "Tiempo de espera agotado al conectarse a Remedy.",
                "token_key": None,
            }
        except requests.exceptions.Timeout:
            logging.warning(f"Intento {attempt}: timeout al autenticar con Remedy.")

        except requests.exceptions.RequestException as e:
            logging.error(f"Intento {attempt}: error en la conexión - {str(e)}")

    return {
        "status": "timeout",
        "detail": "No se pudo autenticar con Remedy tras múltiples intentos.",
        "token_key": None,
    }


def remedy_get_info(incident: str, token: dict, cred: dict) -> dict | None:
    """
    Obtiene información de un incidente desde la API de Remedy usando el número de incidente proporcionado.

    Args:
        incident (str): Número del incidente (por ejemplo, "INC000012345678").
        token (dict): Diccionario que contiene el token de autenticación bajo la clave "token_key".
        cred (dict): Diccionario con las credenciales y endpoints necesarios, debe incluir la clave "REMEDY_GETINFO".

    Returns:
        dict | None: Diccionario con la estructura:
            - "status" (str): "success" si la consulta fue exitosa, o un mensaje de error.
            - "detail" (str | None): Mensaje descriptivo del resultado o None si fue exitoso.
            - "data" (dict | None): Diccionario con la información del incidente si fue exitosa, o None en caso de error.

    Raises:
        ValueError: Si el token o las credenciales no son válidas o están ausentes.
    """
    if not token:
        raise ValueError("Token is None.")

    if cred is None:
        raise ValueError("No se cargaron las credenciales.")

    token_key = token.get("token_key")
    if not token_key:
        raise ValueError("Token is None.")

    payload = {"values": {"ServicesNumber (CRQ WO INC)": incident}}
    headers = {
        "Authorization": token_key,
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0 Win64 x64)",
    }

    try:

        response = requests.request(
            "POST",
            url=cred.get("REMEDY_GETINFO"),
            headers=headers,
            json=payload,
            timeout=10,
        )

        if response.status_code == 200:
            data = response.json()
            entries = data.get("values", {}).get("entries", [])
            if entries is not None:
                return {
                    "status": "success",
                    "detail": None,
                    "data": entries[0].get("values", {}),
                }
    except (requests.exceptions.Timeout, requests.exceptions.ProxyError) as e:
        return {
            "status": TIMEOUT,
            "detail": f"Fallo de red (Timeout/Proxy): {type(e).__name__}",
            "data": None,
        }

    except Exception as e:
        logging.exception("Error inesperado.")
        return {
            "status": "external api error",
            "detail": f"Error inesperado: {str(e)}",
            "data": None,
        }
    return {
        "status": "external api error",
        "detail": "Respuesta inválida o no procesable de Remedy.",
        "data": None,
    }


def remedy_add_note(
    data: dict,
    token: dict,
    cred: dict,
    timeout: int = 20,
) -> dict | None:
    """
    Agrega una nota (work log) a un incidente en Remedy.

    Args:
        data (dict): Diccionario con los datos necesarios, incluyendo:
            - "incident": Número del incidente.
            - "note": Contenido de la nota a agregar.
        token (dict): Diccionario que contiene el token de autenticación bajo la clave "token_key".
        cred (dict): Diccionario con las credenciales y endpoints necesarios.
        timeout (int, opcional): Tiempo máximo de espera para la petición (por defecto 20 segundos).

    Returns:
        dict | None: Diccionario con el resultado de la operación, incluyendo:
            - "status": "success" si la nota fue agregada exitosamente, o un mensaje de error.
            - "message"/"detail": Mensaje descriptivo del resultado.
            - "data": None o información adicional si aplica.
    """
    if not token:
        raise ValueError("Token is None.")

    token_key = token.get("token_key")
    if not token_key:
        raise ValueError("Token is None.")
    payload = {
        "values": {
            "Incident Number": data.get("incident"),
            "Notes": {
                "Work Log Type": "General Information",
                "Detailed Description": data.get("note"),
            },
        }
    }
    headers = {
        "Authorization": token_key,
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0 Win64 x64)",
    }

    try:

        response = requests.request(
            "PUT",
            url=cred.get("REMEDY_UPDATE"),
            headers=headers,
            json=payload,
            timeout=timeout,
        )

        if response.status_code == 200:
            return {
                "status": "success",
                "message": "Nota agregada exitosamente al incidente.",
            }
    except (requests.exceptions.Timeout, requests.exceptions.ProxyError) as e:
        return {
            "status": TIMEOUT,
            "detail": f"Fallo de red (Timeout/Proxy): {type(e).__name__}",
            "data": None,
        }

    except Exception as e:
        logging.exception("Error inesperado.")
        return {
            "status": "external api error",
            "detail": f"Error inesperado: {str(e)}",
            "data": None,
        }
    return {
        "status": "external api error",
        "detail": "Respuesta inválida o no procesable de Remedy.",
        "data": None,
    }


def remedy_resolve_inc(data: dict, token: dict, cred: dict) -> dict | None:
    """
    Resuelve un incidente en Remedy estableciendo los detalles de resolución y el estado.

    Args:
        data (dict): Diccionario con los datos necesarios para la resolución, incluyendo:
            - "incident": Número del incidente a resolver.
            - "resolution_note": Texto que describe cómo se resolvió el incidente.
            - "reason": Motivo de la resolución.
            - "status": Nuevo estado a establecer para el incidente.
        token (dict): Diccionario que contiene el token de autenticación bajo la clave "token_key".
        cred (dict): Diccionario con las credenciales y endpoints necesarios.

    Returns:
        dict | None: Diccionario con el resultado de la operación, incluyendo:
            - "status": "success" si la actualización fue exitosa, o un mensaje de error.
            - "message"/"detail": Mensaje descriptivo del resultado.
            - "data": None o información adicional si aplica.
    """

    if not token:
        raise ValueError("Token is None.")

    token_key = token.get("token_key")
    if not token_key:
        raise ValueError("Token is None.")

    payload = {
        "values": {
            "Incident Number": data.get("incident"),
            "Status_Reason": data.get("reason"),
            "Resolution": data.get("resolution_note"),
            "Status": data.get("status"),
        }
    }
    headers = {
        "Authorization": token_key,
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0 Win64 x64)",
    }

    try:
        response = requests.request(
            "PUT",
            url=cred.get("REMEDY_UPDATE"),
            headers=headers,
            json=payload,
            timeout=30,
        )

        if response.status_code == 200:
            return {"status": "success", "message": "Incident updated successfully"}

    except (requests.exceptions.Timeout, requests.exceptions.ProxyError) as e:
        return {
            "status": TIMEOUT,
            "detail": f"Fallo de red (Timeout/Proxy): {type(e).__name__}",
            "data": None,
        }

    except Exception as e:
        logging.exception("Error inesperado.")
        return {
            "status": "external api error",
            "detail": f"Error inesperado: {str(e)}",
            "data": None,
        }
    return {
        "status": "forbidden",
        "detail": "You do not have permission to move to the status of Closed.",
        "data": None,
    }


def remedy_get_status(data: dict) -> dict | None:
    """
    Obtiene el estado actual de un incidente a partir de la información proporcionada.

    Args:
        data (dict): Diccionario que contiene la información del incidente, normalmente bajo la clave "data".

    Returns:
        dict: Diccionario con la estructura:
            - "status": "success" si se obtuvo el estado correctamente, o "not found"/"external api error" en caso contrario.
            - "detail": Mensaje descriptivo del resultado o None si fue exitoso.
            - "data": Valor del campo "Status" si está presente, o None.
    """
    try:
        if data.get("data") is None or "Status" not in data.get("data", {}):
            return {
                "status": "not found",
                "detail": "El campo Status no está presente en la respuesta.",
                "data": None,
            }

        return {
            "status": "success",
            "detail": None,
            "data": data.get("data").get("Status", None),
        }
    except Exception as e:
        logging.exception(f"Error parsing incident info: {e}")
        return {"status": "external api error", "detail": str(e), "data": None}


def summarize_incident_info(data: dict) -> dict:
    """Resume y formatea la información de un incidente obtenida de la API de Remedy.
    Parámetros:
        data (dict): Información cruda del incidente desde la API de Remedy.
    Retorna:
        dict: Diccionario con el estado de la operación, detalles de error (si los hay) y los datos procesados del incidente, incluyendo cliente, línea afectada, tipificación, originador, fecha de creación, días transcurridos, coordenadas, notas y estado.
    Nota:
        Captura y registra internamente cualquier excepción."""
    if not data:
        return {}

    try:
        status = data.get("data").get("Status", "")
        fecha_inicio_raw = data.get("data").get("Submit Date", "")
        fecha_inicio = ""
        days_passed = ""
        if fecha_inicio_raw:
            fecha_inicio_str = fecha_inicio_raw[0:-9]
            past_date = datetime.datetime.strptime(
                fecha_inicio_str, "%Y-%m-%dT%H:%M:%S"
            )
            past_date = past_date - datetime.timedelta(hours=5)
            days_passed = (datetime.datetime.now() - past_date).days
            fecha_inicio = past_date.strftime("%Y-%m-%d %H:%M:%S")

        notas = data.get("data").get("Detailed Decription", "")
        lat, lon = extract_coordinates(notas)
        lat = round(float(lat), 6) if lat else ""
        lon = round(float(lon), 6) if lon else ""
        cliente, linea = extract_customer_name_and_line(notas)
        description = data.get("data").get("Description", "")
        text_split = split_text(description)
        tipificacion = text_split[0] if len(text_split) > 0 else ""
        originador = text_split[1] if len(text_split) > 1 else ""
        formatted_note = "\n".join(
            (
                part.split(":")[0].capitalize() + ":" + ":".join(part.split(":")[1:])
                if ":" in part
                else part.capitalize()
            )
            for part in notas.split("|")
        )

        return {
            "status": "success",
            "detail": None,
            "data": {
                "Cliente": cliente,
                "Línea Afectada": linea,
                "Tipificación": tipificacion,
                "Originador": originador,
                "Fecha Creación": fecha_inicio,
                "Días Transcurridos": days_passed,
                "Latitud": lat,
                "Longitud": lon,
                "Notas": formatted_note,
                "Status": status,
            },
        }
    except Exception as e:
        logging.exception(f"Error parsing incident info: {e}")
        return {"status": "external api error", "detail": str(e), "data": None}
