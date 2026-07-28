from micro_coverage_aura.settings.base import *

DEBUG = True

ALLOWED_HOSTS = ["*"]

name_db = decrypt(env("DB_INTERF_DEV"))
print(f"Using database: {name_db}")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "test_" + name_db,
        "USER": decrypt(env("USER_INTERF_DEV")),
        "PASSWORD": decrypt(env("PASS_INTERF_DEV")),
        "HOST": decrypt(env("HOST_INTERF_DEV")),
        "PORT": decrypt(env("PORT_INTERF_DEV")),
        "OPTIONS": {"options": "-c search_path=inventario"},
    }
}
