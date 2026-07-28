"""
Configuración del archivo ASGI para los microservicios de Aura en Django.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "micro_bff_aura.settings")

application = get_asgi_application()
