
from micro_soc_aura.settings.base import *  # NOSONAR: requerido por compatibilidad
from micro_soc_aura.utils.crypto_tool import decrypt

DEBUG = False

ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

SECRET_KEY = decrypt(env("SECRET_KEY"))

# Database

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": decrypt(env("DB_PROD")),
        "USER": decrypt(env("USER_PROD")),
        "PASSWORD": decrypt(env("PASS_PROD")),
        "HOST": decrypt(env("HOST_PROD")),
        "PORT": decrypt(env("PORT_PROD")),
        "OPTIONS": {
            "options": "-c search_path=cab"
        },
    }
}
