"""BFF serializers."""
from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    """Serializer para el login."""
    username = serializers.CharField(max_length=255)
    password = serializers.CharField(max_length=255, write_only=True)


class RefreshTokenSerializer(serializers.Serializer):
    """Serializer para el refresh token."""
    refresh_token = serializers.CharField(max_length=255, write_only=True)


class SocSerializer(serializers.Serializer):
    """Serializer para SOC."""
    COMPLAINT_SCENE_CHOICES = [
        ('1', 'Voice'),
        ('2', 'Network Registration'),
        ('3', 'SMS'),
        ('4', 'Data'),
        ('8', 'Facebook'),
        ('21', 'YouTube'),
        ('23', 'Instagram'),
        ('24', 'WhatsApp'),
        ('25', 'Netflix'),
    ]
    COMPLAINT_DIMENSION_CHOICES = [
        ('0', 'Failure Analysis'),
        ('1', 'Network Analysis'),
        ('2', 'Device Analysis'),
        ('3', 'OTT Analysis'),
    ]
    msisdn = serializers.RegexField(regex=r'^(3\d{9}|60\d{8})$')
    complaint_scene = serializers.ChoiceField(choices=COMPLAINT_SCENE_CHOICES)
    complaint_dimension = serializers.ChoiceField(choices=COMPLAINT_DIMENSION_CHOICES, default='0')


class RemedyGeneralSerializer(serializers.Serializer):
    """Serializer para Remedy."""
    incident = serializers.CharField()


class RemedyAddNoteSerializer(RemedyGeneralSerializer):
    """Serializador para agregar una nota a un incidente de Remedy."""
    note = serializers.CharField()


class RemedyResolveIncidentSerializer(RemedyGeneralSerializer):
    """Serializador para resolver incidentes de Remedy."""
    REASON_CHOICES = (
        ("Seg. de cliente necesario", "Customer Follow-Up Required"),
        ("Resolución autom. notificada", "Automated Resolution Reported"),
        ("Solucionado con Optimización", "Solved with Optimization"),
        ("Proyecto Requerido", "Project Required"),
        ("Futura mejora", "Future Enhancement"),
        ("Acción adicional innecesaria", "No Further Action Required"),
    )
    STATUS_CHOICES = (
        ("Cerrado", "Closed"),
        ("Asignado", "Assigned"),
        ("Cancelado", "Cancelled"),
        ("En curso", "In Progress"),
        ("Resuelto", "Resolved"),
    )
    resolution_note = serializers.CharField()
    reason = serializers.ChoiceField(choices=REASON_CHOICES)
    status = serializers.ChoiceField(choices=STATUS_CHOICES)


class MaximoIncidentSerializer(serializers.Serializer):
    """Serializer para validar las estaciones base de Maximo."""
    cinums = serializers.ListField(child=serializers.CharField())


class MaximoACBTSerializer(serializers.Serializer):
    """Serializer para para validar las estaciones base de voz y datos de Maximo."""
    cinums_voz = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=True,
        required=False
    )
    cinums_datos = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=True,
        required=False
    )


class ImsSerializer(serializers.Serializer):
    """Serializer para IMS."""
    cel_number = serializers.RegexField(regex=r'^(3\d{9}|60\d{8})$')


class CoverageSerializer(serializers.Serializer):
    """Serializer para Coverage."""
    file = serializers.FileField(required=False)
    tech_list = serializers.ListField(
        child=serializers.CharField(), 
        required=False, 
        allow_empty=True
    )
    latitude = serializers.FloatField(required=False, allow_null=True)
    longitude = serializers.FloatField(required=False, allow_null=True)

ALLOWED_SERVICE_IDS = {1, 2, 3, 4, 5}
class LogLoginCreateSerializer(serializers.Serializer):
    """Payload to create a login log entry."""
    service_id = serializers.ChoiceField(choices=sorted(ALLOWED_SERVICE_IDS))
    records    = serializers.IntegerField(min_value=0)
    username   = serializers.CharField(max_length=128)
    fullname   = serializers.CharField(max_length=128, allow_blank=True)
    incident   = serializers.CharField(max_length=255)
    email      = serializers.EmailField()