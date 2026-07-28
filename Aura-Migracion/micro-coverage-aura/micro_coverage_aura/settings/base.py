"""
Django settings for aura project.
"""

import os
import platform
from pathlib import Path

import environ

from app.utils.crypto_tool import decrypt

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Crear instancia del entorno
env = environ.Env()

# Leer el archivo .env desde la raíz del proyecto
environ.Env.read_env(os.path.join(BASE_DIR.parent, ".env"))


SECRET_KEY = decrypt(env("SECRET_KEY"))
REDIS_URL = os.getenv("REDIS_URL_LOCAL")

if platform.system() == "Windows":
    GDAL_LIBRARY_PATH = os.getenv("GDAL_LIBRARY_PATH")  # None en Docker
    GEOS_LIBRARY_PATH = os.getenv("GEOS_LIBRARY_PATH")  # None en Docker
    os.environ.setdefault("PROJ_LIB", os.getenv("PROJ_LIB"))

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Configurations for CORS

CORS_ALLOW_ALL_ORIGINS = True

# Application definition

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "corsheaders",
]

LOCAL_APPS = [
    "app.coverage_api",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "micro_coverage_aura.urls"

# Database

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": decrypt(env("DB_LOCAL")),
        "USER": decrypt(env("USER_LOCAL")),
        "PASSWORD": decrypt(env("PASS_LOCAL")),
        "HOST": decrypt(env("HOST_LOCAL")),
        "PORT": decrypt(env("PORT_LOCAL")),
        "OPTIONS": {"options": "-c search_path=public,inventario"},
    }
}

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "micro_coverage_aura.wsgi.application"

# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)

STATIC_URL = "static/"

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "",
    }
}
