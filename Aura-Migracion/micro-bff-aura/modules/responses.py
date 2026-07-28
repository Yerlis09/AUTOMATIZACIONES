"""BFF response serializers."""
from rest_framework import serializers


class RoutesResponseSerializer(serializers.Serializer):
    """Serializer para las rutas de la API."""
    login = serializers.DictField(
        child=serializers.CharField(max_length=255, read_only=True))
    soc = serializers.DictField(
        child=serializers.CharField(max_length=255, read_only=True))
    remedy = serializers.DictField(
        child=serializers.CharField(max_length=255, read_only=True))
    maximo = serializers.DictField(
        child=serializers.CharField(max_length=255, read_only=True))
    ims = serializers.DictField(
        child=serializers.CharField(max_length=255, read_only=True))
    coverage = serializers.DictField(
        child=serializers.CharField(max_length=255, read_only=True))


class LoginResponseSerializer(serializers.Serializer):
    """Serializer de respuesta para el login."""
    refresh = serializers.CharField(max_length=255, read_only=True)
    access = serializers.CharField(max_length=255, read_only=True)
    access_token_type = serializers.CharField(default='Bearer', read_only=True)
    access_token_expires_in = serializers.IntegerField(default=600, read_only=True)
    access_token_expires_at = serializers.DateTimeField(read_only=True)
    scopes = serializers.ListField(child=serializers.CharField(max_length=50), read_only=True)


class RefreshTokenResponseSerializer(serializers.Serializer):
    """Serializer de respuesta para el refresh token."""
    access = serializers.CharField(max_length=255, read_only=True)


class SocDetailsSerializer(serializers.Serializer):
    """Serializer de respuesta para los detalles del SOC."""
    MNC = serializers.CharField(read_only=True)
    Roamingstatus = serializers.CharField(read_only=True)
    Devicemodel = serializers.CharField(read_only=True)
    Devicebrand = serializers.CharField(read_only=True)
    CauseDescription = serializers.CharField(read_only=True)
    Roamingoperator = serializers.CharField(read_only=True)
    IMSI = serializers.CharField(read_only=True)
    Begintime = serializers.CharField(read_only=True)
    Roamingdirection = serializers.CharField(read_only=True)
    Cell = serializers.CharField(read_only=True)
    Status = serializers.CharField(read_only=True)
    Failsceneid = serializers.CharField(read_only=True)
    PeerNumber = serializers.CharField(read_only=True)
    CI = serializers.CharField(read_only=True)
    Deviceswversion = serializers.CharField(read_only=True)
    IMEI = serializers.CharField(read_only=True)
    MCC = serializers.CharField(read_only=True)
    CallDuration = serializers.CharField(read_only=True)
    SAI_CGI_ECGI_DEC = serializers.CharField(read_only=True)
    DeviceOS = serializers.CharField(read_only=True)
    LAC = serializers.CharField(read_only=True)
    Accesstype = serializers.CharField(read_only=True)
    Endtime = serializers.CharField(read_only=True)
    Transaction = serializers.CharField(read_only=True)
    Cellname = serializers.CharField(read_only=True)
    statusforsrv = serializers.CharField(read_only=True)
    Roamingcountry = serializers.CharField(read_only=True)
    Apn = serializers.CharField(read_only=True)


class SocCellsSerializer(serializers.Serializer):
    """Serializer de respuesta para las celdas del SOC."""
    ACCESS_TYPE_CHOICES = [
        ('2G', '2G'),
        ('3G', '3G'),
        ('4G', '4G'),
        ('5G', '5G'),
    ]
    cell_id = serializers.IntegerField(read_only=True)
    CINUM = serializers.CharField(read_only=True)
    Cellname = serializers.CharField(read_only=True)
    Accesstype = serializers.ChoiceField(choices=ACCESS_TYPE_CHOICES, read_only=True)
    Cantidad = serializers.IntegerField(read_only=True)
    Total = serializers.IntegerField(read_only=True)


class SocSummarySerializer(serializers.Serializer):
    """Serializer de respuesta para el resumen del SOC."""
    ACCESS_TYPE_CHOICES = [
        ('2G', '2G'),
        ('3G', '3G'),
        ('4G', '4G'),
        ('5G', '5G'),
    ]
    Lasthappentime = serializers.CharField(read_only=True)
    FaultTimes = serializers.CharField(read_only=True)
    Causedescription = serializers.CharField(read_only=True)
    IMSI = serializers.CharField(read_only=True)
    Transaction = serializers.CharField(read_only=True)
    Firsthappentime = serializers.DateTimeField(read_only=True)
    Failsceneid = serializers.CharField(read_only=True)
    Accesstype = serializers.ChoiceField(choices=ACCESS_TYPE_CHOICES)


class DeviceSerializer(serializers.Serializer):
    """Serializer de respuesta para el dispositivo del SOC."""
    MSISDN = serializers.CharField(read_only=True)
    IMSI = serializers.CharField(read_only=True)
    Roaming = serializers.CharField(read_only=True)
    IMEI = serializers.CharField(read_only=True)
    DeviceModel = serializers.CharField(read_only=True)
    DeviceBrand = serializers.CharField(read_only=True)
    DeviceOS = serializers.CharField(read_only=True)
    DeviceMode = serializers.CharField(read_only=True)
    VoLTE = serializers.CharField(read_only=True)
    DeviceReplaceTime = serializers.CharField(read_only=True)
    DeviceReplace = serializers.CharField(read_only=True)
    OSChangeTime = serializers.CharField(read_only=True)
    OSChange = serializers.CharField(read_only=True)
    Type = serializers.CharField(read_only=True)
    Customer_Grade = serializers.CharField(source='Customer Grade', read_only=True)
    Prepaid = serializers.CharField(read_only=True)
    PRIMARY_OFFERING = serializers.CharField(source='PRIMARY OFFERING', read_only=True)
    CEI = serializers.CharField(read_only=True)


class EventSerializer(serializers.Serializer):
    """Serializer de respuesta para los eventos del SOC."""
    Counter = serializers.CharField(read_only=True)
    Value = serializers.CharField(read_only=True)
    unit = serializers.CharField(read_only=True)


class SocDeviceEventsSerializer(serializers.Serializer):
    """Serializer de respuesta para el dispositivo y eventos del SOC."""
    device = DeviceSerializer()
    events = EventSerializer(many=True)


class RemedyIncidentSerializer(serializers.Serializer):
    """Serializer para incidentes de Remedy."""
    status = serializers.CharField(read_only=True)
    detail = serializers.CharField(allow_null=True, read_only=True)
    data = serializers.DictField(read_only=True)


class RemedyAddResolveSerializer(serializers.Serializer):
    """Serializer de respuesta para incidentes de Remedy."""
    status = serializers.CharField(read_only=True)
    message = serializers.CharField(read_only=True)


class MaximoIncidentResponseSerializer(serializers.Serializer):
    """Serializer de respuesta para detalle de incidentes de Maximo."""
    Articulo = serializers.CharField(read_only=True)
    Ticket = serializers.CharField(read_only=True)
    Estado = serializers.CharField(read_only=True)
    Descripción = serializers.CharField(read_only=True)
    Fecha_Inicio = serializers.CharField(source='Fecha Inicio', read_only=True)
    Tipo = serializers.CharField(read_only=True)


class MaximoACBTResponseSerializer(serializers.Serializer):
    """Serializer de respuesta para alta carga bajo throughput de Maximo."""
    Semana = serializers.FloatField(read_only=True)
    Celda = serializers.CharField(read_only=True)
    Servidora = serializers.CharField(read_only=True)
    Users_RRC_Conn_Avg = serializers.FloatField(source='Users RRC Conn (Avg)', read_only=True)
    Tph_Cell_DL_Mbps = serializers.FloatField(source='Tph Cell DL (Mbps)', read_only=True)
    PRB_DL_Avail = serializers.FloatField(source='PRB DL Avail', read_only=True)
    PRB_DL_Used = serializers.FloatField(source='PRB DL Used', read_only=True)
    CQI = serializers.FloatField(read_only=True)
    Banda_BW = serializers.CharField(source='Banda-BW', read_only=True)
    AC_BT = serializers.BooleanField(source='AC-BT', read_only=True)
    BC_BT = serializers.BooleanField(source='BC-BT', read_only=True)


class ImsResponseSerializer(serializers.Serializer):
    """Serializer de respuesta para IMS."""
    estado_volte = serializers.CharField(read_only=True)
    valido  = serializers.BooleanField(read_only=True)
    ims = serializers.CharField(read_only=True)
    card_type = serializers.CharField(read_only=True)
    ue_register_at_ims = serializers.CharField(read_only=True)
    error = serializers.CharField(read_only=True, allow_null=True)


class CoverageResponseSerializer(serializers.Serializer):
    key = serializers.CharField(read_only=True)
    latitude = serializers.FloatField(read_only=True)
    longitude = serializers.FloatField(read_only=True)
    NR_coverage = serializers.CharField(read_only=True)
    NR_signal_level = serializers.CharField(read_only=True)
    NR_site_code = serializers.CharField(read_only=True)
    NR_site_name = serializers.CharField(read_only=True)
    NR_site_distance = serializers.FloatField(read_only=True)
    UNIRED_coverage = serializers.CharField(read_only=True)
    UNIRED_signal_level = serializers.CharField(read_only=True)
    UNIRED_site_code = serializers.CharField(read_only=True)
    UNIRED_site_name = serializers.CharField(read_only=True)
    UNIRED_site_distance = serializers.FloatField(read_only=True)
    UNIRED_deployment_month = serializers.CharField(read_only=True)
    LTE_coverage = serializers.CharField(read_only=True)
    LTE_signal_level = serializers.CharField(read_only=True)
    LTE_site_code = serializers.CharField(read_only=True)
    LTE_site_name = serializers.CharField(read_only=True)
    LTE_site_distance = serializers.FloatField(read_only=True)
    UMTS_coverage = serializers.CharField(read_only=True)
    UMTS_signal_level = serializers.CharField(read_only=True)
    UMTS_site_code = serializers.CharField(read_only=True)
    UMTS_site_name = serializers.CharField(read_only=True)
    UMTS_site_distance = serializers.FloatField(read_only=True)


class UseLogInSerializer(serializers.Serializer):
    service_id = serializers.IntegerField(read_only=True)
    records    = serializers.IntegerField(read_only=True)
    username   = serializers.CharField(read_only=True)
    fullname   = serializers.CharField(read_only=True)
    incident   = serializers.CharField(read_only=True)
    email      = serializers.EmailField(read_only=True)
