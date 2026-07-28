import os
import sys

# Ruta a tu proyecto
sys.path.insert(0, r'F:\Aura-Migracion\micro_bff_aura')
os.environ['DJANGO_SETTINGS_MODULE'] = 'micro_bff_aura.settings'

from django.core.wsgi import get_wsgi_application
from wfastcgi import WSGIHandler

# Esto conecta Django con FastCGI
application = WSGIHandler()
