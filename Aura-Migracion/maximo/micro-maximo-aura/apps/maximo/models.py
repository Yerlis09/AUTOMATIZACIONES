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

    Campos principales:
        id (AutoField): Identificador único de la fila (clave primaria).
        semana (TextField): Identificador de la semana.
        year (IntegerField): Año correspondiente a la semana.
        week (IntegerField): Número de la semana.
        eutrancellfdd (TextField): Nombre de la celda LTE.
        semanaeutrancellfdd (TextField): Identificador combinado de semana y celda.
        users_rrconnected_avg (FloatField): Promedio de usuarios conectados.
        trafficdl_data_avg_ (FloatField): Promedio de tráfico de datos en downlink.
        num_throughputuserdl_data (FloatField): Numerador para throughput de usuario DL.
        den_throughputuserdl_data (FloatField): Denominador para throughput de usuario DL.
        tot_throughputuserdl_data (FloatField): Total throughput de usuario DL.
        num_throughputcell_dl (FloatField): Numerador para throughput de celda DL.
        den_throughputcell_dl (FloatField): Denominador para throughput de celda DL.
        throughputcell_dl_mbps (FloatField): Throughput de celda DL en Mbps.
        prb_dl_avail (FloatField): PRB disponibles en DL.
        prb_dl_used (FloatField): PRB usados en DL.
        traffic_dl_256qam (FloatField): Tráfico DL con modulación 256QAM.
        traffic_dl_64qam (FloatField): Tráfico DL con modulación 64QAM.
        traffic_dl_16qam (FloatField): Tráfico DL con modulación 16QAM.
        traffic_dl_qpsk (FloatField): Tráfico DL con modulación QPSK.
        cl_sm_1, cl_sm_2 (IntegerField): Contadores de clase de servicio.
        cl_sm_3, cl_sm_4 (FloatField): Métricas adicionales de clase de servicio.
        cqi (FloatField): Indicador de calidad de canal.
        interf_pwr (FloatField): Potencia de interferencia.
        banda (TextField): Banda de frecuencia.
        bw (IntegerField): Ancho de banda.
        banda_bw (TextField): Banda y ancho de banda combinados.
        highband (FloatField): Indicador de banda alta.
        carga_trafico (FloatField): Carga de tráfico.
        carga_usuarios_ (FloatField): Carga de usuarios.
        carga_total (FloatField): Carga total.
        alta_carga (IntegerField): Indicador de alta carga.
        bajo_throughput (IntegerField): Indicador de bajo throughput.
        alta_carga__bajo_th (IntegerField): Indicador combinado de alta carga y bajo throughput.
        centro_poblado (TextField): Centro poblado asociado.
        area_metropolitana (TextField): Área metropolitana asociada.
        id_regional (TextField): Identificador regional.
        vendor (TextField): Proveedor.
        departamentos (TextField): Departamento.
        sector (IntegerField): Sector.
        create_date: Fecha de cargue.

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
