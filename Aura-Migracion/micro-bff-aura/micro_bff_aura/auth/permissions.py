"""Auth permissions para los microservicios de aura."""
import logging

from rest_framework.permissions import BasePermission


class DynamicActionPermission(BasePermission):
    """
    Valida permisos dinámicamente basados en el nombre de la función (action).
    """

    def has_permission(self, request, view):
        """Valida si el usuario tiene permiso para la acción de la vista."""
        try:
            action = view.action
        except AttributeError:
            # Usa la funcion padre si la vista no tiene 'action'
            return super().has_permission(request, view)
        if not action:
            return False
        # Declara el módulo de la vista para obtener el app_label
        module_path = view.__module__
        app_label = module_path.split('.')[1] if 'apps' in module_path else module_path.split('.')[0]
        # Con el nombre de la aplicación y la acción, construye el permiso requerido
        required_permission = f"{app_label}.{action}"

        return request.user.has_perm(required_permission)
