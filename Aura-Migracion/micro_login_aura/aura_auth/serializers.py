"""Auth Serializer."""
from django.core.cache import cache
from django.db.models.functions import Lower
from django.utils.timezone import now

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.settings import api_settings
from rest_framework import exceptions

from django.contrib.auth.models import User, Group

from aura_auth.api import get_ocp_user_scopes


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Serializador personalizado para obtener el par de tokens."""
    def assign_groups(self, user: User, groups: list) -> int:
        """Asigna los grupos, 

        Args:
            user (User): usuario base
            groups (list): lista de grupos a asignar
        """
        qs_groups = Group.objects.annotate(
            name_lower=Lower('name')
        ).filter(name_lower__in=[group.lower() for group in groups])
        user.groups.set(qs_groups)
        return qs_groups.count()

    def get_or_create_user(self, username: str, password: str) -> tuple[User, bool]:
        """Crea u obtiene el usuario desde ocp

        Args:
            username (str): username a consultar
            password (str): password del usuario

        Returns:
            tuple (User, bool): Objeto usuario y si fue creado o no
        """
        # Autentica y valida el perfilamiento del usuario en ocp
        user_data, _ = get_ocp_user_scopes(
            username,
            password,
            self.context.get('token'),
            self.context.get('auth_credentials', {}))
        try:            
            user = User.objects.get(username=user_data['username'])
            defaults = {
                "first_name": user_data['user'].get('name', '')
            }
        except User.DoesNotExist:
            defaults = {
                "first_name": user_data['user'].get('name', '')
            }
        if user_data['user'].get('email'):
            defaults['email'] = user_data['user']['email']
        user, _ = User.objects.update_or_create(
            username=user_data['username'],
            defaults=defaults
        )
        user.set_password(password)
        user.save()
        groups = self.assign_groups(user, user_data['groups'])
        return user, groups

    def validate(self, attrs):
        """"Valida los atributos y añade datos personalizados al token."""
        user, groups = self.get_or_create_user(attrs[self.username_field], attrs['password'])
        attrs['username'] = user.username
        # Valida los multiples intentos de inicio de sesión fallidos
        cache_data = cache.get(f'user_{user.id}', {})
        if cache_data and cache_data.get('attempts', 0) >= 3:
            raise exceptions.AuthenticationFailed(
                'Muchos reintentos registrados. Por favor, inténtelo más tarde.')
        # Bloque que valida 3 veces si el usuario tiene sus datos erroneos, ya sea la primera vez 
        # o cuando el usuario ya fue totalmente registrado
        try:
            # Valida si la respuesta del servicio inicialmente fue exitosa
            if not user.email:
                raise exceptions.AuthenticationFailed(
                    "El usuario no se pudo autenticar"
                )
            # Valida si los grupos no fueron añadidos para lanzar error
            if not groups:
                raise exceptions.AuthenticationFailed(
                    "No hay perfiles activos para acceder a la aplicación")
            # Autentica dentro de la aplicación
            data = super().validate(attrs)
        except exceptions.AuthenticationFailed as error:
            if cache_data:
                cache_data['attempts'] = cache.get(f'user_{user.id}').get('attempts', 0) + 1
            else:
                cache_data = {'attempts': 1}
            cache.set(f'user_{user.id}', cache_data)
            raise exceptions.AuthenticationFailed(error) from error

        _ = self.get_token(user)
        access_lifetime = api_settings.ACCESS_TOKEN_LIFETIME
        expiration = now() + access_lifetime

        data['access_token_type'] = 'Bearer'
        data['access_token_expires_in'] = int(access_lifetime.total_seconds())
        data['access_token_expires_at'] = expiration.isoformat()

        cache_data = data.copy()
        cache_data['attempts'] = 0
        cache.set(f'user_{user.id}', cache_data)

        data['scopes'] = list(user.get_all_permissions())
        data['user'] = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'groups': [group.name for group in user.groups.all()],
        }

        return data
