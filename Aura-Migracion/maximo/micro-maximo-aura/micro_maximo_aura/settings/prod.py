# from micro_maximo_aura.settings.base import decrypt, env

DEBUG = False

ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.postgresql",
#         "NAME": decrypt(env("DB_INTERF_PROD")),
#         "USER": decrypt(env("USER_INTERF_PROD")),
#         "PASSWORD": decrypt(env("PASS_INTERF_PROD")),
#         "HOST": decrypt(env("HOST_INTERF_PROD")),
#         "PORT": decrypt(env("PORT_INTERF_PROD")),
#          "OPTIONS": {"options": "-c search_path=cab"},
#     }
# }
