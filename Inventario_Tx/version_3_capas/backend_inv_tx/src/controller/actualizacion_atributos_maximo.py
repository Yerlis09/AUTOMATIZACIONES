import glob
import ipaddress
import json
import logging
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import requests
from requests.auth import HTTPBasicAuth
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from src.controller.desencriptar_data import consultar_inv_tx_properties

logger = logging.getLogger(__name__)

inv_tx_properties_dict = consultar_inv_tx_properties()
# Validar que el diccionario no esté vacío
if not inv_tx_properties_dict:
    raise ValueError("El diccionario de propiedades está vacío. Abortando la conexión.")
    
# Extraer las propiedades necesarias del diccionario
MAXIMO_API_URL = inv_tx_properties_dict["url_api_maximo"]
MAXIMO_API_USER  = inv_tx_properties_dict["user_api_maximo"]
MAXIMO_API_PASSWORD = inv_tx_properties_dict["pass_api_maximo"]
PROCESSED_DIR = Path("historico_insumos") # Ruta donde se almacenan los archivos procesados, definida como un objeto Path

# Constantes
THREADS = 10  # Número de hilos a utilizar en el procesamiento paralelo

class Contenedor:
    sum_hl_update_fabricante = 0
    sum_hl_update_modelo = 0
    sum_hl_update_ip = 0
    sum_hl_update_nombre_oss = 0

def crear_sesion_con_reintentos() -> requests.Session:
    """Crear y configurar una sesión de `requests` con un adaptador que maneja reintentos automáticos. 
    Los reintentos se configuran para un total de 5 intentos y un tiempo de espera exponencial entre intentos. 
    Además, se definen los códigos de estado HTTP (500, 502, 503, 504) que deben activar un reintento automático."""
    try:
        # Crear una nueva sesión de requests
        session = requests.Session()

        # Configurar reintentos con un adaptador HTTP
        retries = Retry(
            total=5,                # Número total de intentos, incluyendo el primero
            backoff_factor=0.5,      # Factor de retroceso exponencial para los tiempos de espera entre intentos
            status_forcelist=[500, 502, 503, 504]  # Lista de códigos de estado que activan reintentos automáticos
        )
        
        # Montar el adaptador en los esquemas HTTP y HTTPS para manejar los reintentos
        session.mount('http://', HTTPAdapter(max_retries=retries))
        session.mount('https://', HTTPAdapter(max_retries=retries))

        return session
    except requests.exceptions.RequestException as e:
        logger.error("Error al crear la sesión de requests: %s", e)
    except Exception as e:
        logger.error("Error inesperado: %s", e)
    
    return None


def cargar_mapeo_dinamico(path: str):
    """Carga el archivo de mapeo dinámico."""
    try:
        # Abrir el archivo especificado en la ruta 'path' con codificación UTF-8
        with open(path, 'r', encoding="utf-8") as file:
            # Cargar los datos del archivo JSON
            return json.load(file)
    except FileNotFoundError as fnf_error:
        logger.error("Archivo no encontrado: %s", fnf_error)
    except json.JSONDecodeError as json_error:
        logger.error("Error al decodificar el archivo JSON: %s", json_error)
    except Exception as e:
        logger.error("Error al cargar el archivo de mapeo dinámico: %s", e)
    return None


def obtener_url_location(cinum: str) -> str:
    """Obtiene la URL del location en Maximo a partir del CINUM proporcionado."""

    # Crear una sesión de requests
    session = crear_sesion_con_reintentos()

    # Parámetros de consulta para la API de Maximo
    params = {
        'lean': '1',
        'oslc.where': f'cinum="{cinum}"',  # Condición de búsqueda por CINUM
        'oslc.select': '*'                # Seleccionar todos los atributos
    }

    try:
        # Realizar la solicitud GET a la API de Maximo
        response = session.get(
            MAXIMO_API_URL,
            params=params,
            auth=HTTPBasicAuth(MAXIMO_API_USER, MAXIMO_API_PASSWORD),
            timeout=(30, 30) # Tiempo límite para evitar bloqueos
        )
        # Validar el código de respuesta y verificar la existencia de datos
        if response.status_code == 200 and response.json().get('member'):
            # Si la respuesta es exitosa (código 200) y contiene el campo 'member', retorna la URL del primer miembro.
            return response.json()['member'][0]['href']
        logger.warning("No se encontró un registro con CINUM: %s", cinum)
    except requests.exceptions.RetryError:
        logger.error("No se pudo completar la solicitud tras múltiples intentos para %s", cinum)
    except requests.exceptions.RequestException as req_err:
        logger.error("Error al obtener la URL de location: %s", req_err)
    return None


def actualizar_atributos_fabricante_maximo(cinum: str, fabricante: str, modelo: str, location: str, ip: str, nombre_oss_actual:str):
    """Actualiza los atributos del fabricante y modelo en Maximo para un CINUM específico."""
    print("######ENTRANDO AL METODO DE ACTUALIZACIÓN DE ATRIBUTOS######")
    try:
        
        # Validar si se encontró un location para continuar
        if not location:
            logger.warning("No se encontró location para CINUM: %s", cinum)
            return
        
        # Crear una sesión de requests
        session = crear_sesion_con_reintentos()
        # Obtener los datos del fabricante y modelo según los archivos procesados

        # Diccionario con posibles atributos a añadir, incluyendo la IP
        atributos = {
            "DIRECCION IP": ip,
            "FABRICANTE": fabricante,
            "MODELO": modelo,
            "NOMBRE OSS": nombre_oss_actual
        }

        print("Metodo de actualización: %s", atributos)

        # Filtrar solo los atributos con valores válidos (no None, no vacío)
        atributos_validos = {attr: value for attr, value in atributos.items() if value}
        print("atributos_validos: %s", atributos_validos)

        # Si no hay atributos válidos, no se realiza la solicitud
        if not atributos_validos:
            logger.warning("No se proporcionaron datos para actualizar en CINUM %s", cinum)
            return

        # Construcción del payload
        payload = {"spi:cispec": [
            {"spi:assetattrid": attr, "spi:alnvalue": value}
            for attr, value in atributos_validos.items()
        ]}


        # Incrementar contadores según los atributos enviados
        if "FABRICANTE" in atributos_validos:
            Contenedor.sum_hl_update_fabricante += 1
        if "MODELO" in atributos_validos:
            Contenedor.sum_hl_update_modelo += 1
        if "DIRECCION IP" in atributos_validos:
            Contenedor.sum_hl_update_ip += 1  
        if "NOMBRE OSS" in atributos_validos:
            Contenedor.sum_hl_update_nombre_oss += 1  

        
        # Definir los encabezados para la solicitud
        headers = {'x-method-override': 'PATCH', 'patchtype': 'MERGE', 'properties': '*'}
        
        try:
            # Realizar la solicitud a la API de Maximo
            response = session.post(
                location,
                json=payload,
                headers=headers,
                auth=HTTPBasicAuth(MAXIMO_API_USER, MAXIMO_API_PASSWORD),
                timeout=10
            )

            # Evaluar el resultado de la respuesta
            if response.status_code == 200:
                logger.info("Atributos actualizados correctamente en: %s", location)
            else:
                logger.error("Error al actualizar atributos en %s: %s", location, response.status_code)
        except requests.exceptions.RequestException as req_err:
            logger.error("Error en la solicitud HTTP para CINUM %s: %s", cinum, req_err)
    except requests.exceptions.RetryError:
        logger.error(f"No se pudo completar la solicitud tras múltiples intentos para {location}.")
    except Exception as e:
        logger.error("Error al actualizar atributos para CINUM %s: %s", cinum, e)


def procesar_diferencias(cinum, fabricante, modelo_encontrado, fabricante_actual, modelo_actual, ip_encontrada, nombre_oss_actual, ip_address):
    """Procesa las diferencias entre el modelo y fabricante encontrados y los actuales."""
    
    if not cinum:
            logger.error("Argumentos insuficientes: cinum=%s", cinum)
            return

    try:
        location_url = obtener_url_location(cinum)
        if not location_url:
            logger.warning("No se pudo encontrar la URL del location para CINUM: %s", cinum)
            return

        # Caso 1: Las IPs ya sabemos que son distintas
        if ip_encontrada:  # Caso específico de IP conocida como distinta
            if modelo_encontrado == modelo_actual and fabricante == fabricante_actual and nombre_oss_actual == cinum:
                # Modelo y fabricante son iguales
                atributos_a_actualizar = {
                    "cinum": cinum,
                    "fabricante": None,
                    "modelo": None,
                    "location_url": location_url,
                    "ip": ip_encontrada,  # Actualizamos la IP
                    "nombre_oss_actual": None
                }
                logger.info("Caso 1: IP diferente, pero modelo y fabricante son iguales. Datos a actualizar: %s", atributos_a_actualizar)
                return atributos_a_actualizar

            elif modelo_encontrado != modelo_actual or fabricante != fabricante_actual or pd.isna(nombre_oss_actual) or nombre_oss_actual in [None, '', 'null']:
                # Modelo o fabricante son diferentes
                atributos_a_actualizar = {
                    "cinum": cinum,
                    "fabricante": fabricante if fabricante != fabricante_actual else None,
                    "modelo": modelo_encontrado if modelo_encontrado != modelo_actual else None,
                    "location_url": location_url,
                    "ip": ip_encontrada,  # Actualizamos la IP
                    "nombre_oss_actual": cinum
                }
                logger.info("Caso 2: IP diferente, y modelo o fabricante son diferentes o nombre_oss esta vacio. Datos a actualizar: %s", atributos_a_actualizar)
                return atributos_a_actualizar 
        else:
            # Comparación de modelo y fabricante
            if modelo_encontrado != modelo_actual or fabricante != fabricante_actual or pd.isna(nombre_oss_actual) or nombre_oss_actual in [None, '', 'null']:
                if not location_url:
                    logger.warning("No se pudo encontrar la URL del location para CINUM: %s", cinum)
                    return
                
                # Preparar registro para actualización
                atributos_a_actualizar = {
                    "cinum": cinum,
                    "fabricante": fabricante if fabricante != fabricante_actual else None,
                    "modelo": modelo_encontrado if modelo_encontrado != modelo_actual else None,
                    "location_url": location_url,
                    "ip": ip_address,
                    "nombre_oss_actual": cinum
                }

                logger.info(
                    "Atributos agregados para su posterior actualización: %s", atributos_a_actualizar)
                return atributos_a_actualizar  # Devuelve el registro que necesita ser actualizado
        return None
    except ValueError as ve:
        logger.error("Error de valor al procesar CINUM %s: %s", cinum, ve)
        return None
    except ConnectionError as ce:
        logger.error("Error de conexión al procesar CINUM %s: %s", cinum, ce)
        return None
    except Exception as e:
        logger.error("Error inesperado al procesar diferencias entre modelos y fabricantes: %s", e)
        return None

def filtrar_datos(df: pd.DataFrame, cinum: str, ip_address: str, fabricante: str, columna_modelo: str):
    """Filtra los datos según el fabricante y devuelve el modelo encontrado."""
    try:
        filtro = None
        if fabricante == "HUAWEI":
            filtro = (df['NE Name'] == cinum) & (df['NE IP Address'] == ip_address)
        elif fabricante == "NOKIA":
            filtro = (df['Site Name'] == cinum) & (df['Site ID'] == ip_address)
    
       # Si no se encontró ningún filtro aplicable o no hay coincidencias, retornar valores actuales
        if filtro is None or not filtro.any():
            logger.info("No se encontraron registros coincidentes para CINUM: %s, IP: %s", cinum, ip_address)
            return None
        
        return df.loc[filtro, columna_modelo].iloc[0]
    except KeyError as e:
        logger.error("Columna no encontrada en el DataFrame: %s", e)
    except Exception as e:
        logger.error("Error al filtrar datos en el DataFrame: %s", e)
    return None


def cargar_datos_archivo(archivo: str, skip_rows: int):
    """Carga el archivo CSV con las filas indicadas a omitir."""
    try:
        return pd.read_csv(archivo, skiprows=skip_rows, encoding="latin-1")
    except FileNotFoundError as e:
        logger.error("Archivo no encontrado: %s", e)
    except pd.errors.EmptyDataError as e:
        logger.error("El archivo CSV está vacío: %s", e)
    except Exception as e:
        logger.error("Error inesperado al cargar archivo CSV: %s", e)
    return None


def validar_archivo_fabricante(ruta, fabricante):
    """Verifica si existe un archivo para el fabricante."""
    try:
        archivos = glob.glob(ruta)
        if not archivos:
            logger.warning("No se encontró el archivo necesario para el fabricante %s", fabricante)
            return None
        return archivos[0]
    except Exception as e:
        logger.error("Error al buscar archivos para el fabricante %s: %s", fabricante, e)
        return None


def obtener_detalles_fabricante(sheet_name: str):
    """Devuelve detalles específicos del fabricante según el nombre de la hoja."""
    try:
        configuraciones = {
            "huawei": {
                "fabricante": "HUAWEI",
                "skip_rows": 3,
                "columna_modelo": "NE Type (MPU Type)",
                "columna_ip": "NE IP Address",
                "ruta": str(PROCESSED_DIR / "NE Report_*.csv"),
            },
            "nokia": {
                "fabricante": "NOKIA",
                "skip_rows": 0,
                "columna_modelo": "Shelf Type",
                "columna_ip": "Site ID",
                "ruta": str(PROCESSED_DIR / "Inventario-Nokia_Fusion_*.csv"),
            },
        }
        # Convertir el nombre de la hoja a minúsculas para hacer la búsqueda insensible a mayúsculas
        sheet_name_lower = sheet_name.lower()

        # Buscar si alguna palabra clave del fabricante está en el nombre de la hoja
        for clave, configuracion in configuraciones.items():
            if clave in sheet_name_lower:
                return configuracion

        logger.warning("No se encontró configuración para la hoja: %s", sheet_name)
        return None
    except KeyError as e:
        logger.error("No se pudo encontrar configuración para la hoja: %s", e)
        return None

# Validar si la IP es válida
def es_ip_valida(ip: str) -> bool:
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False


def filtrar_ip_gestor(df, cinum, columna_ip, fabricante, columna_modelo):
    """
    Filtra las direcciones IP válidas de los registros que coinciden con el CINUM en los gestores.
    
    Parámetros:
        df (pd.DataFrame): DataFrame que contiene los datos del gestor.
        cinum (str): Identificador CINUM del equipo.
        columna_ip (str): Nombre de la columna con la IP.
        fabricante (str): Fabricante (e.g., "HUAWEI" o "NOKIA").
        columna_modelo (str): Nombre de la columna del modelo.

    Retorna:
        tuple: (ip_valida, modelo_encontrado) o (None, None) si no se encuentran resultados.
    """
    try:
        # Crear un filtro base para el CINUM según el fabricante
        filtro = None
        if fabricante == "HUAWEI":
            filtro = df['NE Name'] == cinum
        elif fabricante == "NOKIA":
            filtro = df['Site Name'] == cinum

        if filtro is None:
            logger.warning("No se definió un filtro para el fabricante: %s", fabricante)
            return None, None
        
        # Filtrar registros con CINUM coincidente
        registros_cinum = df.loc[filtro]
        if registros_cinum.empty:
            logger.info("No se encontraron registros con CINUM coincidente: %s", cinum)
            return None, None


        # Filtrar registros con IP válida
        filtro_ip_valida = registros_cinum[columna_ip].apply(
            lambda ip: ip and es_ip_valida(ip)
        )

        registros_validos = registros_cinum.loc[filtro_ip_valida]

        if registros_validos.empty:
            logger.info("CINUM coincide, pero no se encontró una IP válida para: %s", cinum)
            return None, None

        # Devolver la primera IP válida encontrada
        ip_valida = registros_validos[columna_ip].iloc[0]
        modelo_encontrado = df.loc[filtro, columna_modelo].iloc[0]
        return ip_valida, modelo_encontrado
    except KeyError as e:
        logger.error("Columna no encontrada en el DataFrame: %s", e)
    except Exception as e:
        logger.error("Error al filtrar datos en el DataFrame: %s", e)
    return None, None

def determinar_archivo_y_datos(cinum: str, ip_address: str, sheet_name: str, modelo_actual: str, fabricante_actual: str, nombre_oss_actual: str):
    """Determina el archivo y extrae los datos necesarios según el fabricante."""
    try:
        # Obtener detalles del fabricante y hoja
        detalles_fabricante = obtener_detalles_fabricante(sheet_name)
        if not detalles_fabricante:
            logger.warning("No se encontró configuración para la hoja: %s", sheet_name)
            return None

        fabricante, skip_rows, columna_modelo, columna_ip, ruta = detalles_fabricante.values()

        # Validar si se encontró algún archivo
        archivo = validar_archivo_fabricante(ruta, fabricante)
        if not archivo:
            return None

        # Cargar y filtrar datos
        df = cargar_datos_archivo(archivo, skip_rows)
        if df is None:
            return None

        if sheet_name == "MaximoHuawei" or sheet_name == "MaximoNokia":
            modelo_encontrado = filtrar_datos(df, cinum, ip_address, fabricante, columna_modelo)
            if not modelo_encontrado:
                logger.info("No se encontró modelo para CINUM %s e IP %s", cinum, ip_address)
                return None
            return procesar_diferencias(cinum, fabricante, modelo_encontrado, fabricante_actual, modelo_actual, None, nombre_oss_actual, None)
        elif sheet_name == "IpInvalidas_Huawei" or sheet_name == "IpInvalidas_Nokia":
            modelo_encontrado = ""
            print(ip_address, "ip actual")
            ip_encontrada, modelo_encontrado = filtrar_ip_gestor(df, cinum, columna_ip, fabricante, columna_modelo)
            print(ip_encontrada, "ip encontrada")
            if not ip_encontrada:
                ip_address = ip_address.split('/')[0] if '/' in ip_address else ip_address
                if es_ip_valida(ip_address):
                    modelo_encontrado = filtrar_datos(df, cinum, ip_address, fabricante, columna_modelo)
            return procesar_diferencias(cinum, fabricante, modelo_encontrado, fabricante_actual, modelo_actual, ip_encontrada, nombre_oss_actual, ip_address)  
        else:
            ip_encontrada, modelo_encontrado = filtrar_ip_gestor(df, cinum, columna_ip, fabricante, columna_modelo)
            if not ip_encontrada:
                logger.info("No se encontró IP para CINUM %s", cinum)
                return None
            return procesar_diferencias(cinum, fabricante, modelo_encontrado, fabricante_actual, modelo_actual, ip_encontrada, nombre_oss_actual, None)
    except Exception as e:
        logger.error("Error inesperado en determinar_archivo_y_datos: %s", e)
        return None


def leer_hoja_excel(excel_data, sheet_name, columnas):
    """
    Lee una hoja específica de un archivo Excel y devuelve un DataFrame con columnas seleccionadas.
    """
    try:
        return excel_data.parse(sheet_name, usecols=columnas, dtype=str)
    except Exception as e:
        logger.error("Error al leer la hoja '%s': %s", sheet_name, e)
        return pd.DataFrame()
    
    
def procesar_fila(elemento, sheet_name):
    """
    Procesa una fila del DataFrame verificando que CINUM no sea nulo o vacío.
    """
    cinum = elemento.get('CINUM')
    if pd.notna(cinum) and cinum:
        return cinum, elemento.get('DIR_IP'), sheet_name, elemento.get('MODELO'), elemento.get('FABRICANTE'), elemento.get('NOMBRE_OSS')
    return None


def procesar_hoja(sheet_name, excel_data, columnas, executor, header=0):
    """
    Procesa una hoja específica del archivo Excel en paralelo.
    """
    pendientes_actualizacion = []  # Lista para almacenar los registros que necesitan actualización
    futures = []
    try:
        if sheet_name in excel_data.sheet_names:
            df = pd.read_excel(excel_data, sheet_name=sheet_name, header=header)

            if df is not None and not df.empty:
                for _, elemento in df.iterrows():
                    datos_fila = procesar_fila(elemento, sheet_name)
                    if datos_fila:
                        futures.append(executor.submit(determinar_archivo_y_datos, *datos_fila))

        # Esperar a que todas las tareas se completen
        resultados = [future.result() for future in futures]

         # Combinar los resultados en pendientes_actualizacion
        for resultado in resultados:
            if resultado:  # Asegurarse de que el resultado no sea None
                pendientes_actualizacion.append(resultado)

        if not pendientes_actualizacion:
            logger.warning("La lista pendientes_actualizacion está vacía. No hay registros para actualizar.")
        else:
            logger.info("Iniciando actualización de %d registros.", len(pendientes_actualizacion))
            # Realizar las actualizaciones pendientes
            for registro in pendientes_actualizacion:
                try:
                    actualizar_atributos_fabricante_maximo(
                        registro.get("cinum"),
                        registro.get("fabricante"),
                        registro.get("modelo"),
                        registro.get("location_url"),
                        registro.get("ip"),
                        registro.get("nombre_oss_actual")
                    )
                    logger.info("Atributos actualizados para CINUM %s: %s", registro["cinum"], registro)
                except Exception as e:
                    logger.error("Error actualizando CINUM %s: %s", registro.get("cinum", "desconocido"), e)
    except Exception as e:
        logger.critical("Error crítico en el proceso de actualización: %s", e)
    except Exception as e:
        logger.error("Error al procesar la hoja %s: %s",sheet_name,e)

    return futures


def procesar_archivo_excel(ruta_reporte: Path, sheet_info: list):
    """
    Procesa el archivo Excel y actualiza los atributos en paralelo.
    """
    try:
        hojas_con_header_en_fila_2 = {
            "NombreNoIp_Nokia",
            "NombreNoIp_Huawei",
            "IpInvalidas_Huawei",
            "IpInvalidas_Nokia"
        }
        # Leer el archivo Excel completo y crear un ejecutor de hilos para procesamiento en paralelo
        with pd.ExcelFile(ruta_reporte) as excel_data, ThreadPoolExecutor(max_workers=THREADS) as executor:
            futures = []
            # Iterar sobre las hojas definidas en `sheet_info`
            for info in sheet_info:
                sheet_names = info.get("sheet_names")
                for sheet_name in sheet_names:
                    if sheet_name:
                        columnas = ["CINUM", "DIR_IP", "MODELO", "FABRICANTE", "NOMBRE_OSS"]
                        header_row = 1 if sheet_name in hojas_con_header_en_fila_2 else 0
                        futures.extend(procesar_hoja(sheet_name, excel_data, columnas, executor, header=header_row))
                
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    logger.error("Error al procesar una tarea: %s", e)
    except Exception as e:
        logger.error("Error al procesar el archivo Excel: %s", e)


def cargar_reporte_y_actualizar_atributos(ruta_reporte: str):
    """Carga el reporte y procesa las hojas de cálculo definidas en el mapeo dinámico."""
    logger.info("Iniciando la actualización de atributos...")
    try:
        # Cargar el archivo de mapeo dinámico
        model_mapping = cargar_mapeo_dinamico("src/utils/model_mapping.json")
        if not model_mapping:
            logger.error("No se pudo cargar el mapeo dinámico.")
            return

        # Extraer la información de model_mapping
        sheet_info = [
            {
                "sheet_names": mapping.get("sheet_names")
            }
            for mapping in model_mapping["model_mappings"]
        ]

        # Verificar la existencia del archivo de reporte
        ruta_reporte = Path(ruta_reporte)
        if ruta_reporte.exists():
            logger.info("Archivo encontrado: %s", ruta_reporte)
            # Procesar las hojas de cálculo del archivo Excel
            procesar_archivo_excel(ruta_reporte, sheet_info)
            logger.info("Fin actualización atributos...")
        else:
            logger.error("El archivo no existe en la ruta especificada: %s", ruta_reporte)
    except Exception as e:
        logger.error("Error inesperado durante la actualización de atributos: %s", e)