from cryptography.fernet import Fernet
from dotenv import load_dotenv
import os

def generate_and_save_key(env_path=".env"):
    """
    Genera una clave segura y la guarda en el archivo .env.
    Si la variable SECRET_KEY ya existe, la retorna.
    """
    try:
        # Cargar variables desde el .env
        load_dotenv(env_path)
        secret_key = os.getenv("ENCRYPTION_KEY")
        if secret_key:
            print("Clave encontrada en .env:", secret_key)
            return secret_key

        # Generar una nueva clave
        key = Fernet.generate_key()
        secret_key = key.decode()
        
        # Guardar la clave en el archivo .env
        try:
            with open(env_path, "a") as env_file:
                env_file.write(f"ENCRYPTION_KEY={secret_key}\n")
        except Exception as e:
            print("Error al guardar la clave en .env:", e)
            raise

        print("Clave generada y guardada en .env:", secret_key)
        return secret_key
    except Exception as e:
        print("Error en generate_and_save_key:", e)
        raise


generate_and_save_key()