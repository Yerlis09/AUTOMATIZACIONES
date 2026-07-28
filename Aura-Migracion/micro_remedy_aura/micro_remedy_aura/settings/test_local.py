from micro_remedy_aura.settings.base import *

DEBUG = True

ALLOWED_HOSTS = ["*"]

name_db = decrypt(env("DB_INTERF_PROD"))
print(f"Using database: {name_db}")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "test_" + name_db,
        "USER": decrypt(env("USER_INTERF_PROD")),
        "PASSWORD": decrypt(env("PASS_INTERF_PROD")),
        "HOST": decrypt(env("HOST_INTERF_PROD")),
        "PORT": decrypt(env("PORT_INTERF_PROD")),
        "OPTIONS": {"options": "-c search_path=cab"},
    }
}
