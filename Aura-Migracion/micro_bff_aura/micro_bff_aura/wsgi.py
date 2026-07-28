"""
WSGI config for micro_bff_aura project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'micro_bff_aura.settings')

application = get_wsgi_application()
