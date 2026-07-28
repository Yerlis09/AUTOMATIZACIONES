from collections import defaultdict
import logging
import os
import re
import shutil
import warnings
from pathlib import Path
from datetime import datetime, time
from openpyxl import Workbook
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter
import pandas as pd
from sqlalchemy.exc import SQLAlchemyError
from src.models.inv_tx_discrepancy import InvTxDiscrepancy
from src.controller.enviar_archivos_excel import send_email
from src.services.excel_importer import cargar_archivos_excel_ruta
from src.db.global_config import session
from src.services.inventario_gestores_hl3_consultas_service import InventarioHL3Service
from src.services.inventario_gestores_hl4_consultas_service import InventarioHL4Service
from src.services.inventario_gestores_hl5_consultas_service import InventarioHL5Service
from src.services.inv_tx_discrepancy_service import InvTxDiscrepancyService
from src.models.inventario_model import InventarioModel
from src.controller.actualizacion_atributos_maximo import Contenedor, cargar_reporte_y_actualizar_atributos


logger = logging.getLogger(__name__)

HISTORICO_DIR = Path('historico_output')
OUTPUT_DIR = Path('output')
FECHA_FORMATO = "%Y%m%d"

warnings.simplefilter(action='ignore', category=FutureWarning)


def validar_ruta_guardado(path, nombre_archivo):
    """Valida que la ruta de guardado exista."""
    try:
        # Crea el directorio si no existe
        os.makedirs(path, exist_ok=True)
        archivo_guardado = os.path.join(path, nombre_archivo)
        logger.info(
            "Ruta de guardado validada y creada (si no existía): %s", archivo_guardado)
        return archivo_guardado
    except Exception as e:
        logger.error("Error al validar o crear la ruta de guardado: %s", e)
        raise


def limpiar_dataframe(data):
    """
        Limpia un DataFrame reemplazando valores problemáticos como 'NaN', 'nan', None,
        y cadenas vacías por un valor estándar (cadenas vacías).
    """
    try:
        df = pd.DataFrame(data)
        df = df.replace(['NaN', 'nan', None], '').fillna('').applymap(
            lambda x: x.strip() if isinstance(x, str) else x
        )
        # Convertir la cabecera a mayúsculas
        df.columns = df.columns.str.upper()
        logger.info(
            "DataFrame limpiado con éxito. Filas procesadas: %d", len(df))
        return df
    except Exception as e:
        logger.error("Error al limpiar el DataFrame: %s", e)
        raise


def obtener_fecha_desde_nombre(nombre_archivo):
    """Extrae la fecha desde el nombre del archivo, mientras este 
    incluya el formato de fecha YYYYMMDD."""
    try:
        # Buscar un patrón de fecha en el nombre del archivo
        match = re.search(r"\d{8}", nombre_archivo)
        if match:
            return datetime.strptime(match.group(), FECHA_FORMATO)
        # Si no hay coincidencia, se lanza un error
        raise ValueError("No se encontró un patrón de fecha válido.")
    except ValueError as e:
        raise RuntimeError(f"No se pudo extraer una fecha válida del archivo: {nombre_archivo}") from e


def generar_nombre_reporte(capa):
    """
    Genera nombre para el reporte basado en la fecha de cargue.
    """
    fecha = datetime.now().strftime(FECHA_FORMATO)
    return f"Análisis_integridad_datos_inventario_{capa}(TX)_{fecha}.xlsx"


def mover_reporte_a_historico(ruta_reporte_actual, capa):
    """
    Mueve el reporte actual a la carpeta 'historico', asegurando que solo quede el
    reporte más reciente.
    """
    try:
        # Asegurarse de que el directorio histórico exista
        if not os.path.exists(HISTORICO_DIR):
            os.makedirs(HISTORICO_DIR)
            logger.info("Directorio /historico_output creado.")

        # Eliminar el archivo histórico antiguo si existe
        for archivo in os.listdir(HISTORICO_DIR):
            if capa in archivo:
                ruta_archivo_historico = os.path.join(HISTORICO_DIR, archivo)
                if os.path.isfile(ruta_archivo_historico):
                    try:
                        os.remove(ruta_archivo_historico)
                        logger.info("Archivo antiguo eliminado: %s",
                                    ruta_archivo_historico)
                    except PermissionError as e:
                        logger.error(
                            "No se pudo eliminar el archivo histórico antiguo. Está en uso: %s",
                            ruta_archivo_historico
                        )
                        raise e

        # Generar el nombre para el nuevo archivo histórico
        nuevo_reporte_historico = os.path.join(
            HISTORICO_DIR, generar_nombre_reporte(capa))

        # Mover el reporte actual a la carpeta histórico
        shutil.move(ruta_reporte_actual, nuevo_reporte_historico)
        logger.info("Reporte movido a /historico_output: %s",
                    nuevo_reporte_historico)

        return nuevo_reporte_historico
    except Exception as e:
        logger.error("Error al mover el reporte a histórico: %s", str(e))
        raise


def obtener_reporte_anterior(capa):
    """Obtiene el archivo de reporte más reciente en el directorio HISTORICO_DIR."""
    try:
        # Recorre el directorio HISTORICO_DIR, busca archivos con extensión '.xlsx',
        # y devuelve el primero en la lista.
        archivos = [os.path.join(HISTORICO_DIR, f) for f in os.listdir(
            HISTORICO_DIR) if f.endswith('.xlsx') and capa in f]
        return archivos[0] if archivos else None
    except Exception as e:
        raise RuntimeError(f"Error al obtener el reporte anterior: {e}") from e


def crear_hoja_indice(workbook, descripciones, consultas, data_frames, conteos, descripciones_excluidas):
    """Crea y diseña la hoja índice del archivo Excel."""
    try:

        if descripciones_excluidas:
            descripciones = {
                clave: desc for clave, desc in descripciones.items()
                if desc not in descripciones_excluidas
            }


        # Crear una nueva hoja llamada "Índice"
        hoja_indice = workbook.create_sheet(title="Índice")
        hoja_indice.append(
            ["El libro excel contiene las siguientes hojas"])
        hoja_indice.append(["Descripción", "Hoja Relacionada", "Cantidad"])

        # Aplicar diseño al encabezado de la hoja índice
        for col in range(1, 4):
            celda = hoja_indice.cell(row=2, column=col)
            celda.font = Font(bold=True, color="FFFFFF")
            celda.alignment = Alignment(
                horizontal="center", vertical="center")
            celda.fill = PatternFill(
                start_color="4F81BD", end_color="4F81BD", fill_type="solid")

        # Rellenar la hoja índice e itera sobre las descripciones y nombres de las consultas,
        # comenzando desde la fila 3.
        for idx, (clave, descripcion) in enumerate(descripciones.items(), start=3):
            hoja_indice.cell(row=idx, column=1, value=descripcion)
            hoja_indice.cell(
                row=idx, column=2,
                value=f"[{clave}]" if clave in data_frames else "No tiene hoja relacionada"
            )
            hoja_indice.cell(row=idx, column=3, value=conteos.get(clave, 0))


            # Ajusta la alineación y el color de fondo azul claro en las celdas de
            # la fila `idx` y columnas 1 y 2 de hoja_indice.
            for col in range(1, 3):
                celda = hoja_indice.cell(row=idx, column=col)
                celda.alignment = Alignment(
                    horizontal="left", vertical="center")

        # Ajusta el ancho de las columnas 1 y 2 en hoja_indice según la longitud
        # máxima del contenido de las celdas.
        for col in range(1, 3):
            max_length = 0
            for row in hoja_indice.iter_rows(min_row=2, max_row=hoja_indice.max_row, min_col=col, max_col=col):
                for cell in row:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(cell.value)
                    except Exception:
                        pass
            adjusted_width = (max_length + 2)
            hoja_indice.column_dimensions[hoja_indice.cell(
                row=1, column=col).column_letter].width = adjusted_width
    except Exception as e:
        logger.error("Error al crear la hoja índice: %s", e)
        raise


def agregar_encabezado(hoja, columnas, fila_inicio=1):
    """
    Agrega un encabezado con formato a una hoja de Excel.
    """
    for col_idx, col_name in enumerate(columnas, start=1):
        celda = hoja.cell(row=fila_inicio, column=col_idx, value=col_name)
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(start_color="4F81BD",
                                 end_color="4F81BD", fill_type="solid")
        celda.alignment = Alignment(horizontal="center")


def agregar_encabezado_comple(titulo, hoja, columnas, fila_inicio):
    """
    Agrega un encabezado con formato a una hoja de Excel.
    Combina las celdas de la fila del título y aplica formato correctamente.
    """

    # **Paso 1: Definir el rango de combinación**
    columnas_lista = list(columnas)
    primera_columna = get_column_letter(1)
    ultima_columna = get_column_letter(len(columnas_lista))
    rango = f"{primera_columna}{fila_inicio}:{ultima_columna}{fila_inicio}"

    # **Paso 2: Combinar celdas antes de asignar el valor**
    hoja.merge_cells(rango)

    # **Paso 3: Asignar el título y aplicar formato**
    hoja[f"{primera_columna}{fila_inicio}"].value = titulo

    cell = hoja[f"{primera_columna}{fila_inicio}"]
    cell.font = Font(size=12, bold=True)
    cell.alignment = Alignment(horizontal="center", vertical="center")

    # **Paso 4: Avanzar la fila para los encabezados**
    fila_inicio += 1

    # **Paso 5: Agregar la fila de encabezados normal**
    agregar_encabezado(hoja, columnas, fila_inicio)

    return fila_inicio + 1  # Retorna la siguiente fila disponible


def llenar_datos(hoja, data, fila_inicio=2):
    """
    Llena los datos de un DataFrame en una hoja de Excel a partir de una fila específica.
    """
    for row_idx, row in enumerate(data.values.tolist(), start=fila_inicio):
        for col_idx, value in enumerate(row, start=1):
            hoja.cell(row=row_idx, column=col_idx, value=value)


def ajustar_ancho_columnas(hoja):
    """
    Ajusta el ancho de las columnas en la hoja de Excel según la longitud máxima del contenido.
    """
    for col in hoja.columns:
        max_length = 0
        for cell in col:
            # Si la celda está fusionada, usa la celda principal
            if isinstance(cell, openpyxl.cell.MergedCell):
                continue  # Ignorar celdas fusionadas en este ciclo
            max_length = max(max_length, len(
                str(cell.value)) if cell.value else 0)

        # Ajusta el ancho de la columna según el máximo de longitud
        if col:  # Verifica que la columna no esté vacía
            hoja.column_dimensions[get_column_letter(
                col[0].column)].width = max_length + 2


def crear_hoja_con_datos(list_hoja, diferencia_dias, workbook, nombre_hoja, df, df_adicional=None, clave_h=None, clave_n=None):
    """
    Crea una hoja en el archivo Excel con los datos de uno o dos DataFrames y aplica un diseño estándar.
    Si el nombre de la hoja es `NombreNoIp_Huawei`, combina ambos DataFrames en una sola hoja.
    """
    try:
        # Crear la hoja en el libro de trabajo
        hoja = workbook.create_sheet(title=nombre_hoja)

        descripciones_head = {
            "NE_NAME": "GESTOR HUAWEI",
            "SITE_NAME": "GESTOR NOKIA"
        }

        # **Paso 4: Procesar el DataFrame adicional si aplica**
        if nombre_hoja in list_hoja and df_adicional is None and diferencia_dias is not None:

            df.columns = df.iloc[0]  # Asigna la segunda fila como encabezado
            df = df[1:]  # Elimina la fila original de encabezado
            df.reset_index(drop=True, inplace=True) 
            # Verificar si existe la columna "Días Sin Corregir"
            if "Días Sin Corregir" in df.columns:
                # Encuentra la primera aparición de "Días Sin Corregir"
                idx = df.columns.get_loc("Días Sin Corregir")
                
                # Elimina todas las columnas después de la primera aparición
                df = df.iloc[:, :idx + 1]
                df["Días Sin Corregir"] = df["Días Sin Corregir"].fillna(0).astype(float) + diferencia_dias
            else:
                # Si no existe, renombra la última columna
                df.rename(columns={df.columns[-1]: "Días Sin Corregir"}, inplace=True)

            # **Paso 1: Agregar el título principal en la primera fila**
            agregar_encabezado_comple(
                "INVENTARIO MAXIMO", hoja, df.columns, fila_inicio=1)

            # **Paso 3: Agregar datos del primer DataFrame**
            llenar_datos(hoja, df, fila_inicio=3)

        elif nombre_hoja in list_hoja and df_adicional is not None:
            # **Paso 1: Agregar el título principal en la primera fila**
            if isinstance(df, tuple):
                    df = df[0]  # Ahora df es un DataFrame y puedes acceder a df.columns.

            agregar_encabezado_comple(
                "INVENTARIO MAXIMO", hoja, df.columns, fila_inicio=1)

            # **Paso 3: Agregar datos del primer DataFrame**
            llenar_datos(hoja, df, fila_inicio=3)

            if not df_adicional.empty:  # ⚠️ Solo si df_adicional tiene registros
                total_filas = len(df) + len(df_adicional) + 5
                if total_filas > 1048576:
                    logger.error(
                        f"La hoja '{nombre_hoja}' excede el límite de filas de Excel ({total_filas} filas)")
                    raise ValueError("Exceso de filas en hoja Excel.")

                start_row = len(df) + 4
                clave_df = "NE_NAME" if "NE_NAME" in df_adicional.columns else "SITE_NAME"

                fila_inicio_nueva = agregar_encabezado_comple(
                    descripciones_head[clave_df], hoja, df_adicional.columns, start_row)

                llenar_datos(hoja, df_adicional, fila_inicio_nueva)
        else:
            agregar_encabezado(hoja, df.columns)

            llenar_datos(hoja, df)

        # Ajustar el ancho de las columnas
        ajustar_ancho_columnas(hoja)

    except Exception as e:
        logger.error("Error al crear la hoja '%s': %s", nombre_hoja, e)
        raise


def limpiar_columna_dias_sin_corregir(hoja, columna_dias):
    """
    Limpia las celdas de la columna "Días Sin Corregir" solo después de la fila vacía
    y colorea la fila inmediatamente posterior a la fila vacía.
    """
    fila_encontrada = False
    fila_a_colorear = None

    for fila_idx, fila in enumerate(hoja.iter_rows(min_row=2, max_row=hoja.max_row), start=2):  # Desde la fila 2 (datos)
        # Identificar la primera fila vacía antes de "Días Sin Corregir"
        if not fila_encontrada and all(
            cell.value is None or str(cell.value).strip() == ""
            for cell in fila[:columna_dias - 1]  # Celdas antes de "Días Sin Corregir"
        ):
            fila_encontrada = True  # Marca la fila vacía como encontrada
            fila_a_colorear = fila_idx + 1  # Identifica la fila siguiente para colorear

            
            # Limpiar la celda de la columna "Días Sin Corregir" en la fila vacía
            celda_dias_vacia = fila[columna_dias - 1]
            celda_dias_vacia.value = None
            celda_dias_vacia.fill = PatternFill()  # Quitar el color
            
            continue  # Pasar a la siguiente iteración

        # Si ya se encontró la fila vacía, limpiar las celdas en la columna "Días Sin Corregir"
        if fila_encontrada:
            celda_dias = fila[columna_dias - 1]
            celda_dias.value = None
            celda_dias.fill = PatternFill()  # Quitar el color de la celda

            # Colorear la fila siguiente a la vacía
            if fila_idx == fila_a_colorear:
                for celda in fila:
                    if celda.value is not None and str(celda.value).strip() != "":
                        celda.font = Font(bold=True, color="FFFFFF")
                        celda.fill = PatternFill(start_color="4F81BD",
                                                 end_color="4F81BD", fill_type="solid")
                        celda.alignment = Alignment(horizontal="center")  # Centrar contenido
                # Continuar limpiando las filas después de colorear
                continue
 
            
def aplicar_colores_por_dias(ruta_excel, columna_dias="Días Sin Corregir"):
    """
    Aplica colores a las celdas en una columna de Excel dependiendo de
    la cantidad de días transcurrido sin corregir:
    - Verde: menor a 8 días.
    - Amarillo: mayor o igual a 8 y menor que 15 días.
    - Naranja: mayor a 15 y menor o igual a 30 días.
    - Rojo: mayor a 30 días.
    """
    try:
        list_sheet_name_modi = ["NombreNoIp_Huawei", "IpNoNombre_Huawei", "NombreNoIp_Nokia", "IpNoNombre_Nokia"]
        indice_columna = 0
        # Abrir el archivo de Excel
        wb = openpyxl.load_workbook(ruta_excel)

        # Itera por todas las hojas
        for hoja in wb.sheetnames:
            if hoja not in wb.sheetnames:
                logger.warning("La hoja %s no existe en el archivo.", hoja)
                continue

            ws = wb[hoja]

            # Buscar el índice de la columna "Días Sin Corregir" en cada hoja
            try:
                if hoja in list_sheet_name_modi:
                    encabezados = [cell.value for cell in ws[2]]  # Cambia ws[1] a ws[2]
                    
                    # La última columna correspondiente a "Días Sin Corregir"
                    if columna_dias in encabezados:
                        indice_columna = encabezados.index(columna_dias) + 1  # Encuentra su posición
                else:
                    # Primera fila
                    encabezados = [cell.value for cell in ws[1]]
                    # la ultima columna correspondiente a "Días Sin Corregir"
                    indice_columna = encabezados.index(columna_dias) + 1
            except ValueError:
                # Si no se encuentra la columna, pasar a la siguiente hoja
                logger.error(
                    "La columna '%s' no se encontró en la hoja '%s'.", columna_dias, hoja)
                continue

            # Definir colores de alerta
            colores = {
                "verde": PatternFill(start_color="B5E8B5", end_color="B5E8B5", fill_type="solid"),
                "amarillo": PatternFill(start_color="FFF36D", end_color="FFF36D", fill_type="solid"),
                "naranja": PatternFill(start_color="FFC75E", end_color="FFC75E", fill_type="solid"),
                "rojo": PatternFill(start_color="FF8888", end_color="FF8888", fill_type="solid"),
            }

            # Aplicar color de alerta segun el rango de días que un elemento
            # HL5 ha permanecido sin corregir
            for fila in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=indice_columna, max_col=indice_columna):
                for celda in fila:
                    if celda.value is not None:
                        # Si el valor no es un número, intenta convertirlo
                        if not isinstance(celda.value, int):
                            try:
                                celda.value = int(float(celda.value))  # Convertir a entero, incluso si es string o float
                            except ValueError:
                                print(f"Advertencia: No se pudo convertir el valor '{celda.value}' a número en la celda {celda.coordinate}")
                                continue  # Saltar esta celda y evitar errores
                            
                        if celda.value < 8:
                            celda.fill = colores["verde"]
                        elif celda.value >= 8 and celda.value <= 15:
                            celda.fill = colores["amarillo"]
                        elif celda.value > 15 and celda.value <= 30:
                            celda.fill = colores["naranja"]
                        elif celda.value > 30:
                            celda.fill = colores["rojo"]

            if hoja in list_sheet_name_modi:
                hoja = wb[hoja]
                limpiar_columna_dias_sin_corregir(hoja, indice_columna)

        # Guardar cambios en el archivo
        wb.save(ruta_excel)
        wb.close()
        logger.info("Colores aplicados correctamente en '%s'.", ruta_excel)
    except Exception as e:
        logger.error(
            "Error inesperado durante la ejecución y aplicación de los colores: %s", e)


def obtener_cantidad_reg_por_hoja(df):
    """
    Cuenta los registros válidos antes de una fila completamente vacía 
    o antes de la siguiente cabecera en el DataFrame.
    """
    registros_validos = 0
    if df is not None and not df.empty:
        valor = str(df.columns[0]).strip()
        if valor == "INVENTARIO MAXIMO":
            df_copia = df.copy()
            df_copia.columns = df_copia.iloc[1]       # Segunda fila como encabezado
            df_copia = df_copia.iloc[2:].reset_index(drop=True)  
            for i, row in df_copia.iterrows():
                registros_validos += 1
                # Si la fila está completamente vacía o contiene la palabra clave de una cabecera
                if row.isnull().all() or 'GESTOR HUAWEI' in row.values or 'GESTOR NOKIA' in row.values:
                    registros_validos = registros_validos - 1
                    break  # Termina el conteo
        else:
            # Iterar fila por fila
            for i, row in df.iterrows():
                registros_validos += 1
                # Si la fila está completamente vacía o contiene la palabra clave de una cabecera
                if row.isnull().all() or 'GESTOR HUAWEI' in row.values or 'GESTOR NOKIA' in row.values:
                    registros_validos = registros_validos - 1
                    break  # Termina el conteo
    
    return registros_validos

def obtener_fecha_inconsistencia(sheet_name_validas, capa):
    try:
        fechas_discrepancias = {}
        with session as db:
            if sheet_name_validas:
                for key in sheet_name_validas:
                    fechas_discrepancias[key] = InvTxDiscrepancyService.obtener_fecha_discrepancia(db, key, capa)
        return fechas_discrepancias
    except SQLAlchemyError as db_error:
        logger.error("Error en la conexión a la base de datos: %s", db_error)
        return None
    except Exception as e:
        logger.error(
            "Se produjo un error inesperado al guardar el archivo Excel: %s", e)
        return None
    return
    

def comparar_reportes_excel(ruta_nuevo, ruta_antiguo, capa, clave_h, clave_n, list_hojas_comple, descripcion_sheetname, dict_fecha_inconsistencia):
    """
    Compara dos reportes de Excel hoja por hoja, omitiendo la primera hoja
    y generando un nuevo archivo Excel con resultados.
    """
    # Hojas excluidas en el nuevo reporte
    hojas_excluidas = ["MaximoNokia", "MaximoHuawei", "No tiene hoja relacionada"]
    try:
        # Cargar un archivo Excel como objeto ExcelFile y cargarlos en un contenedor
        reporte_nuevo = pd.ExcelFile(ruta_nuevo)
        reporte_antiguo = pd.ExcelFile(ruta_antiguo)

        hoja_antigua = reporte_antiguo.parse(0, skiprows=1)

        # Asegurar que las columnas necesarias existen
        columnas_requeridas = ["Descripción", "Hoja Relacionada", "Cantidad"]
        if not all(col in hoja_antigua.columns for col in columnas_requeridas):
            raise ValueError(f"Las columnas requeridas no están presentes: {columnas_requeridas}")

        # Filtrar las filas donde "Hoja Relacionada" es "No tiene hoja relacionada"
        filtro = hoja_antigua["Hoja Relacionada"] == "No tiene hoja relacionada"

        # Extraer las descripciones de las filas filtradas
        descripciones_excluidas = hoja_antigua.loc[filtro, "Descripción"].tolist()

        try:
            # Extraer fechas del reporte nuevo y antiguo
            fecha_nuevo = obtener_fecha_desde_nombre(ruta_nuevo)
            fecha_antiguo = obtener_fecha_desde_nombre(ruta_antiguo)
            # Calcular la diferencia de días transcurridos entre el reporte antiguo y nuevo
            diferencia_dias = (fecha_nuevo - fecha_antiguo).days

            # Diccionario para almacenar resultados
            resultados_comparacion = {}
            conteos = {}

            
            # Unión de hojas entre antiguo y nuevo, excluyendo las no deseadas
            hojas_comparar = sorted(set(
                hoja for hoja in reporte_antiguo.sheet_names[1:] + reporte_nuevo.sheet_names[1:]
                if hoja not in hojas_excluidas
            ))

            for hoja in hojas_comparar:
                df_antiguo = pd.DataFrame()
                df_nuevo = pd.DataFrame()

                if hoja in reporte_antiguo.sheet_names:
                    df_antiguo = reporte_antiguo.parse(sheet_name=hoja)
                # Validar que la hoja se encuentre en el nuevo reporte
                if hoja in reporte_nuevo.sheet_names:
                    try:
                        # Cargar hojas de ambos reportes en su correspondiente Dataframe
                        df_nuevo = reporte_nuevo.parse(sheet_name=hoja)

                        # Si la hoja no existe en el antiguo → son todos nuevos
                        if df_antiguo.empty:
                            df_nuevo["Días Sin Corregir"] = 0
                            resultados_comparacion[hoja] = df_nuevo
                            conteos[hoja] = len(df_nuevo)
                            continue

                        # Identificar columnas clave y realizar una intersección
                        columnas_clave = df_antiguo.columns.intersection(
                            df_nuevo.columns)

                        # Mediante las columnas_claves en común hará una union de los elementos HL5
                        # que aún permanecen en ambos reportes
                        df_persistentes = df_antiguo.merge(
                            df_nuevo, on=list(columnas_clave), how="inner"
                        )

                        # Si "Días Sin Corregir" está en df_antiguo: reindexa, asigna 0 y suma diferencia_dias.
                        # Si no está: crea la columna y asigna diferencia_dias.
                        if "Días Sin Corregir" in df_antiguo.columns:
                            df_persistentes["Días Sin Corregir"] = (
                                df_antiguo.set_index(list(columnas_clave))[
                                    "Días Sin Corregir"]
                                .reindex(df_persistentes.set_index(list(columnas_clave)).index)
                                .fillna(0)
                                + diferencia_dias
                            ).reset_index(drop=True)
                        else:
                            df_persistentes["Días Sin Corregir"] = diferencia_dias

                        # Realiza un merge entre df_nuevo y df_antiguo, manteniendo
                        # solo los elementos nuevos (left_only).
                        nuevos = df_nuevo.merge(
                            df_antiguo, on=list(columnas_clave), how="left", indicator=True
                        ).query('_merge == "left_only"').drop(columns=["_merge"])
                        # Luego, asigna 0 a la columna "Días Sin Corregir" para los elementos nuevos.
                        nuevos["Días Sin Corregir"] = 0

                        # Combina df_persistentes y nuevos, concatenándolos y reiniciando el índice.
                        df_resultado = pd.concat(
                            [df_persistentes, nuevos], ignore_index=True)

                        # Asigna df_resultado al diccionario resultados_comparacion con
                        # la clave de la hoja actual.
                        resultados_comparacion[hoja] = df_resultado

                        # Calcula los registros válidos en cada DataFrame
                        cantidad_persistentes = obtener_cantidad_reg_por_hoja(df_persistentes)
                        cantidad_nuevos = obtener_cantidad_reg_por_hoja(nuevos)

                        # Almacena las cantidades en el diccionario
                        conteos[hoja] = cantidad_persistentes + cantidad_nuevos

                    except ValueError as e:
                        print(f"Error al procesar la hoja '{hoja}': {e}")
                        continue

            # Valida la ruta de salida y genera el nombre del reporte antes de guardarlo
            # en la ruta correspondiente.
            ruta_salida = validar_ruta_guardado(
                OUTPUT_DIR, generar_nombre_reporte(capa))
            
            # Esperar si el archivo está en uso por otro proceso
            for _ in range(3):
                try:
                    with open(ruta_salida, "a"):
                        break
                except PermissionError:
                    logger.error("Archivo en uso. Esperando...")
                    time.sleep(1)

            with pd.ExcelWriter(ruta_salida, engine='openpyxl') as writer:
                # Validar: filtrar solo aquellas descripciones cuya clave se encuentre en los resultados (hojas procesadas)
                # Crear lista ordenada por descripcion_sheetname
                descripciones_validas = {
                    clave: descripcion_sheetname[clave]
                    for clave in descripcion_sheetname
                    if clave in resultados_comparacion
                }
                # Revisar...
                crear_hoja_indice(writer.book, 
                                  descripciones_validas,
                                resultados_comparacion, 
                                resultados_comparacion, 
                                conteos, 
                                descripciones_excluidas)
                # Itera sobre los elementos de resultados_comparacion y crea una hoja
                #  con los datos de cada hoja y su respectivo DataFrame en el archivo Excel
                for hoja in descripciones_validas:
                    df_resultado = resultados_comparacion[hoja]
                    crear_hoja_con_datos(list_hojas_comple, diferencia_dias, writer.book, hoja, df_resultado, None, clave_h, clave_n)

            # Aplicar colores según la cantidad de días sin corregir en la columna "Días Sin Corregir"
            aplicar_colores_por_dias(
                ruta_salida, columna_dias="Días Sin Corregir")
            
            sheet_name_validas = [clave for clave in descripcion_sheetname if clave in resultados_comparacion]

            fecha_capa = obtener_fecha_inconsistencia(sheet_name_validas, capa)
            dict_fecha_inconsistencia[capa] = fecha_capa if fecha_capa is not None else {}
            return dict_fecha_inconsistencia

        finally:
            # cerrar los archivos de Excel
            reporte_nuevo.close()
            reporte_antiguo.close()
    except Exception as e:
        raise RuntimeError(f"Error al comparar reportes: {e}") from e


def export_analisis_integridad_datos_excel(consulta_general, descripciones, consul_comple, capa, clave_h, clave_n):
    """
        Exporta los datos relacionados con la integridad y consistencia de inventarios
        (como elementos que coinciden en nombre pero no en IP, entre otros) a un archivo
        Excel.

        Los datos se obtienen mediante consultas a la base de datos y se agrupan en hojas
        separadas dentro del archivo Excel.
    """
    try:
        with session as db:
            # Almacenar los DataFrames y contar registros
            data_frames = {}
            conteos = {}
            consultas = {}
            list_hoja = []

            for nombre, elementos in consulta_general.items():
                if elementos:
                    # Ejecutar la consulta y obtener el resultado
                    resultado = elementos(db)
                    consultas[nombre] = resultado

            # Procesa las consultas, creando DataFrames para los elementos encontrados y
            # registrando su conteo
            for nombre, elementos in consultas.items():
                if elementos:
                    # Procesar elementos complementarios si corresponde
                    if nombre in consul_comple:

                        obtener_coincidencias = consul_comple[nombre]
                        coincidencias = obtener_coincidencias(db, elementos)

                        data_principal = [elem.to_dict() for elem in elementos]
                        data_complementaria = [
                            elem.to_dict() for elem in coincidencias] if coincidencias else []

                         # Limpiar y crear DataFrames
                        if data_complementaria: 
                            df_principal = limpiar_dataframe(data_principal)
                            df_complementaria = limpiar_dataframe(
                                data_complementaria)
                            # Agregar los DataFrames a la lista de datos
                            data_frames[nombre] = (df_principal, df_complementaria)
                            list_hoja.append(nombre)
                        else:
                            data_frames[nombre] = limpiar_dataframe(data_principal)
                        
                        conteos[nombre] = len(elementos)
                    else:
                        # Si no hay coincidencias complementarias
                        data_principal = [elem.to_dict() for elem in elementos]
                        data_frames[nombre] = limpiar_dataframe(data_principal)
                        conteos[nombre] = len(elementos)
                else:
                    conteos[nombre] = 0

            # Iniciarlizar la ruta en None
            ruta_guardado = None

            if data_frames:
                # Validar la ruta de guardado para el archivo Excel
                ruta_guardado = validar_ruta_guardado(
                    OUTPUT_DIR, generar_nombre_reporte(capa))
                workbook = Workbook()

                # Eliminar la hoja predeterminada si existe
                hoja_predeterminada = workbook.active
                if hoja_predeterminada.title == "Sheet":
                    workbook.remove(hoja_predeterminada)
                # Crear hoja índice
                crear_hoja_indice(workbook, descripciones,
                                  consultas, data_frames, conteos, None)

                # Crear hojas con datos
                for hoja, df_resultado in data_frames.items():
                    if isinstance(df_resultado, tuple):
                        if hoja in consul_comple:
                            # Pasar ambos DataFrames para combinarlos en la misma hoja
                            df_principal, df_adicional = df_resultado
                            crear_hoja_con_datos(list_hoja, None, workbook, hoja, df_principal, df_adicional, clave_h, clave_n)
                    else:
                        # Hoja regular con un solo DataFrame
                        crear_hoja_con_datos(list_hoja, None, workbook, hoja, df_resultado, None, clave_h, clave_n)

                # Guardar el archivo
                workbook.save(ruta_guardado)
                logger.info("Archivo guardado en %s", ruta_guardado)

            return conteos, ruta_guardado, list_hoja
    except SQLAlchemyError as db_error:
        logger.error("Error en la conexión a la base de datos: %s", db_error)
        return None
    except FileNotFoundError as fnf_error:
        logger.error("Error: Ruta no encontrada - %s", fnf_error)
        return None
    except PermissionError as perm_error:
        logger.error(
            "Error de permisos: No se puede escribir en la ruta - %s", perm_error)
        return None
    except Exception as e:
        logger.error(
            "Se produjo un error inesperado al guardar el archivo Excel: %s", e)
        return None
    return None


def generar_reporte_y_enviar_correo(consultas, descripcion, consul_comple, capa, clave_h, clave_n):
    """
    Genera un archivo Excel con los datos de integridad y envía un correo con el archivo adjunto.

    1. Verifica si los archivos Excel necesarios se han migrado a la bd correctamente.
    2. Si la migración es exitosa:
       a. Genera un nuevo archivo Excel con los análisis de integridad de datos.
       b. Carga el reporte y actualiza los atributos en el sistema.
       c. Valida la existencia del archivo generado.
       d. Envía el archivo Excel por correo electrónico.
       e. Mueve el archivo a una ubicación histórica.
    """
    try:
        # Generar el acrhivo
        conteos, ruta_reporte_nuevo, list_hojas_comple = export_analisis_integridad_datos_excel(
            consultas, descripcion, consul_comple, capa, clave_h, clave_n)
        logger.info("Archivo Excel generado en: %s", ruta_reporte_nuevo)

        # Valida que la ruta exista, si no existe se detiene
        if not ruta_reporte_nuevo or not os.path.exists(ruta_reporte_nuevo):
            logger.error("No se encontró el archivo generado.")
            return

        # Cargar el nuevo reporte y actualizar los atributos en el sistema
        # cargar_reporte_y_actualizar_atributos(ruta_reporte_nuevo)
         # Mover el reporte generado a una ubicación histórica
        mover_reporte_a_historico(ruta_reporte_nuevo, capa)
        return conteos
    except Exception as e:
        logger.error("Error en la generación y envío del reporte: %s", e)
        return None


def determinar_capa(reporte_discrepancias):
    """Determina el valor de 'capa' según el nombre del archivo."""
    try:
        nombre_archivo = os.path.basename(reporte_discrepancias)
        if "HL3" in nombre_archivo:
            return "HL3"
        elif "HL4" in nombre_archivo:
            return "HL4"
        else:
            return "HL5"
    except Exception as e:
        logger.error("Error al determinar la capa: %s", e)
        return "HL5"
    

def cargar_dataframe(sheet_name, excel_file, hojas_especiales=None):
    """
    Carga un DataFrame desde una hoja Excel:
    - Para hojas especiales: trunca en la primera fila que contiene mayoría de NaNs.
    - Para hojas normales: carga todo con encabezado.
    """
    try:
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        valor = str(df.columns[0]).strip()

        if hojas_especiales and sheet_name in hojas_especiales and valor == "INVENTARIO MAXIMO":
            print(f"[INFO] Hoja '{sheet_name}' contiene encabezado 'INVENTARIO MAXIMO', se omitirá la primera fila.")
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
                    logger.info(f"[INFO] Fila con mayoría de vacíos detectada en índice {idx}, truncando.")
                    df = df.iloc[:idx]
                    break
        else:
            df = pd.read_excel(excel_file, sheet_name=sheet_name, header=0)
        return df
    except Exception as e:
        logger.error("Error al cargar DataFrame de hoja %s: %s", sheet_name, e)
        raise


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
        logger.error("Error al obtener mapping para la hoja %s: %s", sheet_name, e)
        raise


def actualizar_registros_inactivos(sheets_keys):
    """
    Para cada hoja, consulta la BD y actualiza a inactivos los registros cuya combinación
    (cinum, dir_ip) no esté en el conjunto correspondiente de esa hoja.
    """
    try:
        for sheet_name, keys_set in sheets_keys.items():
            registros_bd = (
                session.query(InvTxDiscrepancy)
                .filter(InvTxDiscrepancy.is_active == True,
                        InvTxDiscrepancy.type_discrepancy == sheet_name)
                .all()
            )
            actualizar_list = []
            for registro in registros_bd:
                key_bd = (registro.cinum, registro.dir_ip)
                if key_bd not in keys_set:
                    actualizar_list.append({'rowid': registro.rowid, 
                                            'is_active': False,})

            if actualizar_list:
                session.bulk_update_mappings(InvTxDiscrepancy, actualizar_list)
                session.commit()
            else:
                logger.info("No se encontraron registros para actualizar a inactivos en la hoja %s.", sheet_name)
    except Exception as e:
        logger.error("Error al actualizar registros inactivos: %s", e)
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
        # Obtener capa HL*
        capa = determinar_capa(reporte_discrepancias)

        # Cargar el libro de Excel
        with pd.ExcelFile(reporte_discrepancias) as excel_file:
            total_registros = 0  # Para llevar el conteo total de registros migrados
            registros_list = []  # Lista donde se acumularán todos los registros a insertar
            mapping = {}
            sheets_keys = defaultdict(set)  # Para cada sheet_name, un set de (cinum, dir_ip)ir_ip) del reporte
            hojas_especiales = [
                "IpNoNombre_Huawei", "IpNoNombre_Nokia", 
                "NombreNoIp_Nokia", "NombreNoIp_Huawei",
                "NoContieneClaveH_Huawei",  "NoContieneClaveN_Nokia",
                "IpInvalidas_Nokia", "IpInvalidas_Huawei"
                ]

            # Omitir la primera hoja (índice 0)
            hojas_a_procesar = excel_file.sheet_names[1:]
            logger.info(f"Se procesarán las siguientes hojas: {hojas_a_procesar}")

            # Recorrer cada hoja del Excel
            for sheet_name in hojas_a_procesar:

                logger.info("Iniciando migración para la hoja: %s", sheet_name)
                df = cargar_dataframe(sheet_name, excel_file, hojas_especiales)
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
                            ),}

                        # Agregar llave para la validación extra (ejemplo: combinación cinum y dir_ip)
                        sheets_keys[sheet_name].add((registro_dict['cinum'], registro_dict['dir_ip']))

                        registros_list.append(registro_dict)
                        total_registros += 1
                    except Exception as e_row:
                        logger.error("Error procesando la fila %d de la hoja %s: %s", index, sheet_name, e_row)
                
                logger.info(f"Se han agregado {len(df)} registros de la hoja {sheet_name}.")

            if registros_list:
                # Inserta de manera masiva todos los registros en la tabla
                session.bulk_insert_mappings(InvTxDiscrepancy, registros_list)
                session.commit()
                logger.info(f"Se han migrado exitosamente {total_registros} registros a la tabla inv_tx_discrepancy.")
            else:
                logger.warning("No se encontraron registros para migrar.")

            # Marcar inactivos los registros que ya no aparecen en el reporte
            actualizar_registros_inactivos(sheets_keys)
    except Exception as e:
        session.rollback()  # Rollback en caso de error para mantener la integridad de la BD
        logger.error("Error al migrar los datos: %s", e)
    finally:
        session.close()


def procesar_y_comparar_reporte(consultas, descripcion, consul_comple, capa, clave_h, clave_n, descripcion_sheetname, dict_fecha_inconsistencia):
    """Compara el reporte actual con el anterior:
        1. Si no existe un reporte anterior, genera y envía uno nuevo.
        2. Si hay un reporte anterior:
            a. Verifica la migración de archivos Excel.
            b. Genera un nuevo reporte de integridad de datos.
            c. Actualiza los atributos en Maximo.
            d. Compara el reporte nuevo con el anterior.
            e. Envía el nuevo reporte por correo.
            f. Mueve el reporte a una ubicación histórica."""
    try:
        conteos = 0
        fecha_discrepancia = {}
        # Obtener el reporte anterior para comparación
        reporte_anterior = obtener_reporte_anterior(capa)
        # Si no hay reporte anterior, se genera y envía un nuevo reporte
        if not reporte_anterior:
            conteos = generar_reporte_y_enviar_correo(
                consultas, descripcion, consul_comple, capa, clave_h, clave_n)
        else:
            logger.info("Se encontró un reporte anterior: %s",
                        reporte_anterior)
            # Se genera un nuevo reporte de análisis
            conteos, ruta_reporte_nuevo, list_hojas_comple = export_analisis_integridad_datos_excel(
                consultas, descripcion, consul_comple, capa, clave_h, clave_n)
            # Cargar el nuevo reporte y actualizar los atributos en el sistema
            cargar_reporte_y_actualizar_atributos(ruta_reporte_nuevo)
            # Comparar el nuevo reporte con el reporte anterior
            fecha_discrepancia = comparar_reportes_excel(
                ruta_reporte_nuevo, reporte_anterior, capa, clave_h, clave_n, list_hojas_comple, descripcion_sheetname, dict_fecha_inconsistencia)
            # Mover el reporte generado a una ubicación histórica
            migrar_reporte_discrepancia_bd(ruta_reporte_nuevo)
            mover_reporte_a_historico(ruta_reporte_nuevo, capa)
    except Exception as e:
        logger.error("Error en el proceso de comparación de reportes: %s", e)

    return conteos, fecha_discrepancia


def ejecutar_capa_hl3_hl4_hl5():
    logger.info("Iniciando el procesamiento de datos.")
    # Realiza la migración de insumos y valida que se haya hecho con éxito
    capa_conteo = {}
    hl_actualizados = {}
    dict_fecha_inconsistencia = {}
    if cargar_archivos_excel_ruta():
        # Definir las capas y las claves correspondientes
        capas = [
            {"clave_h": "H30", "clave_n": "N30", "capa": "HL3",
                "service": InventarioHL3Service},
            {"clave_h": "H40", "clave_n": "N40", "capa": "HL4",
            "service": InventarioHL4Service},
            {"clave_h": "H50", "clave_n": "N50", "capa": "HL5",
            "service": InventarioHL5Service},
        ]

        # Iterar sobre cada capa y realizar la instanciación y las llamadas a los métodos
        for capa in capas:
            inventario = InventarioModel(clave_h=capa["clave_h"], clave_n=capa["clave_n"])
            consultas = inventario.obtener_consultas(capa["service"])
            descripcion = inventario.obtener_descripciones()
            descripcion_sheetname = inventario.obtener_descripciones_sheet_name()
            consul_comple = inventario.obtener_hojas_complemen(capa["service"])
            conteos, fecha_discrepancia = procesar_y_comparar_reporte(
                consultas, descripcion_sheetname, consul_comple, capa["capa"], capa["clave_h"], capa["clave_n"], descripcion_sheetname, dict_fecha_inconsistencia)

            # Almacenar los conteos por capa
            capa_conteo[capa["capa"]] = conteos
            hl_actualizados[capa["capa"]] = {
                "total_modelo": Contenedor.sum_hl_update_modelo,
                "total_fabricante": Contenedor.sum_hl_update_fabricante,
                "total_ip": Contenedor.sum_hl_update_ip,
                "total_nombre_oss": Contenedor.sum_hl_update_nombre_oss
            }
    
        # Enviar el correo con el archivo adjunto
        send_email(HISTORICO_DIR, capa_conteo, fecha_discrepancia, hl_actualizados)

    else:
        logger.error("No se pudieron cargar los archivos Excel. El proceso ha fallado.")
