"""Configuraciones locales para ejecutar el proyecto."""

from config.settings.base import *
from config.utils.crypto_tool import decrypt

DEBUG = True

ALLOWED_HOSTS = ["*"]

SECRET_KEY = decrypt(env("SECRET_KEY"))

# Database

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": decrypt(env("DB_DEV")),
        "USER": decrypt(env("USER_DEV")),
        "PASSWORD": decrypt(env("PASS_DEV")),
        "HOST": decrypt(env("HOST_DEV")),
        "PORT": decrypt(env("PORT_DEV")),
        "OPTIONS": {
            "options": "-c search_path=cab,inventario,public"
        },
    }
}
