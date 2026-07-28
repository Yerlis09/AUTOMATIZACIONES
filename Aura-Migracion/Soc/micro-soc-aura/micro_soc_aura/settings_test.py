
from config.settings.dev import * 

INSTALLED_APPS += [
    "soc"
]

ROOT_URLCONF = "soc.urls"

DATABASES['default']['NAME'] = 'test_' + DATABASES['default']['NAME']

REST_FRAMEWORK['DEFAULT_AUTHENTICATION_CLASSES'] = []
REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'] = []
REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {
    'anon': '10000/minute',
    'user': '10000/minute',
}

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': '',
    }
}
