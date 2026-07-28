"""Archivo main"""
import logging
import os
#from src.controller.encriptar_data import insert_credentials
from encriptar_data import insert_credentials
from logging_config import setup_logger
from src.services.excel_importer import metodo_consulta
from src.controller.inventario_controller import ejecutar_capa_hl3_hl4_hl5

# Configurar logging
setup_logger()
logger = logging.getLogger(__name__)

# Obtener el directorio de trabajo actual
current_directory = os.getcwd()
logger.info("El directorio de trabajo actual es: %s", current_directory)


if __name__ == "__main__":
    logger.info("Iniciando la exportación y envío de correos.")
    metodo_consulta()
    ejecutar_capa_hl3_hl4_hl5()

