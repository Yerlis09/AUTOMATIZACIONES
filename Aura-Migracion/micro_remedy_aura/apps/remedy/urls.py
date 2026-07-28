"""
Configuracion del urls.py para los microservicios de Remedy en Django.
"""

from django.urls import include, path
from rest_framework import routers

from apps.remedy.views import RemedyViewSet

router = routers.DefaultRouter()
# Registrar el ViewSet de Remedy en el router
router.register(r"", RemedyViewSet, basename="remedy")

# Definir las URLs de la aplicación Remedy
urlpatterns = [
    path(r"api/", include(router.urls)),
]
