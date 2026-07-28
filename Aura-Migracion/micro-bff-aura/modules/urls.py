"""BFF urls."""
from django.urls import include, path, re_path
from rest_framework import routers

from modules import views

router = routers.DefaultRouter()
router.register(r'api', views.LoginRoutesViewset, basename='login')
router.register(r'bff/api', views.RoutesViewset, basename='routes')
router.register(r'soc/api', views.SocRoutesViewset, basename='soc')
router.register(r'remedy/api/incident', views.RemedyRoutesViewset, basename='remedy')
router.register(r'maximo/api', views.MaximoRoutesViewset, basename='maximo')
router.register(r'ims/api', views.ImsRoutesViewset, basename='ims')
router.register(r'coverage/api', views.CoverageRoutesViewset, basename='coverage')
router.register(r'process/api', views.LogRoutesViewset, basename='log')

urlpatterns = [
    path(r'', include(router.urls)),
]
