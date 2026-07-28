from micro_coverage_aura.settings.base import *

DEBUG = True

ALLOWED_HOSTS = ["*"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": decrypt(env("DB_INTERF_DEV")),
        "USER": decrypt(env("USER_INTERF_DEV")),
        "PASSWORD": decrypt(env("PASS_INTERF_DEV")),
        "HOST": decrypt(env("HOST_INTERF_DEV")),
        "PORT": decrypt(env("PORT_INTERF_DEV")),
        "OPTIONS": {"options": "-c search_path=cab, inventario"},
    }
}
