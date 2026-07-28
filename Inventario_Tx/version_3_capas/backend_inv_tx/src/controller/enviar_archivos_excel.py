from datetime import datetime
from email.mime.application import MIMEApplication
import json
import os
import logging
import smtplib
from email.message import EmailMessage
# Import formataddr for formatting sender and recipient details
from email.utils import formataddr
from jinja2 import Template
from src.services.historico_atributos_service import guardar_atributos_actualizados_en_bd, obtener_totales_por_todas_las_capas
from src.controller.desencriptar_data import consultar_inv_tx_properties
import src.config.config2 as cfg
from src.db.global_config import session
from src.services.inventario_gestores_hl5_consultas_service import InventarioHL5Service
import win32com.client
import pythoncom
import time

logger = logging.getLogger(__name__)


def allowed_file(filename):
    """Valida que la extensión sea correcta."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() == 'xlsx'


def obtener_fecha_min_y_dias_sin_por_capa(claves, fecha_discrepancia, capa):
    fechas = []

    for k in claves:
        capa_info = fecha_discrepancia.get(capa, {}).get(k)
        if capa_info:
            fecha_obj = capa_info.get("fecha_deteccion")
            if isinstance(fecha_obj, datetime):
                fechas.append(fecha_obj.date())
            elif isinstance(fecha_obj, str):
                try:
                    fechas.append(datetime.strptime(fecha_obj, "%Y-%m-%d").date())
                except ValueError:
                    continue

    if fechas:
        try:
            fecha_min = min(fechas)
            fecha_min_str = fecha_min.strftime("%Y-%m-%d")
            dias_sin_corregir = (datetime.today().date() - fecha_min).days
        except Exception:
            fecha_min_str = "-"
            dias_sin_corregir = "-"
    else:
        fecha_min_str = "-"
        dias_sin_corregir = "-"

    return fecha_min_str, dias_sin_corregir


def transformar_tabla_row(raw_rows, fecha_discrepancia, hl_list, table_rows):
    for label, func, claves in raw_rows:
        por_capa = {}
        for capa in hl_list:
            fecha, dias = obtener_fecha_min_y_dias_sin_por_capa(claves, fecha_discrepancia, capa)
            por_capa[capa] = {"fecha": fecha, "dias": dias}
        table_rows.append({"label": label, "func_value": func, "por_capa": por_capa})
    return table_rows


def agregar_fila_total_general(resumen: list):
    total_por_hl = {}
    total_general = 0
    hl_keys = resumen[0]["por_capa"].keys()

    for hl in hl_keys:
        total_por_hl[hl] = sum(fila["por_capa"].get(hl, 0) for fila in resumen)
        total_general += total_por_hl[hl]

    resumen.append({
        "label": "TOTAL GENERAL",
        "por_capa": total_por_hl,
        "total": total_general
    })


def obtener_resumen_totales_por_fuente_y_capa(db, claves_por_capa: dict):
    """
    Retorna resumen por fuente y capa:
    - Inventario Máximo se consulta por capa.
    - Gestores Huawei y Nokia se consultan con claves específicas por capa.
    """

    resultado = []
    hl_list = list(claves_por_capa.keys())  # Las capas se extraen del diccionario

    # --- 1. Inventario Máximo ---
    fila_maximo = {"label": "INVENTARIO MÁXIMO", "por_capa": {}, "total": 0}
    for capa in hl_list:
        valor = InventarioHL5Service.obtener_cantidad_elementos_hl_operating_maximo(db, capa)
        fila_maximo["por_capa"][capa] = valor
        fila_maximo["total"] += valor
    resultado.append(fila_maximo)

    # --- 2. Gestor Huawei ---
    fila_huawei = {"label": "GESTOR HUAWEI", "por_capa": {}, "total": 0}
    for capa, (clave_h, clave_n) in claves_por_capa.items():
        valor = InventarioHL5Service.obtener_cantidad_elementos_hl_gestor_huawei(db, clave_h, clave_n)
        fila_huawei["por_capa"][capa] = valor
        fila_huawei["total"] += valor
    resultado.append(fila_huawei)

    # --- 3. Gestor Nokia ---
    fila_nokia = {"label": "GESTOR NOKIA", "por_capa": {}, "total": 0}
    for capa, (clave_h, clave_n) in claves_por_capa.items():
        valor = InventarioHL5Service.obtener_cantidad_elementos_hl_operating_gestor_nokia(db, clave_h, clave_n)
        fila_nokia["por_capa"][capa] = valor
        fila_nokia["total"] += valor
    resultado.append(fila_nokia)

    return resultado


def convertir_a_xlsb(ruta_entrada):
    """
    Convierte un archivo de Excel (.xlsx) a .xlsb usando Excel de Windows en un hilo separado.

    Args:
        ruta_entrada (str): Ruta absoluta del archivo .xlsx

    Returns:
        str: Ruta del archivo convertido .xlsb o None si falló
    """
    pythoncom.CoInitialize()  # Inicializa COM (por si estás usando threads)
    excel = win32com.client.Dispatch("Excel.Application")  # Usa DispatchEx para crear una instancia independiente
    excel.Visible = False
    excel.DisplayAlerts = False

    ruta_entrada = os.path.abspath(ruta_entrada)
    carpeta, nombre_archivo = os.path.split(ruta_entrada)
    nombre_base, _ = os.path.splitext(nombre_archivo)
    ruta_salida = os.path.join(carpeta, nombre_base + ".xlsb")

    try:
        libro = excel.Workbooks.Open(ruta_entrada)
        libro.SaveAs(ruta_salida, FileFormat=50)
        libro.Close(False)
    except Exception as e:
        print(f"Error al convertir el archivo: {e}")
        ruta_salida = None
    finally:
        excel.Quit()
        del excel
        pythoncom.CoUninitialize()
        time.sleep(1)

    return ruta_salida


def generar_body_html(capa_conteo, fecha_discrepancia, hl_actualizados_nuevos):

    guardar_atributos_actualizados_en_bd(hl_actualizados_nuevos, session)
    session.commit()
    claves_por_capa = {
        "HL5": ("h50", "n50"),
        "HL4": ("h40", "n40"),
        "HL3": ("h30", "n30"),
    }

    # Usar las claves de 'capa_conteo' (por ejemplo, HL3, HL4, HL5) para las columnas de la tabla.
    hl_list = list(capa_conteo.keys())

    hl_actualizados_historico = obtener_totales_por_todas_las_capas(session)
    print(hl_actualizados_historico)
    

    # --- TABLA 1: Desajustes de Datos entre Gestores y Máximo ---
    # Cada fila es una tupla: (etiqueta, función_para_calcular_valor)
    # Esta función recibirá el diccionario de conteos de la capa (HL3, HL4 o HL5).
    body_html = []
    table1_rows = []
    table2_rows = []
    raw1_rows = [
        (
            "Gestores y no Máximo",
            lambda c: c.get("NokiaNoMaximo", 0) + c.get("HuaweiNoMaximo", 0),
            ["NokiaNoMaximo", "HuaweiNoMaximo"]
        ),
        (
            "Nombre=(Maximo&Gestores ) / IP<>Maximo",
            lambda c: c.get("NombreNoIp_Huawei", 0) + c.get("NombreNoIp_Nokia", 0),
            ["NombreNoIp_Huawei", "NombreNoIp_Nokia"]
        ),
        (
            "IP=(Maximo&Gestores ) / Nombre<>(Maximo)",
            lambda c: c.get("IpNoNombre_Huawei", 0) + c.get("IpNoNombre_Nokia", 0),
            ["IpNoNombre_Huawei", "IpNoNombre_Nokia"]
        ),
        (
            "Máximo / No Gestores",
            lambda c: c.get("MaximoNoNokia", 0) + c.get("MaximoNoHuawei", 0),
            ["MaximoNoNokia", "MaximoNoHuawei"]
        ),
    ]

    table1_rows = transformar_tabla_row(raw1_rows, fecha_discrepancia, hl_list, table1_rows)
    # Total al final de la tabla 1 (ejemplo de tu variable total_otros):
    table1_total_label = "Total elementos"
    table1_total_func = lambda c: (
        (c.get("NokiaNoMaximo", 0) + c.get("HuaweiNoMaximo", 0)) +  # gestores_no_maximo
        (c.get("NombreNoIp_Huawei", 0) + c.get("NombreNoIp_Nokia", 0)) +  # nombre_igual
        (c.get("IpNoNombre_Huawei", 0) + c.get("IpNoNombre_Nokia", 0)) +  # ip_igual
        (c.get("MaximoNoHuawei", 0) + c.get("MaximoNoNokia", 0))
    )
    # --- TABLA 2: Elementos en Máximo ---
    raw2_rows = [
        (
            "IP < 192 Huawei",
            lambda c: c.get("IpMenor192_Huawei", 0),
            ["IpMenor192_Huawei", ""]
        ),
        (
            "IP inválida o vacía",
            lambda c: c.get("IpInvalidas_Nokia", 0) + c.get("IpInvalidas_Huawei", 0),
            ["IpInvalidas_Nokia", "IpInvalidas_Huawei"]
        ),
        (
            f"No contiene nomeclatura en CINUM",
            lambda c: c.get(f"NoContieneClaveH_Huawei", 0) + c.get(f"NoContieneClaveN_Nokia", 0),
            ["NoContieneClaveH_Huawei", "NoContieneClaveN_Nokia"]
        ),
        
        (
            "Ubi_fila vacío",
            lambda c: c.get("UbiFilaVacio_Huawei", 0) + c.get("UbiFilaVacio_Nokia", 0),
            ["UbiFilaVacio_Huawei", "UbiFilaVacio_Nokia"]
        ),
        (
            "IP repetidas",
            lambda c: c.get("IpRepetidas_Huawei", 0) + c.get("IpRepetidas_Nokia", 0),
            ["IpRepetidas_Huawei", "IpRepetidas_Nokia"]
        ),
        (
            "CINUM repetidos",
            lambda c: c.get("CinumRepetidos_Huawei", 0) + c.get("CinumRepetidos_Nokia", 0),
            ["CinumRepetidos_Huawei", "CinumRepetidos_Nokia"]
        ),
        (
            "CILOCATION vacio",
            lambda c: c.get("CilocationVacioHuawei", 0) + c.get("CilocationVacioNokia", 0),
            ["CilocationVacioHuawei", "CilocationVacioNokia"]
        ),
        (
            "SINIESTRADOS",
            lambda c: c.get("ElementosSiniestradosHuawei", 0) + c.get("ElementosSiniestradosNokia", 0),
            ["ElementosSiniestradosHuawei", "ElementosSiniestradosNokia"]
        ),
    ]
    table2_rows = transformar_tabla_row(raw2_rows, fecha_discrepancia, hl_list, table2_rows)
    # Total al final de la tabla 2 (ejemplo de tu variable total_maximo):
    table2_total_label = "Total elementos en Máximo"
    table2_total_func = lambda c: (
        (c.get("IpInvalidas_Nokia", 0) + c.get("IpInvalidas_Huawei", 0)) +
        c.get("IpMenor192_Huawei", 0) +
        (c.get(f"NoContieneClaveH_Huawei", 0) + c.get(f"NoContieneClaveN_Nokia", 0)) +
         (c.get("IpRepetidas_Huawei", 0) + c.get("IpRepetidas_Nokia", 0)) +  # ip_repetidas
        (c.get("UbiFilaVacio_Huawei", 0) + c.get("UbiFilaVacio_Nokia", 0)) +  # ubi_fila_vacio
        (c.get("CinumRepetidos_Huawei", 0) + c.get("CinumRepetidos_Huawei_Nokia", 0)) +
        (c.get("CilocationVacioHuawei", 0) + c.get("CilocationVacioNokia", 0)) +
        (c.get("ElementosSiniestradosHuawei", 0) + c.get("ElementosSiniestradosNokia", 0))
    )

    # --- TABLA 3: Elementos corregidos automáticamente en Máximo ---
    # Estos datos vienen de hl_actualizados["HLx"]
    table3_rows = [
        (
            "MODELO",
            lambda c: c.get("total_modelo", 0)
        ),
        (
            "FABRICANTE",
            lambda c: c.get("total_fabricante", 0)
        ),
        (
            "IP",
            lambda c: c.get("total_ip", 0)
        ),
        (
            "NOMBRE OSS",
            lambda c: c.get("total_nombre_oss", 0)
        ),
    ]


    template_with_total = Template("""
        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%; margin: auto; font-size: 14px;">
            <thead>
                <tr style="background-color: #007BFF; color: #FFFFFF; text-align: center;">
                    <th colspan="{{ hl_list|length * 3 + 1 }}" style="padding: 10px; font-size: 16px; text-align: center;">
                        {{ title }}
                    </th>
                </tr>
                <tr style="background-color: #007BFF; color: #FFFFFF; text-align: center;">
                    <th style="padding: 5px;">Descripción</th>
                    {% for hl in hl_list %}
                        <th style="padding: 5px; text-align: center; white-space: nowrap;">{{ hl }}</th>
                        <th style="padding: 5px; text-align: center; white-space: nowrap;">Detección 🗓️</th>
                        <th style="padding: 5px; text-align: center; white-space: nowrap;">Días sin corregir</th>
                    {% endfor %}
                </tr>
            </thead>
            <tbody>
                {% for row in rows %}
                <tr>
                    <td style="padding: 5px; white-space: nowrap;">{{ row.label }}</td>
                    {% for hl in hl_list %}
                        <td style="padding: 5px; text-align: center; white-space: nowrap;">{{ row.func_value(capa_conteo.get(hl, {})) }}</td>
                        <td style="padding: 5px; text-align: center; white-space: nowrap;">{{ row.por_capa[hl].fecha }}</td>
                        <td style="padding: 5px; text-align: center; white-space: nowrap;">{{ row.por_capa[hl].dias }} ⏳</td>
                    {% endfor %}
                </tr>
                {% endfor %}
            </tbody>
            <tfoot>
                <tr style="font-weight: bold; background-color: #D9EDF7;">
                    <td style="padding: 5px;">Total elementos</td>
                    {% for hl in hl_list %}
                        <td style="padding: 5px; text-align: center;">
                            {{ total_func(capa_conteo.get(hl, {})) }}
                        </td>
                        <td></td>
                        <td></td>
                    {% endfor %}
                </tr>
            </tfoot>
        </table>
        <p>&nbsp;</p>
    """)

    
    # --- Plantilla para TABLA 3 (Elementos corregidos) ---
    # (No tiene fila de total, solo las filas definidas)
    # Template para TABLA 3: Elementos corregidos, con columnas para Nuevos y Histórico
    template_corrected = Template("""
    <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 70%; margin: auto; font-size: 14px; margin-top: 20px;">
        <thead>
            <tr style="background-color: #007BFF; color: #FFFFFF; text-align: center;">
                <!-- Se asigna dos columnas por cada capa, más una para la descripción -->
                <th colspan="{{ hl_list|length * 2 + 1 }}" style="padding: 10px; font-size: 16px; text-align: center;">
                    {{ title }}
                </th>
            </tr>
            <tr style="background-color: #007BFF; color: #FFFFFF; text-align: center;">
                <th style="padding: 5px; text-align: left;">Descripción</th>
                {% for hl in hl_list %}
                    <th style="padding: 5px; text-align: center;">{{ hl }} - Nuevos</th>
                    <th style="padding: 5px; text-align: center;">{{ hl }} - Histórico</th>
                {% endfor %}
            </tr>
        </thead>
        <tbody>
            {% for label, func_value in rows %}
            <tr style="background-color: #D9E1F2;">
                <td style="padding: 5px; text-align: left;">{{ label }}</td>
                {% for hl in hl_list %}
                <td style="padding: 5px; text-align: center;">
                    {{ func_value(hl_actualizados_nuevos.get(hl, {})) }}
                </td>
                <td style="padding: 5px; text-align: center;">
                    {{ func_value(hl_actualizados_historico.get(hl, {})) }}
                </td>
                {% endfor %}
            </tr>
            {% endfor %}
        </tbody>
    </table>
    <p>&nbsp;</p>
    """)
    
    

    template_table4 = Template("""
        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 60%; margin: auto; font-size: 14px;">
            <thead>
                <tr style="background-color: #007BFF; color: #FFFFFF; text-align: center;">
                    <th colspan="{{ hl_list|length + 2 }}" style="padding: 10px; font-size: 16px;">Totales por fuente y capa</th>
                </tr>
                <tr style="background-color: #007BFF; color: #FFFFFF; text-align: center;">
                    <th style="padding: 5px; text-align: left;">Fuente</th>
                    {% for hl in hl_list %}
                    <th style="padding: 5px; text-align: center;">{{ hl }}</th>
                    {% endfor %}
                    <th style="padding: 5px; text-align: center;">Total</th>
                </tr>
            </thead>
            <tbody>
                {% for row in rows %}
                <tr style="background-color: #E2E3E5;">
                    <td style="padding: 5px;">{{ row.label }}</td>
                    {% for hl in hl_list %}
                        <td style="padding: 5px; text-align: center;">{{ row.por_capa[hl] }}</td>
                    {% endfor %}
                    <td style="padding: 5px; text-align: center;"><strong>{{ row.total }}</strong></td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        <p>&nbsp;</p>
    """)


    # ---------------------------------------
    # 4. Generar el cuerpo HTML unificado
    # ---------------------------------------
    body_html.append("""
    <html>
      <body>
        <p><strong>Cordial saludo,</strong></p>
        <p>Se remite a Ingeniería TX el informe automático del análisis de integridad de datos correspondiente a 
                     los elementos HL3, HL4 y HL5 del inventario TX y sus respectivos gestores (HUAWEI y NOKIA), 
                     el cual incluye las principales métricas y comparaciones relevantes para la identificación 
                     de discrepancias:</p>
        <p><strong>Resumen del análisis:</strong></p>
    """)

    resumen_tabla4 = obtener_resumen_totales_por_fuente_y_capa(session, claves_por_capa)
    #agregar_fila_total_general(resumen_tabla4)

   
    # -- Renderizar TABLA 1: Desajustes
    table1_rendered = template_with_total.render(
        hl_list=hl_list,
        title="Discrepancias de información entre Gestores y Máximo",
        rows=table1_rows,
        capa_conteo=capa_conteo,
        total_label=table1_total_label,
        total_func=table1_total_func
    )
    body_html.append(table1_rendered)

    # -- Renderizar TABLA 2: Elementos en Máximo
    table2_rendered = template_with_total.render(
        hl_list=hl_list,
        title="Discrepancias de información en Máximo",
        rows=table2_rows,
        capa_conteo=capa_conteo,
        total_label=table2_total_label,
        total_func=table2_total_func
    )
    body_html.append(table2_rendered)

    # -- Renderizar TABLA 3: Elementos corregidos automáticamente en Máximo
    table3_rendered = template_corrected.render(
        hl_list=hl_list,
        title="Elementos corregidos automáticamente en Máximo",
        rows=table3_rows,
        hl_actualizados_nuevos=hl_actualizados_nuevos,
        hl_actualizados_historico=hl_actualizados_historico
    )

    body_html.append(table3_rendered)

    table4_rendered = template_table4.render(
        hl_list=list(claves_por_capa.keys()),
        rows=resumen_tabla4
    )

    body_html.append(table4_rendered)

    # -- Agregar leyenda de colores y cierre --
    body_html.append("""
        <p>&nbsp;</p>
        <p><strong>Colores utilizados para los rangos de días transcurridos sin corrección:</strong></p>
        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 50%; margin: auto; font-size: 14px;">
            <thead>
                <tr style="background-color: #007BFF; color: #FFFFFF; text-align: center;">
                    <th style="padding: 5px; text-align: left;">Color</th>
                    <th style="padding: 5px; text-align: left;">Descripción</th>
                </tr>
            </thead>
            <tbody>
                <tr style="background-color: #B5E8B5;">
                    <td style="padding: 5px;">Verde</td>
                    <td style="padding: 5px;">Menor a 8 días</td>
                </tr>
                <tr style="background-color: #FFF36D;">
                    <td style="padding: 5px;">Amarillo</td>
                    <td style="padding: 5px;">Mayor o igual a 8 y menor que 15 días</td>
                </tr>
                <tr style="background-color: #FFC75E;">
                    <td style="padding: 5px;">Naranja</td>
                    <td style="padding: 5px;">Mayor a 15 y menor o igual a 30 días</td>
                </tr>
                <tr style="background-color: #FF8888;">
                    <td style="padding: 5px;">Rojo</td>
                    <td style="padding: 5px;">Mayor a 30 días</td>
                </tr>
            </tbody>
        </table>
        <p>&nbsp;</p>
        <p>Este informe se genera automáticamente todos los martes de cada semana, con el fin de evaluar los avances 
           en la normalización e integridad de datos en Inventario Máximo (TX).</p>
        <p>Quedamos atentos a la retroalimentación del reporte, ya que nos permite ajustar y mejorar la efectividad del modelo automático.</p>
        <p>&nbsp;</p>
        <p>Cordialmente,</p>
        <p><strong>Grupo Transformación Digital</strong></p>
        <p><strong>Gerencia de Calidad de Red</strong></p>
        <p>&nbsp;</p>
        <p><strong>** ESTE ES UN MENSAJE GENERADO AUTOMÁTICAMENTE **</strong></p>
      </body>
    </html>
    """)

    body = "\n".join(body_html)

    return body


def send_email(HISTORICO_DIR, capa_conteo, fecha_discrepancia, hl_actualizados):
    """Función que realiza el envio de correos.
    
    Args:
        HISTORICO_DIR (str): Directorio donde se encuentran archivos adjuntos.
        capa_conteo (dict): Diccionario con los conteos por capa.
        capa (dict): Diccionario con información de la capa actual (incluye claves, etc.).
        clave_h (str): Clave para fabricante Huawei.
        clave_n (str): Clave para fabricante Nokia.
        hl_actualizados (dict): Diccionario con conteos nuevos de actualizaciones por capa.

    """
    logger.info("Enviando email")
    EMAILS_FOR_PRUEBA = [
    "yerlysmaria.castellarjulio@amaris.com",
    ]

    EMAILS_CC_PRUEBA = [
        "yerlysmaria.castellarjulio@amaris.com",
    ]

    inv_tx_properties_dict = consultar_inv_tx_properties()
    # Validar que el diccionario no esté vacío
    if not inv_tx_properties_dict:
        raise ValueError("El diccionario de propiedades está vacío. Abortando la conexión.")
        

    # Extraer las propiedades necesarias del diccionario
    EMAIL_SENDER = inv_tx_properties_dict["smtp_user"]
    EMAIL_HOST = inv_tx_properties_dict["smtp_server"]
    EMAIL_PORT= inv_tx_properties_dict["smtp_port"]
    EMAILS_FOR = json.loads(inv_tx_properties_dict["emails_for"])
    EMAILS_CC = json.loads(inv_tx_properties_dict["emails_cc"])


    # Format sender with display name
    SENDER_FORMATTED = formataddr((cfg.EMAIL_SENDER_NAME, EMAIL_SENDER))
    SUBJECT = cfg.SUBJECT

    msg = EmailMessage()
    msg['From'] = SENDER_FORMATTED
    msg['Subject'] = SUBJECT
    msg['To'] = ', '.join(EMAILS_FOR)
    msg['Cc'] = ', '.join(EMAILS_CC)
    
    #msg['To'] = ', '.join(EMAILS_FOR_PRUEBA)
    #msg['Cc'] = ', '.join(EMAILS_CC_PRUEBA)
    
    # Agrega la versión HTML del mensaje (que es tu variable 'bodys')
    msg.add_alternative(generar_body_html(capa_conteo, fecha_discrepancia, hl_actualizados), subtype="html")

    # Asegurar que el mensaje es multipart para permitir adjuntos
    msg.set_type("multipart/mixed")

    archivos_xlsb = []

    for archivo in os.listdir(HISTORICO_DIR):
        ruta_archivo = os.path.join(HISTORICO_DIR, archivo)
        if os.path.isfile(ruta_archivo) and allowed_file(archivo):
            ruta_convertido = convertir_a_xlsb(ruta_archivo)
            if ruta_convertido:
                archivos_xlsb.append(ruta_convertido)

    # Adjuntar los archivos .xlsb directamente
    for ruta_xlsb in archivos_xlsb:
        try:
            with open(ruta_xlsb, 'rb') as file:
                attached_file = MIMEApplication(file.read(), _subtype="xlsb")
                attached_file.add_header('Content-Disposition', 'attachment',
                                        filename=os.path.basename(ruta_xlsb))
                msg.attach(attached_file)
                logger.info(f"Archivo XLSB adjuntado: {ruta_xlsb}")
        except Exception as e:
            logger.error(f"Error al adjuntar archivo .xlsb: {ruta_xlsb} - {e}")

    try:
        logger.info("Enviando email")
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as s:
            s.send_message(msg)
        logger.info('Correo electrónico enviado correctamente')
        
        # 🔥 Eliminar archivos .xlsb después del envío
        for archivo in archivos_xlsb:
            try:
                os.remove(archivo)
                logger.info(f"Archivo .xlsb eliminado: {archivo}")
            except Exception as e:
                logger.warning(f"No se pudo eliminar el archivo .xlsb: {archivo} - {e}")

        return {'message': 'Correo electrónico enviado correctamente'}
    except Exception as e:
        logger.error("Se produjo un error al enviar el correo: %s", {e})
        return {'error': str(e)}