"""Criptografía para cifrado y descifrado de datos sensibles."""

import os

from cryptography.fernet import Fernet, InvalidToken


def get_fernet() -> Fernet:
    """
    Crea y devuelve una instancia de Fernet usando la clave definida en el entorno.

    Returns:
        Fernet: Objeto para cifrado/descifrado simétrico.

    Raises:
        ValueError: Si la variable de entorno ENC_KEY_AURA no está definida.
    """
    fernet_key = os.environ.get("ENC_KEY_AURA")
    if not fernet_key:
        raise ValueError("ENC_KEY_AURA no está definido en el entorno o archivo .env")
    return Fernet(fernet_key.encode())


def encrypt(plaintext: str) -> str:
    """
    Cifra un texto plano usando Fernet y retorna el resultado como cadena en base64.

    Args:
        plaintext (str): El texto plano a cifrar.

    Returns:
        str: Texto cifrado como cadena base64.
    """
    fernet = get_fernet()
    return fernet.encrypt(plaintext.encode()).decode()


def decrypt(ciphertext: str) -> str:
    """
    Descifra un texto cifrado en base64 usando Fernet.

    Args:
        ciphertext (str): Texto cifrado que se desea descifrar.

    Returns:
        str: Texto descifrado (original).

    Raises:
        ValueError: Si el texto no puede descifrarse (clave incorrecta o texto inválido).
    """
    fernet = get_fernet()
    try:
        return fernet.decrypt(ciphertext.encode()).decode("utf-8")
    except InvalidToken:
        raise ValueError("Texto cifrado inválido o clave incorrecta")
