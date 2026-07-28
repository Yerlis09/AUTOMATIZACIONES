"""Micro bff Aura URL Configuration."""
from django.contrib import admin
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

schema_view = get_schema_view(
   openapi.Info(
      title="Microservicios Aura",
      default_version='v1',
      description="Microservicios backend para la app de Aura",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path(r'bff/', include('modules.urls')),
    re_path(r'^bff/swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('bff/swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('bff/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path("bff/admin/", admin.site.urls),
]
