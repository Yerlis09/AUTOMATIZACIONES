import os

from dotenv import set_key
from generar_clave_segura import generate_and_save_key
from src.models.inv_tx_properties import InvTxProperties
from src.db.db_connect import Base
from datetime import date
from cryptography.fernet import Fernet

def encrypt_value(value: str) -> str:
    """Cifra un valor de texto usando Fernet."""
    # Se Obtiene la clave de cifrado desde una variable de entorno definida en el .env
    encryption_key = os.getenv("ENCRYPTION_KEY")
    if encryption_key is None:
        generate_and_save_key()
    cipher_suite = Fernet(encryption_key.encode())
    return cipher_suite.encrypt(value.encode()).decode()

def encriptar_conexion_bd_p_inv_tx():
    cadena_conexion = "postgresql+psycopg2://postgres:root@localhost:5433/gestores_tx_maximo"
    #cadena_conexion = "postgresql+psycopg2://aiops_redes:n!55rnd!4Sd9@adesainterferenciasdb.postgres.database.azure.com:5432/interferencias"
    # Encripta la cadena de conexión
    encrypted_conn = encrypt_value(cadena_conexion)
    return encrypted_conn

def insert_credentials():
    encrypted_connection_string = encriptar_conexion_bd_p_inv_tx() 
    # Guarda la cadena encriptada en el archivo .env
    set_key(".env", "ENCRYPTED_DB_INTERF_PROD", encrypted_connection_string)
    from src.db.global_config import engine, session
    # Ejemplo en src.db.global_config o en tu módulo principal

    # Crea la tabla en la base de datos si no existe
    Base.metadata.create_all(engine)

    # Diccionario que mapea cada type_properties a su value_properties correspondiente
    properties_dict = {
        "url_api_maximo":   "http://10.80.123.11:8001/maximo/oslc/os/RESTCI",
        "user_api_maximo":  "restusr",
        "pass_api_maximo":  "restusr2023",
        "host_db_maximo": "ptmscan.nh.inet",
        "port_db_maximo": "1521",
        "service_name_db_maximo": "ORCLDB_SVC",
        "user_db_maximo":   "calidadrc",
        "pass_db_maximo":   "Telefonica1",
        "smtp_server":      "10.80.19.186",
        "smtp_port":        "25",
        "smtp_user":        "aiops.red.calidad.oym.co@telefonica.com",
        "host_db_inter_dev": "adesainterferenciasdb.postgres.database.azure.com",
        "host_db_inter_prod": "aprodinterferenciasdb.postgres.database.azure.com",
        "name_db_inter": "interferencias",
        "port_db_inter": "5432",
        "user_db_inter": "aiops_redes",
        "pass_db_inter": "n!55rnd!4Sd9"
    }

    # Recorrer el diccionario e insertar cada registro
    for prop_type, prop_value in properties_dict.items():
        encrypted_val = encrypt_value(prop_value)

        new_record = InvTxProperties(
            type_properties=prop_type,
            value_properties=encrypted_val
        )
        session.add(new_record)

    # Confirmar los cambios
    session.commit()
    session.close()

    print("Propiedades encriptadas e insertadas exitosamente.")


#insert_credentials()

