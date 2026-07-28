import os
import logging
from dotenv import load_dotenv
from src.controller.desencriptar_data import consultar_cadena_conexion_inv_tx
from src.db.db_connect import get_engine, get_session

# Configurar logging
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

# Variables globales de configuración de la base de datos
string_db_postgresql = consultar_cadena_conexion_inv_tx()
print("CADENA DE CONEXION: %s", string_db_postgresql)
# Configuración del motor de conexión y la sesión para PostgreSQL
engine = get_engine(string_db_postgresql)
session = get_session(engine)

logger.info("Configuración global de la base de datos completada.")
