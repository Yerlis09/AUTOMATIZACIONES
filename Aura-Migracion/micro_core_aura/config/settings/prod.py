
from config.settings.base import *
from config.utils.crypto_tool import decrypt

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

CACHES['default']['OPTIONS'] = {
    "CLIENT_CLASS": "django_redis.client.DefaultClient",
    "SOCKET_CONNECT_TIMEOUT": 15,
    "SOCKET_TIMEOUT": 15,
}
