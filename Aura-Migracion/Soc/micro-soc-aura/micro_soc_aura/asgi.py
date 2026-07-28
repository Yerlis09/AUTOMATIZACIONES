"""
ASGI config for micro_soc_aura project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'micro_soc_aura.settings')

application = get_asgi_application()
