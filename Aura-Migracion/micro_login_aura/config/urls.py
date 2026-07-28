"""
Configuracion del urls.py para los microservicios de Aura en Django.
"""

from django.contrib import admin
from django.urls import path

urlpatterns = [
    path("admin/", admin.site.urls),
]
