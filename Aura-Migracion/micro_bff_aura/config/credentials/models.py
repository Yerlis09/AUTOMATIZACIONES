"""Metodo para obtener credenciales desde la base de datos."""
from django.db import models
from config.utils.crypto_tool import decrypt


class SysInfo(models.Model):
    """
    Modelo para la tabla sys_info en la base de datos que
    contiene las credenciales de las aplicaciones.
    """
    credential_name = models.CharField(max_length=100, primary_key=True)
    platform = models.CharField(max_length=50)
    value = models.CharField(max_length=50)
    encrypted = models.TextField(null=True)

    class Meta:
        managed = False
        db_table = 'cab"."sys_info'

    def __str__(self):
        return f"{self.credential_name} - {self.encrypted}"


def get_db_credentials(platform: str) -> dict | None:
    """
    Consulta la tabla cab.sys_info para obtener las credenciales de Remedy.

    Prioriza el campo 'encrypted' (desencriptado vía función `decrypt`).

    Parameters:
        platform (str): Nombre de la plataforma para filtrar los registros.

    Returns:
        dict: Un diccionario con las siguientes claves:
            - user (str | None): Usuario de Remedy
            - password (str | None): Contraseña de Remedy
            - url_login (str | None): URL de autenticación Remedy
            - url_getinfo (str | None): URL para obtener info de incidentes
            - error (str | None): Mensaje de error si ocurre algún problema
    """
    credentials = SysInfo.objects.filter(platform=platform)  # pylint: disable=no-member
    if not credentials.exists():
        raise ValueError("La plataforma no existe en la base de datos")
    credentials_data = {
        reg.credential_name: decrypt(reg.encrypted) if reg.encrypted else reg.value
        for reg in credentials
    }
    return credentials_data
