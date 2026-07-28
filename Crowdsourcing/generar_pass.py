from dotenv import dotenv_values
from cryptography.fernet import Fernet

# 1. Carga la llave directamente desde tu archivo .env
env_vars = dotenv_values(".env")
llave = env_vars.get('ENC_KEY')

if not llave:
    print("Error: No se encontró la variable ENC_KEY en el archivo .env")
else:
    f = Fernet(llave)
    
    # 2. REEMPLAZA ESTO CON TU NUEVA CONTRASEÑA DE ORACLE
    nueva_password = "Tel2026+."
    
    # 3. Genera el texto cifrado
    texto_cifrado = f.encrypt(nueva_password.encode("utf-8")).decode("utf-8")
    
    print("\n--- COPIA ESTO EN TU ARCHIVO DE SECRETS ---")
    print(texto_cifrado)
    print("-------------------------------------------\n")