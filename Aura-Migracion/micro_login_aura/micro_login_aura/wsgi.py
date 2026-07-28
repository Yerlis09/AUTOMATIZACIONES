"""
WSGI config for micro_login_aura project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'micro_login_aura.settings')

application = get_wsgi_application()
