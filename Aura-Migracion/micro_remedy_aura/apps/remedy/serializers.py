from rest_framework import serializers

from apps.utils import validators


class RemedyGeneralSerializer(serializers.Serializer):
    """
    Serializador para la información general de un incidente,
    validando la presencia de un ID de incidente.

    Campos:
        incident (CharField): Requerido. Identificador del incidente.
            - Mensajes de error:
                - "Debe especificar el ID del incidente." (blank)
                - "El ID del incidente es obligatorio." (null).
    """

    incident = serializers.CharField(
        allow_blank=False,
        error_messages={
            "blank": "You must specify the incident ID.",
            "null": "The incident ID is required.",
        },
        validators=[validators.validate_incident_format],
    )


class AddNoteSerializer(serializers.Serializer):
    """
    Serializador para agregar una nota a un incidente.

    Campos:
        incident (str): ID del incidente al que se agregará la nota. No puede estar vacío ni ser nulo.
        note (str): Contenido de la nota a agregar. No puede estar vacío ni ser nulo.

    Se proporcionan mensajes de error personalizados para valores vacíos o nulos en cada campo.
    """

    incident = serializers.CharField(
        allow_blank=False,
        error_messages={
            "blank": "You must specify the incident ID.",
            "null": "The incident ID is required.",
        },
        validators=[validators.validate_incident_format],
    )
    note = serializers.CharField(
        allow_blank=False,
        error_messages={
            "blank": "The note cannot be blank.",
            "null": "The note is required.",
        },
    )


class ResolveIncidentSerializer(serializers.Serializer):
    """
    Serializador para resolver incidentes.

    Campos:
        incident (CharField): ID del incidente a resolver. No puede estar vacío ni ser nulo.
        resolution_note (CharField): Nota que describe la resolución. No puede estar vacía ni ser nula.
        reason (CharField): Motivo de la resolución del incidente. No puede estar vacío ni ser nulo.

    Se proporcionan mensajes de error personalizados para valores vacíos o nulos en cada campo.
    """

    # Diccionario de traducción para los motivos de cierre de los incidentes
    status_reason = {
        "Seg. de cliente necesario": "Customer Follow-Up Required",
        "Resolución autom. notificada": "Automated Resolution Reported",
        "Solucionado con Optimización": "Solved with Optimization",
        "Proyecto Requerido": "Project Required",
        "Futura mejora": "Future Enhancement",
        "Acción adicional innecesaria": "No Further Action Required",
    }

    # Diccionario de traducción para los estados de los incidentes
    inc_status = {
        "Cerrado": "Closed",
        "Asignado": "Assigned",
        "Cancelado": "Cancelled",
        "En curso": "In Progress",
        "Resuelto": "Resolved",
    }
    incident = serializers.CharField(
        allow_blank=False,
        error_messages={
            "blank": "Debe especificar el ID del incidente.",
            "null": "El ID del incidente es obligatorio.",
        },
        validators=[validators.validate_incident_format],
    )
    resolution_note = serializers.CharField(
        allow_blank=False,
        error_messages={
            "blank": "Debe proporcionar una nota de resolución.",
            "null": "La nota de resolución es obligatoria.",
        },
    )
    reason = serializers.CharField(
        allow_blank=False,
        error_messages={
            "blank": "Debe indicar una razón para la resolución del incidente.",
            "null": "La razón es obligatoria.",
        },
    )

    status = serializers.CharField(
        allow_blank=False,
        error_messages={
            "blank": "Debe indicar un estado para la resolución del incidente.",
            "null": "El estado es obligatorio.",
        },
    )

    def validate_reason(self, value):
        """
        Valida que el motivo proporcionado para la resolución del incidente sea uno de los motivos permitidos
        definidos en el diccionario `status_reason` de la clase. Si el motivo no es válido, lanza una excepción
        con un mensaje que indica los motivos permitidos.

        Args:
            value (str): Motivo de resolución a validar.

        Raises:
            serializers.ValidationError: Si el motivo no es uno de los permitidos.

        Returns:
            str: El motivo validado si es correcto.
        """
        if value not in self.status_reason:
            raise serializers.ValidationError(
                f"The provided reason is not valid. It must be one of: {', '.join(self.status_reason.keys())}"
            )
        return value

    def validate_status(self, value):
        """Valida que el valor de estado proporcionado sea uno de los estados permitidos definidos en `self.inc_status`.
        Args:
            value (str): El estado a validar.
        Raises:
            serializers.ValidationError: Si el estado no es válido.
        Returns:
            str: El estado validado si es válido.
        Nota:
            Los estados válidos son: {', '.join(self.inc_status.keys())}
        """
        if value not in self.inc_status:
            raise serializers.ValidationError(
                f"The provided status is not valid. It must be one of: {', '.join(self.inc_status.keys())}"
            )
        return value

    def to_internal_value(self, data):
        """
        Sobrescribe el método para convertir los valores de 'status' y 'reason'
        de su representación en español a su equivalente en inglés, utilizando
        los diccionarios de traducción definidos en la clase.

        Args:
            data (dict): Datos de entrada recibidos por el serializer.

        Returns:
            dict: Datos validados y transformados con los valores en inglés para 'status' y 'reason'.
        """
        validated = super().to_internal_value(data)

        if validated["status"] in self.inc_status:
            validated["status"] = self.inc_status[validated["status"]]

        if validated["reason"] in self.status_reason:
            validated["reason"] = self.status_reason[validated["reason"]]

        return validated
