"""SOC models."""
from django.db import models


class MapperInventory(models.Model):
    """Mapper Inventory Model."""
    cell_id = models.IntegerField()
    cinum = models.CharField(max_length=50)
    mtx_site_id = models.CharField(max_length=50, primary_key=True)
    nombre = models.CharField(max_length=150)
    tecnologia = models.CharField(max_length=20)

    class Meta:
        """Meta options for MapperInventory."""
        managed = False
        db_table = 'inventario"."mapper_nacional'

    @property
    def cell_name(self) -> str:
        """Returns the cell ID as a string."""
        return f"{self.mtx_site_id} - {self.nombre}"
