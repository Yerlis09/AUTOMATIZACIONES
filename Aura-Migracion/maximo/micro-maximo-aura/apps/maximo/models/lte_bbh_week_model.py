from django.db import models


class LteBbhWeekManager(models.Manager):
    def consultar_acbt_info(self, cells):
        """
        Retorna un queryset con los registros ACBT filtrados por lista de celdas.
        """
        return (
            self.get_queryset()
            .filter(eutrancellfdd__in=cells)
            .values(
                "week",
                "eutrancellfdd",
                "users_rrconnected_avg",
                "throughputcell_dl_mbps",
                "prb_dl_avail",
                "prb_dl_used",
                "cqi",
                "banda_bw",
                "alta_carga",
                "bajo_throughput",
                "alta_carga_bajo_th",
            )
        )


class LteBbhWeek(models.Model):
    """
    Modelo Django que representa la tabla cab.'lte_bbh_week' en la base de datos.
    Almacena información semanal sobre el rendimiento de la red LTE, incluyendo métricas
    de tráfico, usuarios, throughput, modulación, carga y localización.
    Meta:
        managed (bool): Indica que el modelo no es gestionado por Django.
        db_table (str): Nombre de la tabla en la base de datos ('cab"."lte_bbh_week').

    Métodos:
        __str__(): Retorna una representación legible de la instancia,
        mostrando la semana, año, número de semana, celda y semana-celda.
    """

    id = models.AutoField(primary_key=True)
    semana = models.TextField(null=False)
    year = models.IntegerField(null=False)
    week = models.IntegerField(null=False)
    eutrancellfdd = models.TextField(null=True)
    semanaeutrancellfdd = models.TextField(null=True)
    users_rrconnected_avg = models.FloatField(null=True)
    trafficdl_data_avg = models.FloatField(null=True, db_column="trafficdl_data_avg_")
    num_throughputuserdl_data = models.FloatField(null=True)
    den_throughputuserdl_data = models.FloatField(null=True)
    tot_throughputuserdl_data = models.FloatField(null=True)
    num_throughputcell_dl = models.FloatField(null=True)
    den_throughputcell_dl = models.FloatField(null=True)
    throughputcell_dl_mbps = models.FloatField(null=True)
    prb_dl_avail = models.FloatField(null=True)
    prb_dl_used = models.FloatField(null=True)
    traffic_dl_256qam = models.FloatField(null=True)
    traffic_dl_64qam = models.FloatField(null=True)
    traffic_dl_16qam = models.FloatField(null=True)
    traffic_dl_qpsk = models.FloatField(null=True)
    cl_sm_1 = models.IntegerField(null=True)
    cl_sm_2 = models.IntegerField(null=True)
    cl_sm_3 = models.FloatField(null=True)
    cl_sm_4 = models.FloatField(null=True)
    cqi = models.FloatField(null=True)
    interf_pwr = models.FloatField(null=True)
    banda = models.TextField(null=True)
    bw = models.IntegerField(null=True)
    banda_bw = models.TextField(null=True)
    highband = models.FloatField(null=True)
    carga_trafico = models.FloatField(null=True)
    carga_usuarios = models.FloatField(null=True, db_column="carga_usuarios_ ")
    carga_total = models.FloatField(null=True)
    alta_carga = models.IntegerField(null=True)
    bajo_throughput = models.IntegerField(null=True)
    alta_carga_bajo_th = models.IntegerField(null=True, db_column="alta_carga__bajo_th")
    centro_poblado = models.TextField(null=True)
    area_metropolitana = models.TextField(null=True)
    id_regional = models.TextField(null=True)
    vendor = models.TextField(null=True)
    departamentos = models.TextField(null=True)
    sector = models.IntegerField(null=True)
    create_date = models.DateField(null=True)

    objects = LteBbhWeekManager()  # asignación del manage

    class Meta:
        managed = False
        db_table = 'cab"."lte_bbh_week'
        verbose_name = "Registro Semanal LTE"
        verbose_name_plural = "Registros Semanales LTE"

    def __str__(self):
        return f"{self.semana} - {self.year} - {self.week} - {self.eutrancellfdd} - {self.semanaeutrancellfdd}"
