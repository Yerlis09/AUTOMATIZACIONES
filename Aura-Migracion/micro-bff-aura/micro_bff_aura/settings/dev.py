"""dev"""
from micro_bff_aura.settings.base import *
from micro_bff_aura.utils.crypto_tool import decrypt

DEBUG = True

ALLOWED_HOSTS = ["aura-test.telefonicawebsites.co", "localhost"]

INSTALLED_APPS += [
    "modules",
    "drf_yasg"
]

MIDDLEWARE += [
    "whitenoise.middleware.WhiteNoiseMiddleware",
]

MICRO_AURA_API = {
    "SOC": "https://aura-test.telefonicawebsites.co:50000",
    "REMEDY": "https://aura-test.telefonicawebsites.co:50000",
    "IMS": "https://aura-test.telefonicawebsites.co:50000",
    "MAXIMO": "https://aura-test.telefonicawebsites.co:50000",
    "LOGIN": "https://aura-test.telefonicawebsites.co:50000/be",
    "COVERAGE": "https://aura-test.telefonicawebsites.co:50000"
}

AURA_PUBLIC_KEY_PATH = env("AURA_PUBLIC_KEY_PATH", default=None)
AURA_PRIVATE_KEY_PATH = env("AURA_PRIVATE_KEY_PATH", default=None)


REST_FRAMEWORK['DEFAULT_FILTER_BACKENDS'] = []
REST_FRAMEWORK['DEFAULT_PAGINATION_CLASS'] = None
REST_FRAMEWORK['PAGE_SIZE'] = None

SWAGGER_SETTINGS = {
    'SECURITY_DEFINITIONS': {
        'Bearer': {
            'type': 'apiKey',
            'name': 'Authorization',
            'description': 'Agrega aquí tu token JWT. Ejemplo: Bearer <tu-token>',
            'in': 'header',
        }
    },
    'USE_SESSION_AUTH': False,
}

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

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