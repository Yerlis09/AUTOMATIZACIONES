from dotenv import dotenv_values
from cryptography.fernet import Fernet

f = Fernet(dotenv_values(".env")['ENC_KEY'])


def decrypt(text):
    dec_text = f.decrypt(text)
    dec_text = dec_text.decode("utf-8")
    return dec_text

def decrypt_fernet(text):
    dec_text = f.decrypt(text)
    dec_text = dec_text.decode("utf-8")
    return dec_text
