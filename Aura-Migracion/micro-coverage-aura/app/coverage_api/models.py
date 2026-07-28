# pylint: disable=no-member
"""Metodo para obtener info de la bd"""

import logging

from django.contrib.gis.db.models import PointField

# miapp/models.py
from django.db import connection, models
from django.db.models.functions import Cast


class MapperNacionalModel(models.Model):
    """
    Modelo que representa el mapeo nacional de sitios y sectores de telecomunicaciones.
    Campos:
        mtx_site_id (TextField): Identificador del sitio en la matriz.
        sitio (TextField): Nombre o identificador del sitio.
        sector (TextField): Identificador del sector.
        nombre (TextField): Nombre descriptivo del sector o sitio.
        tecnologia (TextField): Tecnología utilizada (ej. 4G, 5G).
        banda (TextField): Banda de frecuencia.
        latitud (FloatField): Latitud geográfica del sitio.
        longitud (FloatField): Longitud geográfica del sitio.
        altura_snm (TextField): Altura sobre el nivel del mar.
        azimut_sector (FloatField): Azimut del sector.
        beam_width (TextField): Ancho de haz de la antena.
        centro_radiacion (TextField): Centro de radiación de la antena.
        tilt_mecanico (TextField): Tilt mecánico de la antena.
        tilt_electrico (TextField): Tilt eléctrico de la antena.
        vendor (TextField): Proveedor del equipo.
        pci (TextField): Physical Cell Identity.
        scrcode (FloatField): Código SCR.
        arfcn (FloatField): Número absoluto de canal de radiofrecuencia.
        estado (TextField): Estado del sitio o sector.
        id_regional (TextField): Identificador regional.
        depto (TextField): Departamento.
        munic (TextField): Municipio.
        cod_ubicacion (TextField): Código de ubicación.
    Métodos:
        __str__(): Retorna la representación en cadena del objeto.
        get_mapper_nacional_list(tech):
            Obtiene una lista de sectores filtrados por tecnología,
            solo aquellos con sector numérico menor a 100 y que no contengan '_558' en el sitio.
            El resultado es ordenado por 'mtx_site_id' y se retorna como una lista de diccionarios.
    """

    mtx_site_id = models.TextField()
    sitio = models.TextField()
    sector = models.TextField()
    nombre = models.TextField()
    tecnologia = models.TextField()
    banda = models.TextField()
    latitud = models.FloatField()
    longitud = models.FloatField()
    altura_snm = models.TextField()
    azimut_sector = models.FloatField()
    beam_width = models.TextField()
    centro_radiacion = models.TextField()
    tilt_mecanico = models.TextField()
    tilt_electrico = models.TextField()
    vendor = models.TextField()
    pci = models.TextField()
    scrcode = models.FloatField()
    arfcn = models.FloatField()
    estado = models.TextField()
    id_regional = models.TextField()
    depto = models.TextField()
    munic = models.TextField()
    cod_ubicacion = models.TextField()
    geom = PointField(srid=4326)

    class Meta:
        managed = False
        db_table = 'inventario"."mapper_nacional_update'

    def __str__(self):
        return super().__str__()

    @classmethod
    def get_mapper_nacional_list(self, tech):
        # Hacemos el cast a entero en la propia capa ORM
        qs = (
            self.objects
            # filtro por tecnologia → usa índice sobre tecnologia
            .filter(tecnologia=tech)
            # regex para quedarnos solo con sectores estrictamente numéricos → parte del índice funcional
            .filter(sector__regex=r"^[0-9]+$")
            # casteo para poder comparar numéricamente → parte del índice funcional
            .annotate(sector_int=Cast("sector", models.IntegerField()))
            .filter(sector_int__lt=100)
            # excluir sitio que contenga '_558' → parte del índice funcional
            .exclude(sitio__contains="_558")
            # orden para determinismo (y porque antes lo usabas)
            .order_by("mtx_site_id")
            .values(
                "mtx_site_id",
                "sitio",
                "sector",
                "nombre",
                "tecnologia",
                "banda",
                "latitud",
                "longitud",
                "altura_snm",
                "azimut_sector",
                "beam_width",
                "centro_radiacion",
                "tilt_mecanico",
                "tilt_electrico",
                "pci",
                "arfcn",
                "estado",
                "depto",
                "munic",
                "cod_ubicacion",
            )
        )
        #  Lo recorremos en chunks para no saturar memoria ni bloqueos
        return list(qs.iterator(chunk_size=500))


def get_nearest_site_by_tech_and_coverage(geogs, tech, name_table):
    """
    Obtiene el sitio más cercano o el nivel de cobertura para una lista de coordenadas y tecnología específica.

    Args:
        coords_list (list): Lista de diccionarios con las coordenadas (latitud y longitud).
        tech (str): Tecnología para la consulta (por ejemplo, 'LTE', 'UMTS', 'NR').
        name_table (str): Nombre de la tabla para la consulta.
        tipo (str): Tipo de consulta ('nearest_site' o 'coverage').
    Returns:
        list: Lista de diccionarios con los resultados de la consulta.
    Raises:
        ValueError: Si no se pueden procesar las coordenadas.
    """
    try:
        # Dependiendo del tipo, se arma la consulta SQL
        if tech:
            sql = "SELECT * FROM inventario.get_nearest_site_by_tech(%s::geography[], %s);"
            params = [geogs, tech]
        else:
            sql = "SELECT * FROM inventario.get_coverage_level_for_points(%s::geography[], %s);"
            params = [geogs, name_table]
        # Ejecutar la consulta
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            # Obtener los nombres de las columnas
            cols = [col[0] for col in cursor.description]
            # Retornar los resultados como una lista de diccionarios
            return [dict(zip(cols, row)) for row in cursor.fetchall()]
    except ValueError as ve:
        logging.error(f"Error de validación en función SQL{sql}: {ve}")
        return []
    except Exception as e:
        logging.exception(f"Error en función SQL{sql}: {e}")
        return []
