import json
import re
import base64
import xml.etree.ElementTree as ET
import Crypto.Random
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
import json
import sys
import re
import requests
import time

import config as cfg
from decrypt import decrypt


payload = {"values": {
    "username": decrypt(cfg.REMEDY_USER),
    "password": decrypt(cfg.REMEDY_PASS),
}}
headers = {
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0 Win64 x64)',
}
url = cfg.REMEDY_URL_LOGIN


# print(payload)
# print(headers)
# print(url)

def convert_to_hex(text):
    """Convert a text string to its hexadecimal representation."""
    hex_result = ''
    for char in text:
        hex_result += f'{ord(char):02x}'
    return hex_result


def pad_text(text):
    """Pad the text to be a multiple of the AES block size."""
    block_size = 16
    pad_size = block_size - len(text) % block_size
    padding = bytes([pad_size]) * pad_size
    return text + padding


def encrypt_aes(salt, key, iv, text):
    """
    Encrypt the given text using AES in CBC mode with the provided salt, key, and IV.

    Parameters:
    - salt: Hexadecimal string representing the salt.
    - key: Key used for encryption.
    - iv: Initialization Vector for AES.
    - text: Text to be encrypted.

    Returns:
    - Encrypted text as a base64-encoded string.
    """
    iv = bytes.fromhex(convert_to_hex(iv))
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_text = pad_text(text.encode('utf-8'))
    ciphertext = cipher.encrypt(padded_text)
    return salt + base64.b64encode(ciphertext).decode('utf-8')


if __name__ == '__main__':
    salt = Crypto.Random.get_random_bytes(256 // 16).hex()
    key = PBKDF2(decrypt(cfg.OPENSHIFT_KEY), bytes.fromhex(
        salt), dkLen=256 // 8, count=10000)
    auth_iv = decrypt(cfg.OPENSHIFT_KEY_IV)
    grant_type = encrypt_aes(
        salt, key, auth_iv, decrypt(cfg.OPENSHIFT_GRANT_TYPE))
    grant_type2 =  decrypt(cfg.OPENSHIFT_GRANT_TYPE)
    client_id = encrypt_aes(
        salt, key, auth_iv, decrypt(cfg.OPENSHIFT_CLIENT_ID))
    client_id2 =  decrypt(cfg.OPENSHIFT_CLIENT_ID)
    client_secret = encrypt_aes(
        salt, key, auth_iv, decrypt(cfg.OPENSHIFT_CLIENT_SECRET))
    client_secret2 = decrypt(cfg.OPENSHIFT_CLIENT_SECRET)
    scope = encrypt_aes(salt, key, auth_iv, "")
    channel = decrypt(cfg.OPENSHIFT_CHANNEL)

    print(f' El Salt es:{salt}')
    print(f' El key es:{key}')
    print(f' El auth_iv es:{auth_iv}')
    print(f' El grant_type es:{grant_type2}')
    print(f' El client_id es:{client_id2}')
    print(f' El client_secret es:{client_secret2}')
    print(f' El scope es:{scope}')
    print(f' El channel es:{channel}')


    user=decrypt(cfg.SOC_USER)
    password=decrypt(cfg.SOC_PASS)
    print(f' El SOC User es:{user}')
    print(f' El SOC Pass es:{password}')