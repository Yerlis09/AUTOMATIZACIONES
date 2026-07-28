"""
Configuracion del urls.py para los microservicios de coverage en Django.
"""

from django.urls import path

from .views import CoverageProcessView

# Definir las URLs de la aplicación coverage
urlpatterns = [
    path("api/process/", CoverageProcessView.as_view(), name="coverage_process"),
]
