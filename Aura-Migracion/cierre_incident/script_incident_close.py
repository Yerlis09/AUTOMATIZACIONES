from dotenv import load_dotenv
import os
import logging
from pathlib import Path

import pandas as pd
import requests
from sqlalchemy import create_engine, text

from crypto_tool import decrypt
from sqlalchemy.exc import SQLAlchemyError
from openpyxl import Workbook, load_workbook

load_dotenv()


status_reason = {
    "Seg. de cliente necesario": "Customer Follow-Up Required",
    "Resolución autom. notificada": "Automated Resolution Reported",
    "Solucionado con Optimización": "Solved with Optimization",
    "Proyecto Requerido": "Project Required",
    "Futura mejora": "Future Enhancement",
    "Acción adicional innecesaria": "No Further Action Required",
}

# Diccionario de traducción para los estados de los incidentes
inc_status = {
    "Cerrado": "Closed",
    "Asignado": "Assigned",
    "Cancelado": "Cancelled",
    "En curso": "In Progress",
    "Resuelto": "Resolved",
}

def get_db_engine_from_env():
    """
    Crea y devuelve un engine de SQLAlchemy usando credenciales
    cifradas cargadas desde el .env y desencriptadas con `decrypt`.
    .env debe contener:
      - DB_USER_ENC
      - DB_PASSWORD_ENC
      - DB_HOST
      - DB_PORT
      - DB_NAME
    """
    # 1) Leer variables de entorno
    user     = decrypt(os.getenv("USER_INTERF_PROD"))
    password = decrypt(os.getenv("PASS_INTERF_PROD"))
    host         = decrypt(os.getenv("HOST_INTERF_PROD"))
    port         = decrypt(os.getenv("PORT_INTERF_PROD"))
    db_name      = decrypt(os.getenv("DB_INTERF_PROD"))



    # 4) Crear y retornar engine
    url = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"
    engine = create_engine(url)
    return engine


def get_db_credentials(platform = 'remedy') -> dict[str, str | None]:
    """
    Consulta la tabla cab.sys_info para obtener las credenciales de Remedy.

    Prioriza el campo 'encrypted' (desencriptado vía función `decrypt`).

    Parameters:
        platform (str): Nombre de la plataforma para filtrar los registros.

    Returns:
        dict: Un diccionario con las siguientes claves:
            - user (str | None): Usuario de Remedy
            - password (str | None): Contraseña de Remedy
            - url_login (str | None): URL de autenticación Remedy
            - url_getinfo (str | None): URL para obtener info de incidentes
            - error (str | None): Mensaje de error si ocurre algún problema
    """
    # Preparo el output con todas las claves por defecto
    credentials_data = {
        "user": None,
        "password": None,
        "url_login": None,
        "url_getinfo": None,
        "error": None
    }


    # 2) Query básica
    sql = text("""
        SELECT credential_name, value_encrypt
        FROM cab.sys_info_2
        WHERE platform = :platform
          AND is_active = true
    """)

    try:
        engine = get_db_engine_from_env()
        with engine.connect() as conn:
            rows = conn.execute(sql, {"platform": platform}).fetchall()
    except SQLAlchemyError as err:
        credentials_data["error"] = str(err)
        return credentials_data

    # 3) Si no hay filas, excepción
    if not rows:
        raise ValueError(f"No hay registros activos para '{platform}'.")

    # 4) Procesar cada fila
    for credential_name, encrypted_value in rows:
        if credential_name:
            # desencripta; si falla, levantarás excepción
            credentials_data[credential_name] = decrypt(encrypted_value)
        else:
            credentials_data[credential_name] = decrypt(encrypted_value)

    return credentials_data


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


def load_to_dataframe(file_path: str) -> pd.DataFrame:
    """
    Carga un archivo CSV o Excel en un DataFrame de pandas.

    Parámetros:
    - file_path: Ruta al fichero (.csv, .xls, .xlsx)
    - **kwargs: Argumentos adicionales para pandas.read_csv o pandas.read_excel

    Retorna:
    - pd.DataFrame con los datos cargados.

    Lanza:
    - ValueError si el formato no es soportado.
    """
    try:
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext == ".csv":
            return pd.read_csv(file_path,  sep=";", encoding="utf-8")
        elif ext in (".xls", ".xlsx"):
            return pd.read_excel(file_path)
        else:
            raise ValueError(f"Formato no soportado: {ext}")
    except Exception as e:
        return f"Error al cargar archivo cierre de incident: {e}"


def init_excel(path):
    """
    Crea el archivo Excel si no existe, con cabecera.
    """
    if not os.path.exists(path):
        wb = Workbook()
        ws = wb.active
        ws.title = "Resultados"
        ws.append(["Status", "Número Incidente"])
        wb.save(path)

def append_to_excel(item, path, status, numero_incidente):
    """
    Abre el Excel existente y añade una fila al final.
    """
    wb = load_workbook(path)
    ws = wb.active
    ws.append([item, status, numero_incidente])
    wb.save(path)



def incedent_close():
    # Credenciales y token
    cred  = get_db_credentials()
    token = authenticate_with_remedy(cred)

    # Cargo el DataFrame (ajusta extensión y parámetros según tu fichero)
    df = load_to_dataframe("Incidentes_RF_Cierre.xlsx")
    if df is None or df.empty:
        return
    
    # Inicializar (solo crea el archivo y la cabecera la primera vez)
    init_excel("resultados.xlsx")

    # Para cada fila construyo el payload y llamo a la función
    for i, row in df.iterrows():
        sp_reason = row["status_reason"]
        if sp_reason in status_reason:
            eng_reason = status_reason[sp_reason]
            payload = {
                "incident":        row["numero_incidente"],
                "resolution_note": row["Comentario de Cierre"],
                "reason":          eng_reason,
                "status":          "Closed",
            }
            # resolver sólo cuando tienes payload válido
            status = remedy_resolve_inc(payload, token, cred)
            print(status, row["numero_incidente"])
            append_to_excel(f"Item - {i+1}","resultados.xlsx", status.get("detail"), row["numero_incidente"])
        else:
            # manejar casos en que no esté en el dict
            print(f"Motivo desconocido para incidente {row['numero_incidente']}: {sp_reason}")

if __name__ == "__main__":
    incedent_close()