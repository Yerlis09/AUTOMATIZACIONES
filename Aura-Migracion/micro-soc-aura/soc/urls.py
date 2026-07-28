"""Soc urls."""
from django.urls import path, include
from rest_framework import routers
from soc.views import SocViewSet

router = routers.DefaultRouter()
router.register(r'api', SocViewSet, basename='soc')

urlpatterns = [
    path(r'soc/', include(router.urls)),
]
