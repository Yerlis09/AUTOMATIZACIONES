"""SOC settings for micro-soc-aura project."""
from config.settings.dev import *  # type: ignore
import os

INSTALLED_APPS += [
    "modules",
    "drf_yasg"
]

ALLOWED_HOSTS = ['*']

ROOT_URLCONF = "micro_bff_aura.urls"

MICRO_AURA_API = {
    "SOC": "http://localhost:8083",
    "REMEDY": "http://localhost:8084",
    "IMS": "http://localhost:8085",
    "MAXIMO": "http://localhost:8086",
    "LOGIN": "http://localhost:8087",
    "COVERAGE": "http://localhost:8088"
}

AURA_PUBLIC_KEY_PATH = env("AURA_PUBLIC_KEY_PATH", default=None)
AURA_PRIVATE_KEY_PATH = env("AURA_PRIVATE_KEY_PATH", default=None)

# REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'] = [
#     'rest_framework.permissions.AllowAny',
# ]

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

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
