"""
Configuracion del urls.py para los microservicios de Maximo en Django.
"""

from django.urls import include, path
from rest_framework import routers

from apps.maximo.views import MaximoViewSet

router = routers.DefaultRouter()
router.register(r"", MaximoViewSet, basename="maximo")

urlpatterns = [
    path(r"api/", include(router.urls)),
]
