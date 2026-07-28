"""SOC serializers."""
from rest_framework import serializers


class SocSerializer(serializers.Serializer):
    """Serializer for SOC data."""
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

    msisdn = serializers.RegexField(
        regex=r'^(3\d{9}|60\d{8})$',
        error_messages={
            'invalid': 'El msisdn es invalido.'
        })
    complaint_scene = serializers.ChoiceField(choices=COMPLAINT_SCENE_CHOICES)
    complaint_dimension = serializers.ChoiceField(choices=COMPLAINT_DIMENSION_CHOICES, default='0')
