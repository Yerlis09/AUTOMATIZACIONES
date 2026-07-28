"""SOC settings for micro-soc-aura project."""
from config.settings.dev import *  # type: ignore

INSTALLED_APPS += [
    "soc"
]

ROOT_URLCONF = "soc.urls"

REST_FRAMEWORK['DEFAULT_AUTHENTICATION_CLASSES'] = []
REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'] = []
