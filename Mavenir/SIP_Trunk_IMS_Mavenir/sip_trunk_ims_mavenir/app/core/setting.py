# app/core/config.py
import os

from dotenv import load_dotenv

load_dotenv()

URL_ENTITY = os.getenv("URL_ENTITY")
URL_LINE = os.getenv("URL_LINE")
AUTH = os.getenv("AUTH")

if not URL_ENTITY:
    raise RuntimeError("Falta la variable URL_ENTITY en el .env")

if not URL_LINE:
    raise RuntimeError("Falta la variable URL_LINE en el .env")

if not AUTH:
    raise RuntimeError("Falta la variable AUTH en el .env")
