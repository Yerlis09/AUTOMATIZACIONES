# micro_remedy_aura/utils/validators.py
import re

from rest_framework import serializers


def validate_incident_format(value: str) -> str:
    """
    Valida que el valor dado coincida con el formato esperado de incidente.
    El formato debe comenzar con 'INC' seguido exactamente de 12 dígitos (por ejemplo, 'INC123456789012').
    Si el valor no coincide con este formato, se lanza serializers.ValidationError.
    Args:
        value (str): El identificador de incidente a validar.
    Returns:
        str: El identificador de incidente validado.
    Raises:
        serializers.ValidationError: Si el valor no cumple con el formato requerido.
    """

    if not re.match(r"^INC\d{12}$", value):
        raise serializers.ValidationError("Incidente inválido")
    return value
