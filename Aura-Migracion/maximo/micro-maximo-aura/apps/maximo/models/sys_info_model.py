"""Metodo para obtener credenciales desde la base de datos."""

from django.db import models


class SysInfo(models.Model):
    """
    Modelo Django que representa la tabla cab.'sys_info' en la base de datos,
    utilizada para almacenar información sensible de distintas aplicaciones.
        rowid (AutoField): Identificador único de la fila (clave primaria).
        credential_name (CharField): Nombre de la credencial.
        value_encrypt (TextField): Valor cifrado de la credencial.
        create_date (DateField): Fecha de creación del registro.
        is_active (BooleanField): Indica si la credencial está activa o no.
    Meta:
        managed (bool): Indica que el modelo no es gestionado por Django.
        db_table (str): Nombre de la tabla en la base de datos ('cab"."sys_info').
    Métodos:
        __str__(): Retorna una representación legible de la instancia,
        mostrando el nombre de la credencial y su valor cifrado.
    """

    rowid = models.AutoField(primary_key=True, auto_created=True)
    platform = models.CharField(max_length=50, null=False)
    credential_name = models.CharField(max_length=100, null=False)
    value_encrypt = models.TextField(null=False)
    create_date = models.DateField(null=True)
    is_active = models.BooleanField(null=True)

    class Meta:
        managed = False
        db_table = 'cab"."sys_info'

    def __str__(self):
        return f"{self.credential_name} - {self.value_encrypt}"
