
from micro_bff_aura.settings.base import *  # NOSONAR: requerido por compatibilidad

INSTALLED_APPS += [
    "micro_bff_aura"
]

DATABASES['default']['NAME'] = 'test_' + DATABASES['default']['NAME']

REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'] = [
    'rest_framework.permissions.AllowAny',
]

MICRO_AURA_API = {
    "SOC": "http://localhost:8088",
    "REMEDY": "http://localhost:8088",
    "IMS": "http://localhost:8088",
    "MAXIMO": "http://localhost:8088",
    "LOGIN": "http://localhost:8088",
    "COVERAGE": "http://localhost:8088",
    "LOG": "http://localhost:8088",
}

REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {
    'anon': '10000/minute',
    'user': '10000/minute',
}

AURA_PUBLIC_KEY_PATH = env("AURA_PUBLIC_KEY_PATH", default=None)
AURA_PRIVATE_KEY_PATH = env("AURA_PRIVATE_KEY_PATH", default=None)

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': '',
    }
}
