"""Crypto module"""
import base64
import os

from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from django.conf import settings


def get_public_key():
    """Carga la llave pública desde la configuración del proyecto."""
    key_path = getattr(settings, 'AURA_PUBLIC_KEY_PATH', '')
    if not key_path or not os.path.exists(key_path):
        raise FileNotFoundError("No se encontró el archivo de la clave pública.")
    with open(key_path, 'rb') as key_file:
        public_key = serialization.load_pem_public_key(
            key_file.read(),
            backend=default_backend()
        )
    return public_key


def get_private_key():
    """Carga la llave privada desde la configuración del proyecto."""
    key_path = getattr(settings, 'AURA_PRIVATE_KEY_PATH', '')
    if not key_path or not os.path.exists(key_path):
        raise FileNotFoundError("No se encontró el archivo de la clave pública.")
    with open(key_path, 'rb') as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None,
            backend=default_backend()
        )
    return private_key

PUBLIC_KEY = get_public_key()
PRIVATE_KEY = get_private_key()


def encrypt_data(data: str) -> str:
    """Encripta data usando RSA con una llave pública.

    Args:
        data (str): el dato a encriptar.

    Returns:
        bytes: texto encriptado en binario.
    """
    public_key = PUBLIC_KEY
    ciphertext = public_key.encrypt(
        data.encode('utf-8'),
        padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return base64.b64encode(ciphertext).decode('utf-8')


def decrypt_data(encrypt_data: str) -> str:
    """Desencripta data usando RSA con una llave privada.

    Args:
        encrypt_data (str): el dato a encriptar en base64.

    Returns:
        str: dato desencriptado.
    """
    ciphertext = base64.b64decode(encrypt_data)
    private_key = PRIVATE_KEY
    plaintext = private_key.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return plaintext.decode('utf-8')
