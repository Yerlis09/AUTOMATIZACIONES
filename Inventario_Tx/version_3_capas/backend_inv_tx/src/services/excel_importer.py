"""Archivo que realiza la importacion de los archivos excel a la base de datos."""
import importlib
from itertools import chain
import json
import os
import re
import logging
from pathlib import Path
import shutil
import pandas as pd
import oracledb
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from src.db.global_config import session
from src.controller.desencriptar_data import consultar_inv_tx_properties
from src.models.gestor_huawei import GestorHuawei
from src.models.gestor_nokia import GestorNokia
from src.models.inventario_maximo import InventarioMaximo
from src.models.historico_gestor_huawei import HistoricoGestorHuawei
from src.models.historico_gestor_nokia import HistoricoGestorNokia
from src.models.historico_inventario_maximo import HistoricoInventarioMaximo

# Configuración del logger
logger = logging.getLogger(__name__)

path_to_excel_files = Path("data")
processed_dir = Path("historico_insumos")


def conectar_oracle_ptm_maximo():
    """
    Establece la conexión con la base de datos Oracle PTM usando la configuración
    proporcionada en el diccionario inv_tx_properties_dict.
    Se espera que el diccionario contenga las siguientes claves:
        - "user_db_maximo": Usuario de la base de datos
        - "pass_db_maximo": Contraseña
        - "host_maximo": Host donde se encuentra la base de datos
        - "port_maximo": Puerto de conexión
        - "service_name_maximo": Nombre del servicio de la base de datos
    """
    try:
        
        inv_tx_properties_dict = consultar_inv_tx_properties()
        # Validar que el diccionario no esté vacío
        if not inv_tx_properties_dict:
            raise ValueError("El diccionario de propiedades está vacío. Abortando la conexión.")
         
        # Extraer las propiedades necesarias del diccionario para crear la conexion a la bd de PTM
        HOST_MAXIMO = inv_tx_properties_dict["host_db_maximo"]
        PORT_MAXIMO = inv_tx_properties_dict["port_db_maximo"]
        SERVICE_NAME_MAXIMO = inv_tx_properties_dict["service_name_db_maximo"]
        PASS_MAXIMO = inv_tx_properties_dict["pass_db_maximo"]
        USER_MAXIMO = inv_tx_properties_dict["user_db_maximo"]
        
       # Activar modo thin (por defecto es thin si no tienes Instant Client)
        dsn = oracledb.makedsn(HOST_MAXIMO, PORT_MAXIMO, service_name=SERVICE_NAME_MAXIMO)

        conexion = oracledb.connect(user=USER_MAXIMO, password=PASS_MAXIMO, dsn=dsn)
        logger.info("Conexión exitosa con oracledb.")
        return conexion
    except oracledb.Error as e:
        logger.error("Error al conectar a la base de datos: %s", e)
        return None


def exportar_excel_maximo(df):
    """
    Exporta df de maximo a un archivo Excel'.
    """
    from src.controller.inventario_controller import validar_ruta_guardado
    ruta_guardado = validar_ruta_guardado('data', 'FUSION_INV.xlsx')
    try:
        with pd.ExcelWriter(ruta_guardado, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)
        logger.info("Archivo Excel guardado exitosamente en %s", ruta_guardado)
    except Exception as e:
        logger.error("Error al exportar el archivo Excel: %s", e)


def ejecutar_consulta(query, conexion):
    """
    Ejecuta una consulta SQL y retorna un DataFrame.
    """
    try:
        logger.info("Ejecutando la consulta...")
        return pd.read_sql(query, conexion)
    except Exception as e:
        logger.error("Error al ejecutar la consulta: %s", e)
        return None


def metodo_consulta():
    """
    Ejecuta una consulta en la base de datos Oracle y exporta los resultados a un archivo Excel.
    """
    # Script SQL para nombres de columnas en la tabla
    scripts_maximo = '''
    SELECT
    CINUM,
    STATUS,
    CILOCATION,
    PERSONGROUP,
    CAPA,
    CRITICIDAD,
    DIR_IP,
    FABRICANTE,
    ID_BGP_MPLS,
    MODELO,
    NOMBRE_OSS,
    OBSOLECENCIA,
    PARCHADO,
    SITIO,
    TIPO_SITIO,
    UBI_FILA 
    FROM
    (
            SELECT
                CI.CINUM,
                CI.STATUS,
                CI.CILOCATION,
                CI.PERSONGROUP,
                CISPEC.ASSETATTRID,
                CISPEC.ALNVALUE 
            FROM
                MAXIMO.CI@DASHBOARD 
                LEFT JOIN
                    MAXIMO.CISPEC@DASHBOARD 
                    ON CI.CINUM = CISPEC.CINUM 
            WHERE
                CI.CLASSSTRUCTUREID = '5938' 
    )
    PIVOT (MIN(ALNVALUE) FOR ASSETATTRID IN 
        (
            'CAPA' AS CAPA,
            'CRITICIDAD' AS CRITICIDAD,
            'DIRECCION IP' AS DIR_IP,
            'FABRICANTE' AS FABRICANTE,
            'ID BGP MPLS' AS ID_BGP_MPLS,
            'MODELO' AS MODELO,
            'NOMBRE OSS' AS NOMBRE_OSS,
            'OBSOLESCENCIA' AS OBSOLECENCIA,
            'PARCHADO' AS PARCHADO,
            'SITIO' AS SITIO,
            'TIPO_SITIO' AS TIPO_SITIO,
            'UBICACION_FILA' AS UBI_FILA 
        )) 
    '''
    conexion = conectar_oracle_ptm_maximo()
    if conexion is None:
        return

    try:
        df = pd.read_sql(scripts_maximo, conexion)
        if not df.empty:
            exportar_excel_maximo(df)
        else:
            logger.warning("La consulta no devolvió datos.")
    except Exception as e:
        logger.error("Error al ejecutar la consulta o procesar los datos: %s", e)
    finally:
        conexion.close()
        logger.info("Conexión cerrada correctamente.")
        

def convertir_nombre_archivo(nombre_archivo):
    """Función que convierte la clase a nombre de archivo."""
    return re.sub(r'([a-z])([A-Z])', r'\1_\2', nombre_archivo).lower()


def cargar_modelo(nombre_modelo):
    """Carga un modelo dado su nombre. El modelo se importa dinámicamente a 
    partir del nombre proporcionado."""
    try:
        nombre_archivo = convertir_nombre_archivo(nombre_modelo)
        module_path = f"src.models.{nombre_archivo}"
        module = importlib.import_module(module_path)  # Carga el módulo
        return getattr(module, nombre_modelo)
    except ModuleNotFoundError as e:
        logger.error("No se encontró el módulo '%s' para el modelo '%s'. Error: %s",
                     module_path, nombre_modelo, e)
        raise ImportError(f"No se encontró el módulo '{
                          module_path}' para el modelo '{nombre_modelo}'") from e
    except AttributeError as e:
        logger.error("No se encontró el modelo '%s' en el módulo '%s'. Error: %s",
                     nombre_modelo, module_path, e)
        raise AttributeError(f"No se encontró el modelo '{
                             nombre_modelo}' en el módulo '{module_path}'") from e
    except Exception as e:
        logger.error(
            "Error inesperado al cargar el modelo '%s': %s", nombre_modelo, e)
        raise RuntimeError(f"Error inesperado al cargar el modelo '{
                           nombre_modelo}': {e}") from e


def validar_archivos(config_path):
    """Valida si los archivos mencionados en el archivo de configuración existen en la ruta indicada."""
    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            mappings = json.load(file)

        archivos_faltantes = []

        for item in mappings['model_mappings']:
            file_pattern = item['file_pattern']

            archivos_coincidentes = [
                archivo.stem  # Solo tomamos el nombre sin la extensión
                # Buscar todos los archivos
                for archivo in path_to_excel_files.glob("*")
                # Coincidir con el patrón
                if re.search(file_pattern, archivo.stem)
            ]

            if not archivos_coincidentes:
                archivos_faltantes.append(file_pattern)

        if archivos_faltantes:
            # Si falta algún archivo, registrar un error y retornar False
            logger.error("Los siguientes archivos no se encuentran: %s",
                         ', '.join(archivos_faltantes))
            return False
        return True  # Todos los archivos existen
    except Exception as e:
        logger.error("Error al validar los archivos de configuración: %s", e)
        return False


def cargar_mapeo_dinamico(config_path):
    """Función que carga el mapeo de archivos y modelos desde un archivo de configuración JSON."""

    # Validación de archivos antes de cargar el mapeo
    if not validar_archivos(config_path):
        logger.error(
            "Error en la validación de archivos, no se puede continuar con el mapeo dinámico.")
        return None  # Si no se encuentran los archivos, retornar None

    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            mappings = json.load(file)
        model_mappings = {}
        for item in mappings['model_mappings']:
            model_class = cargar_modelo(item['model'])
            model_mappings[item['file_pattern']] = {
                "model": model_class,
                "json_path": item['json_path']
            }
        return model_mappings
    except FileNotFoundError as e:
        logger.error("El archivo de configuración no se encontró: %s", e)
    except json.JSONDecodeError as e:
        logger.error("Error al parsear el archivo JSON: %s", e)
    except Exception as e:
        logger.error("Error al cargar el mapeo dinámico: %s", e)
    return None


def transferir_datos(modelo_origen, modelo_historico):
    """Metodo que transfiere los registros de la tabla origen a la tabla historico."""
    try:
        # Trae todos los registros del modelo definido
        registros = session.query(modelo_origen).all()
        if registros:
            logger.info(f"Se han recuperado registros. Tipo de 'registros': {
                        type(registros)}")
            # Convertir en lista para usar len
            registros_list = list(registros)
            logger.info(f"Se han recuperado {len(registros_list)} registros de {
                        modelo_origen.__name__}")
        else:
            logger.warning(f"No se encontraron registros en {
                           modelo_origen.__name__}")
        if registros:
            # Accede al metodo to_dict_transf() por cada iteración
            registros_dict = [registro.to_dict_transf()
                              for registro in registros]
            # Inserta todos los registros de la tabla origen en la tabla historico
            session.bulk_insert_mappings(modelo_historico, registros_dict)
            # Elimina los registros de la tabla origen
            session.query(modelo_origen).delete()
            # Confirma los cambios
            session.commit()
            logger.info("Se han transferido %d registros de %s a %s.",
                        len(registros), modelo_origen.__name__, modelo_historico.__name__)
        else:
            logger.warning("No se encontraron registros en %s para transferir.",
                           modelo_origen.__name__)
    except Exception as e:
        session.rollback()  # hacer rollback en caso de error
        logger.error("Error al transferir datos de %s a %s: %s",
                     modelo_origen.__name__, modelo_historico.__name__, e)


def transferir_registros_historico():
    """Metodo que hace el llamado a la función transferir_datos y pasa la session y los modelos."""
    try:
        # Realiza las transferencias de datos
        logger.info("Iniciando la transferencia de registros históricos.")
        transferir_datos(InventarioMaximo, HistoricoInventarioMaximo)
        transferir_datos(GestorNokia, HistoricoGestorNokia)
        transferir_datos(GestorHuawei, HistoricoGestorHuawei)
        logger.info("Transferencia de registros históricos completada.")
    except SQLAlchemyError as db_err:
        if session:
            session.rollback()
        logger.error(
            "Error de base de datos al transferir registros: %s", db_err)
    finally:
        if session:
            session.close()


def leer_archivo(ruta_archivo, model):
    """Lee un archivo (CSV o Excel) dependiendo de su extensión y el modelo especificado.

    Esta función detecta la extensión del archivo y, en función de ella, utiliza el 
    lector adecuado para CSV o Excel. Si el archivo corresponde a un modelo específico 
    (por ejemplo, GestorHuawei), puede aplicar configuraciones especiales, como omitir 
    las primeras filas en archivos CSV."""
    try:
        # Obtener la extensión del archivo
        extension = os.path.splitext(ruta_archivo)[1].lower()
        # CSV específico para GestorHuawei
        if model == GestorHuawei and extension == '.csv':
            df = pd.read_csv(ruta_archivo, skiprows=3, encoding='latin-1')
        elif extension == '.csv':
            # Leer archivo CSV
            df = pd.read_csv(ruta_archivo, encoding='latin-1')
        elif extension in ['.xls', '.xlsx']:
            # Leer archivo Excel
            df = pd.read_excel(ruta_archivo)
        else:
            logger.error("Formato de archivo no soportado: %s", extension)
            raise ValueError(f"Formato de archivo no soportado: {extension}")

        return df
    except Exception as e:
        logger.error("Error al leer el archivo %s: %s", ruta_archivo, e)
        return None


def limpiar_ruta():
    """
    Limpia el directorio histórico antes de mover nuevos archivos.
    Retorna True si la limpieza fue exitosa, False si hubo errores.
    """
    try:
        if not os.path.exists(processed_dir):
            os.makedirs(processed_dir)
            logger.info("Directorio histórico creado: %s", processed_dir)

        for archivo in os.listdir(processed_dir):
            archivo_path = os.path.join(processed_dir, archivo)
            if os.path.isfile(archivo_path) or os.path.islink(archivo_path):
                # Eliminar archivos o enlaces simbólicos
                os.unlink(archivo_path)
                logger.info("Archivo eliminado: %s", archivo_path)
            elif os.path.isdir(archivo_path):
                shutil.rmtree(archivo_path)  # Eliminar directorios
                logger.info("Directorio eliminado: %s", archivo_path)
        return True
    except Exception as e:
        logger.error("Error durante la limpieza de la ruta: %s", e)
        return False


def cargar_archivos_excel_ruta():
    """Metodo que permite cargar los archivos excel."""

    archivos_procesados = False

    # Devuelve el json mapeado
    model_mapping = cargar_mapeo_dinamico("src/utils/model_mapping.json")
    try:
        transferir_registros_historico()
        # Convertir los generadores a listas
        archivos_csv = list(path_to_excel_files.glob("*.csv"))
        archivos_xlsx = list(path_to_excel_files.glob("*.xlsx"))

        # Usar itertools.chain para combinar ambas listas
        archivos = chain(archivos_csv, archivos_xlsx)

        directorio_limpidado = limpiar_ruta()

        # Itera sobre todos los archivos con extención .xlsx
        for ruta_archivo in archivos:
            try:
                # Extraer el nombre del archivo sin la extensión
                nombre_archivo = ruta_archivo.stem
                # Buscar coincidencias con las claves en el diccionario de mapeo
                for key, model in model_mapping.items():
                    # Verifica si la clave es una cadena de texto (str) y
                    # si se encuentra en el nombre del archivo
                    if isinstance(key, str) and re.search(key, nombre_archivo):
                        # model = model_mapping[key]
                        logger.info(
                            "Procesando el archivo: %s con el modelo: %s", ruta_archivo, model)
                        # Carga el excel en un dataframe
                        df = leer_archivo(ruta_archivo, model['model'])
                        insertado = procesar_insertar_data_bd(
                            df, model['model'], model['json_path'], ruta_archivo, directorio_limpidado)

                        # Si el archivo fue procesado con éxito, marcarlo como procesado
                        if insertado:
                            archivos_procesados = True
            except Exception as e:
                logger.error(
                    "Error al procesar el archivo %s: %s", ruta_archivo, e)
    except Exception as e:
        logger.error("Error inesperado al cargar archivos: %s", e)

    return archivos_procesados


def normalizacion_y_limpieza_data(df: pd.DataFrame, json_path):
    """Normaliza y renombra las columnas del dataframe para que coincida con el modelo"""
    try:
        with open(json_path, 'r', encoding='utf-8') as file:
            # Carga el json con los nombres para reemplazar
            column_mapping = json.load(file)
        if column_mapping is None:
            logger.error(
                "No se pudo cargar el JSON para el modelo especificado.")
            raise ValueError(
                "No se pudo cargar el JSON para el modelo especificado.")

        # Renombrar las columnas del DataFrame según el mapeo del JSON
        df.rename(columns=column_mapping, inplace=True)
        # Convertir la columna 'created_on' a tipo String
        if 'created_on' in df.columns:
            # Convierte la columna a datetime
            df['created_on'] = pd.to_datetime(
                df['created_on'], errors='coerce')
            df['created_on'] = df['created_on'].dt.strftime(
                '%Y-%m-%d %H:%M:%S')

        if 'manufacture_date' in df.columns:
            # Convertir la columna a datetime y manejar los errores (invalidos se convierten a NaT)
            df['manufacture_date'] = pd.to_datetime(
                df['manufacture_date'], errors='coerce', dayfirst=False)
            df['manufacture_date'] = df['manufacture_date'].dt.strftime(
                '%Y-%m-%d %H:%M:%S')  # Convierte a formato string

    except FileNotFoundError as fnf_error:
        logger.error("El archivo JSON no se encontró: %s", json_path)
        raise RuntimeError(f"Error al cargar el archivo JSON: {
                           fnf_error}") from fnf_error
    except json.JSONDecodeError as json_error:
        logger.error("Error al decodificar el archivo JSON: %s", json_path)
        raise RuntimeError(f"Error al decodificar el archivo JSON: {
                           json_error}") from json_error
    except (KeyError, ValueError) as key_error:
        logger.error(
            "Error con los datos en el archivo JSON o los datos del dataframe: %s", key_error)
        raise RuntimeError(f"Error en normalización y limpieza de datos: {
                           key_error}") from key_error
    except Exception as e:
        logger.error("Error inesperado en la normalización de datos: %s", e)
        raise RuntimeError(f"Error inesperado: {e}") from e
    return df


def generar_id_registro_dataframe(df: pd.DataFrame, model):
    """Genera los identificadores (ID) dependiendo del modelo especificado."""
    try:
        if model is None:
            logger.error("No se encontró un modelo válido")
            raise ValueError("No se encontró un modelo válido")
        # Genera el ID basado en el modelo
        if isinstance(model, type) and model == InventarioMaximo:
            # Una función lambda para definir cómo se generará cada valor de la nueva columna
            df['id_maximo'] = df.apply(
                lambda row: f"{row['dir_ip']}-{row['cinum']}", axis=1)
        elif isinstance(model, type) and model == GestorHuawei:
            df['id_gestor_h'] = df.apply(
                lambda row: f"{row['ne_ip_address']}-{row['ne_name']}", axis=1)
        elif isinstance(model, type) and model == GestorNokia:
            df['id_gestor_n'] = df.apply(
                lambda row: f"{row['site_id']}-{row['site_name']}", axis=1)

    except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError) as e:
        logger.error("Error al generar los IDs de los registros: %s", e)
        raise RuntimeError(
            f"Error al generar los IDs de los registros: {e}") from e
    except Exception as e:
        logger.error(
            "Error inesperado al generar los IDs de los registros: %s", e)
        raise RuntimeError(f"Error inesperado: {e}") from e
    return df


def mover_reporte_a_historico(ruta_reporte):
    """Mueve un archivo al directorio histórico, reemplazando cualquier archivo existente
    con el mismo nombre.
    """
    try:
        # Crear el directorio si no existe
        if not os.path.exists(processed_dir):
            os.makedirs(processed_dir)
            logger.info("Directorio histórico creado: %s", processed_dir)

        # Construir la ruta destino con el mismo nombre
        nombre_archivo = os.path.basename(ruta_reporte)
        destination_path = os.path.join(processed_dir, nombre_archivo)

        # Mover el archivo al directorio histórico
        shutil.move(ruta_reporte, destination_path)
        logger.info("Archivo movido a %s.", destination_path)
        return destination_path
    except FileNotFoundError:
        logger.error("El archivo %s no existe.", ruta_reporte)
        return None
    except PermissionError:
        logger.error(
            "Permiso denegado para mover el archivo %s.", ruta_reporte)
        return None
    except Exception as e:
        logger.error("Error al mover el archivo %s debido a: %s",
                     ruta_reporte, e)
        return None


def procesar_insertar_data_bd(df: pd.DataFrame, model, json_path, ruta_archivo, directorio_limpidado):
    """Procesa la data y hace la inserción a la bd"""
    try:
        # Verificar si hay datos a importar
        if df.empty:
            logger.info(
                "No se encontraron registros que coincidan con los criterios especificados.")
            return

       # df procesado y normalizado
        df = normalizacion_y_limpieza_data(df, json_path)
        df = generar_id_registro_dataframe(df, model)

        # Convertir DataFrame a una lista de diccionarios
        data_to_insert = df.to_dict(orient='records')

        if not data_to_insert:
            logger.info("No hay registros válidos para insertar.")
            return

        # Hace la inserción masiva de los regitros
        session.bulk_insert_mappings(model, data_to_insert)
        # Confirmar los cambios en la base de datos
        session.commit()
        logger.info(
            "Se han importado %d registros a la base de datos.", len(data_to_insert))

        if directorio_limpidado:
            mover_reporte_a_historico(ruta_archivo)
        return True
    except SQLAlchemyError as db_err:
        if session:
            session.rollback()  # Si surge algún error hace un rollback
        logger.error(
            "Error de base de datos al insertar registros desde el archivo %s: %s", ruta_archivo, db_err)
        return False
    except Exception as e:
        logger.error(
            "Error inesperado al procesar el archivo %s: %s", ruta_archivo, e)
        return False
    finally:
        if session:
            session.close()  # Cierra la sesión
