"""
Configuración del archivo WSGI para los microservicios de Aura en Django.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "micro_bff_aura.settings")

application = get_wsgi_application()
