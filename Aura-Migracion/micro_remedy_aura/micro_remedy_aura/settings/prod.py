from micro_remedy_aura.settings.base import *

DEBUG = True

# ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
ALLOWED_HOSTS = ["*"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": decrypt(env("DB_INTERF_PROD")),
        "USER": decrypt(env("USER_INTERF_PROD")),
        "PASSWORD": decrypt(env("PASS_INTERF_PROD")),
        "HOST": decrypt(env("HOST_INTERF_PROD")),
        "PORT": decrypt(env("PORT_INTERF_PROD")),
        "OPTIONS": {"options": "-c search_path=cab"},
    }
}

# Clave secreta cifrada
# SECRET_KEY = decrypt(env("SECRET_KEY"))

# Seguridad para HTTPS en producción

# SECURE_HSTS_SECONDS = 31536000
# SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# SECURE_HSTS_PRELOAD = True
# SECURE_SSL_REDIRECT = True
# SESSION_COOKIE_SECURE = True
# CSRF_COOKIE_SECURE = True
