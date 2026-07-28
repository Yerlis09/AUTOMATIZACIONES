from datetime import datetime
import logging
import re
from collections import defaultdict
from pathlib import Path
import pandas as pd
import os
import time
import pythoncom
import win32com.client

from src.controller.inventario_controller import determinar_capa
from src.db.global_config import session
from src.models.inv_tx_discrepancy import InvTxDiscrepancy

logger = logging.getLogger(__name__)

def cargar_dataframe(sheet_name, excel_file, hojas_especiales):
    """
    Carga el DataFrame de la hoja considerando:
      - Para hojas especiales: omitir la primera fila y truncar en la primera fila en blanco.
      - Para hojas normales: usar header=0.
      - retorna el df
    """
    try:
        if hojas_especiales and sheet_name in hojas_especiales:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            fila_blanca = df[df.isnull().all(axis=1)].index.min()
            if not pd.isna(fila_blanca):
                df = df.iloc[:fila_blanca]
        else:
            df = pd.read_excel(excel_file, sheet_name=sheet_name, header=0)
        return df
    except Exception as e:
        print("Error al cargar el DataFrame de la hoja %s: %s", sheet_name, e)
        raise


def cargar_dataframe_(sheet_name, excel_file, hojas_especiales=None):
    """
    Carga un DataFrame desde una hoja Excel:
    - Para hojas especiales: trunca en la primera fila que contiene mayoría de NaNs.
    - Para hojas normales: carga todo con encabezado.
    """
    try:
        if hojas_especiales and sheet_name in hojas_especiales:
            df = pd.read_excel(excel_file, sheet_name=sheet_name, header=1)

            # Reemplaza espacios vacíos por NaN para poder contar correctamente
            df_clean = df.applymap(lambda x: str(x).strip() if pd.notnull(x) else x)
            df_clean = df_clean.replace({'': pd.NA})

            # Umbral: considerar fila "vacía" si el 80% o más de sus columnas son NaN
            umbral_vacio = int(len(df_clean.columns) * 0.8)

            # Detectar la primera fila que cumple con ese umbral
            for idx, row in df_clean.iterrows():
                num_nulos = row.isna().sum()
                if num_nulos >= umbral_vacio:
                    print(f"[INFO] Fila con mayoría de vacíos detectada en índice {idx}, truncando.")
                    df = df.iloc[:idx]
                    break

        else:
            df = pd.read_excel(excel_file, sheet_name=sheet_name, header=0)

        return df

    except Exception as e:
        print("Error al cargar DataFrame de hoja %s: %s", sheet_name, e)
        raise


def extraer_fecha_de_nombre(nombre_archivo: str):
    """
    Extrae la fecha del nombre del archivo, soportando formatos:
    - YYYY-MM-DD
    - YYYYMMDD
    """
    nombre = Path(nombre_archivo).stem  # quita la extensión (.xlsx)

    # Primero busca YYYY-MM-DD
    match = re.search(r"\d{4}-\d{2}-\d{2}", nombre)
    if match:
        return datetime.strptime(match.group(), "%Y-%m-%d").date()

    # Luego intenta con formato YYYYMMDD (sin guiones)
    match = re.search(r"\d{8}", nombre)
    if match:
        return datetime.strptime(match.group(), "%Y%m%d").date()

    # Si no encuentra ningún formato
    raise ValueError(f"No se encontró una fecha válida en el nombre: {nombre_archivo}")



def obtener_mapping(sheet_name):
    """
    Retorna el mapping para la hoja actual.
    Para hojas 'NokiaNoMaximo' y 'HuaweiNoMaximo' se usa un mapping especial;
    de lo contrario, se usa el mapping por defecto.
    """
    try:
        if sheet_name ==  "NokiaNoMaximo":
            return {
                "dir_ip": 0,
                "cinum": 1,
                "fabricante": "Nokia",
                "modelo": "",
                "sitio_location_ne_alias": 2,
                "status": "",
                "nombre_oss": 1,
            }
        elif sheet_name == "HuaweiNoMaximo":
            return {
                "cinum": 0,
                "modelo": 1,
                "dir_ip": 2,
                "fabricante": "Huawei",
                "sitio_location_ne_alias": 5,
                "status": "",
                "nombre_oss": 0,
            }
        else:
            return {
                "dir_ip": 0,
                "cinum": 1,
                "capa": 2,
                "fabricante": 3,
                "modelo": 4,
                "sitio_location_ne_alias": 5,
                "status": 6,
                "cilocation": 7,
                "nombre_oss": 8,
                "ubi_fila": 9,
            }
    except Exception as e:
        print("Error al obtener mapping para la hoja %s: %s", sheet_name, e)
        raise


def actualizar_registros_inactivos(sheets_keys, create_date):
    """
    Para cada hoja, consulta la BD y actualiza a inactivos los registros cuya combinación
    (cinum, dir_ip) no esté en el conjunto correspondiente de esa hoja.
    """
    try:
        for sheet_name, keys_set in sheets_keys.items():
            registros_bd = (
                session.query(InvTxDiscrepancy)
                .filter(
                    InvTxDiscrepancy.is_active == True,
                    InvTxDiscrepancy.type_discrepancy == sheet_name,
                )
                .all()
            )
            actualizar_list = []
            for registro in registros_bd:
                key_bd = (registro.cinum, registro.dir_ip)
                if key_bd not in keys_set:
                    actualizar_list.append(
                        {
                            "id": registro.id,
                            "is_active": False,
                        }
                    )

            if actualizar_list:
                session.bulk_update_mappings(InvTxDiscrepancy, actualizar_list)
                session.commit()
            else:
                print(
                    "No se encontraron registros para actualizar a inactivos en la hoja %s.",
                    sheet_name,
                )
    except Exception as e:
        print("Error al actualizar registros inactivos: %s", e)
        raise


def migrar_reporte_discrepancia_bd(reporte_discrepancias):
    """
    Migra los datos de un libro Excel a la tabla inv_tx_discrepancy.

    Por cada hoja del libro:
      - Se utiliza el nombre de la hoja para la columna 'type_discrepancy'
      - Se insertan los registros en las demás columnas en el orden esperado:
            [DIR_IP, CINUM, CAPA, FABRICANTE, MODELO, SITIO_LOCATION_NE_ALIAS,
             STATUS, NOMBRE_OSS, create_date, active]

    Se realiza un bulk insert de todos los registros de cada hoja en la tabla y se
    confirma la transacción. Además, se actualizan a inactivos aquellos registros que
    ya no aparecen en el reporte.
    """
    try:
         
        ruta = Path(reporte_discrepancias).resolve()
        reporte_discrepancias = str(ruta.relative_to(Path.cwd()))
        create_date = extraer_fecha_de_nombre(reporte_discrepancias)
        # Obtener capa HL*
        capa = determinar_capa(reporte_discrepancias)

        # Cargar el libro de Excel
        with pd.ExcelFile(reporte_discrepancias) as excel_file:
            total_registros = 0  # Para llevar el conteo total de registros migrados
            registros_list = (
                []
            )  # Lista donde se acumularán todos los registros a insertar
            mapping = {}
            hojas_especiales = [
                "IpNoNombre_Huawei", "IpNoNombre_Nokia", 
                "NombreNoIp_Nokia", "NombreNoIp_Huawei",
                "NoContieneClaveH_Huawei", ]
            sheets_keys = defaultdict(
                set
            )  # Para cada sheet_name, un set de (cinum, dir_ip) del reporte

            # Omitir la primera hoja (índice 0)
            hojas_a_procesar = excel_file.sheet_names[1:]
            print(f"Se procesarán las siguientes hojas: {hojas_a_procesar}")

            # Recorrer cada hoja del Excel
            for sheet_name in hojas_a_procesar:

                print("Iniciando migración para la hoja: %s", sheet_name)
                df = cargar_dataframe_(sheet_name, excel_file, hojas_especiales)
                mapping = obtener_mapping(sheet_name)

                # Iterar sobre cada fila del DataFrame
                for index, row in df.iterrows():
                    try:
                        registro_dict = {
                            "type_discrepancy": sheet_name,
                            "dir_ip": (
                                row[mapping["dir_ip"]]
                                if mapping.get("dir_ip") is not None
                                and not pd.isna(row[mapping["dir_ip"]])
                                else ""
                            ),
                            "cinum": (
                                row[mapping["cinum"]]
                                if mapping.get("cinum") is not None
                                and not pd.isna(row[mapping["cinum"]])
                                else ""
                            ),
                            "capa": (
                                row[mapping["capa"]]
                                if sheet_name == "ElementosSiniestradosNokia" and mapping.get("capa") is not None and not pd.isna(row[mapping["capa"]])
                                else capa
                            ),
                            'fabricante': 
                                row[mapping['fabricante']] 
                                if isinstance(mapping['fabricante'], int) 
                                and not pd.isna(row[mapping['fabricante']]) 
                                else mapping['fabricante'],
                            "modelo": (
                                row[mapping["modelo"]]
                                if isinstance(mapping["modelo"], int)
                                and not pd.isna(row[mapping["modelo"]])
                                else mapping["modelo"]
                            ),
                            "sitio_location_ne_alias": (
                                row[mapping["sitio_location_ne_alias"]]
                                if isinstance(mapping["sitio_location_ne_alias"], int)
                                and not pd.isna(row[mapping["sitio_location_ne_alias"]])
                                else ""
                            ),
                            "status": (
                                row[mapping["status"]]
                                if isinstance(mapping["status"], int)
                                and not pd.isna(row[mapping["status"]])
                                else ""
                            ),
                            "cilocation": (
                                row[mapping["cilocation"]]
                                if sheet_name in ["NokiaNoMaximo", "HuaweiNoMaximo"] 
                                and mapping.get("cilocation") 
                                is not None 
                                and not pd.isna(row[mapping["cilocation"]])
                                else ""
                            ),
                            "nombre_oss": (
                                row[mapping["nombre_oss"]]
                                if mapping.get("nombre_oss") is not None
                                and not pd.isna(row[mapping["nombre_oss"]])
                                else ""
                            ),
                            "ubi_fila": (
                                row[mapping["ubi_fila"]]
                                if mapping.get("ubi_fila") is not None
                                and not pd.isna(row[mapping["ubi_fila"]])
                                else ""
                            ),
                            "create_date": create_date
                        }
                        # Agregar llave para la validación extra (ejemplo: combinación cinum y dir_ip)
                        sheets_keys[sheet_name].add(
                            (registro_dict["cinum"], registro_dict["dir_ip"])
                        )

                        registros_list.append(registro_dict)
                        total_registros += 1
                    except Exception as e_row:
                        print(
                            "Error procesando la fila %d de la hoja %s: %s",
                            index,
                            sheet_name,
                            e_row,
                        )

                print(
                    f"Se han agregado {len(df)} registros de la hoja {sheet_name}."
                )

            if registros_list:
                # Inserta de manera masiva todos los registros en la tabla
                session.bulk_insert_mappings(InvTxDiscrepancy, registros_list)
                session.commit()
                print(
                    f"Se han migrado exitosamente {total_registros} registros a la tabla inv_tx_discrepancy."
                )
            else:
                print("No se encontraron registros para migrar.")

            # Marcar inactivos los registros que ya no aparecen en el reporte
            actualizar_registros_inactivos(sheets_keys, create_date)
    except Exception as e:
        session.rollback()  # Rollback en caso de error para mantener la integridad de la BD
        print("Error al migrar los datos: %s", e)
    finally:
        session.close()


def convertir_a_xlsx_con_formato(ruta_entrada):
    """
    Convierte un archivo .xlsb a .xlsx usando Excel de Windows (COM Automation), preservando el formato.

    Args:
        ruta_entrada (str): Ruta absoluta del archivo .xlsb

    Returns:
        str: Ruta del archivo convertido .xlsx o None si falla
    """
    pythoncom.CoInitialize()
    excel = win32com.client.Dispatch("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False

    ruta_entrada = os.path.abspath(ruta_entrada)
    carpeta, nombre_archivo = os.path.split(ruta_entrada)
    nombre_base, _ = os.path.splitext(nombre_archivo)
    ruta_salida = os.path.join(carpeta, nombre_base + ".xlsx")

    try:
        libro = excel.Workbooks.Open(ruta_entrada, ReadOnly=False)
        libro.SaveAs(ruta_salida, FileFormat=51)  # 51 = .xlsx (OpenXMLWorkbook)
        libro.Close(False)
    except Exception as e:
        print(f"[❌] Error al convertir el archivo: {e}")
        ruta_salida = None
    finally:
        excel.Quit()
        del excel
        pythoncom.CoUninitialize()
        time.sleep(1)  # Esperar para asegurar que se cierre bien Excel

    return ruta_salida

ruta = convertir_a_xlsx_con_formato(r"hist_insu\HL3\Análisis_integridad_datos_inventario_HL3(TX)_20250507.xlsb")

migrar_reporte_discrepancia_bd(ruta)