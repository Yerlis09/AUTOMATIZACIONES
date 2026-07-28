"""SOC settings for micro-soc-aura project."""
from config.settings.dev import *  # type: ignore

INSTALLED_APPS += [
    "aura_auth"
]

ROOT_URLCONF = "aura_auth.urls"

if env("REDIS_HOST"):
    CACHES = {
        'default': {
            'BACKEND': 'django_redis.cache.RedisCache',
            'LOCATION': f"redis://:{env('REDIS_PASSWORD')}@{env('REDIS_HOST')}:{env('REDIS_PORT')}/0",
            'OPTIONS': {
                'CLIENT_CLASS': 'django_redis.client.DefaultClient'
            }
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': '',
        }
    }
