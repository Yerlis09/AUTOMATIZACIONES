import json
import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv
from src.models.inv_tx_properties import InvTxProperties

# Cargar las variables desde el archivo .env
load_dotenv()

def decrypt_value(encrypted_value: str) -> str:
    """Descifra un valor de texto cifrado usando Fernet."""
    # Obtén la clave de cifrado desde la variable de entorno (debe ser la misma usada para encriptar)
    encryption_key = os.getenv("ENCRYPTION_KEY")
    if encryption_key is None:
        raise Exception("La variable de entorno ENCRYPTION_KEY no está configurada.")
    cipher_suite = Fernet(encryption_key.encode())
    return cipher_suite.decrypt(encrypted_value.encode()).decode()

def consultar_cadena_conexion_inv_tx():
    # Obtener la cadena encriptada desde el archivo .env
    #encrypted_connection_string = os.getenv("ENCRYPTED_DB_LOCAL")
    #encrypted_connection_string = os.getenv("ENCRYPTED_DB_INTERF_DEV")
    encrypted_connection_string = os.getenv("ENCRYPTED_DB_INTERF_PROD")
    if not encrypted_connection_string:
        raise Exception("La variable de entorno ENCRYPTED_DB_CONN no está definida en el .env")
    
    # Desencriptar la cadena de conexión
    connection_string = decrypt_value(encrypted_connection_string)
    return connection_string

def consultar_inv_tx_properties():
    from src.db.global_config import session
    # Consulta todos los registros de la tabla
    rows = session.query(InvTxProperties).all()
    inv_tx_properties_dict = {}

    # Recorre cada registro y desencripta el valor
    for row in rows:
        # Se usa la columna 'type_properties' como clave y el valor desencriptado de 'value_properties'
        decrypted_value = decrypt_value(row.value_properties)
        inv_tx_properties_dict[row.type_properties] = decrypted_value

    session.close()
    return inv_tx_properties_dict

print(consultar_cadena_conexion_inv_tx())
inv_tx_properties_dict = consultar_inv_tx_properties()
EMAILS_FOR = inv_tx_properties_dict["emails_for"]
EMAILS_CC = inv_tx_properties_dict["emails_cc"]
EMAILS_FOR = json.loads(inv_tx_properties_dict["emails_for"])
EMAILS_CC = json.loads(inv_tx_properties_dict["emails_cc"])
print(EMAILS_FOR)
print(EMAILS_CC)