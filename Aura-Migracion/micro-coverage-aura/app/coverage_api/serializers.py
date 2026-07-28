# serializers.py

from rest_framework import serializers


class CoverageInputSerializer(serializers.Serializer):
    file = serializers.FileField(required=False)
    tech_list = serializers.JSONField(required=False)
    latitude = serializers.FloatField(required=False)
    longitude = serializers.FloatField(required=False)

    VALID_TECHS = {"NR", "UNIRED", "LTE", "UMTS"}

    def validate_tech_list(self, value):
        # Asegura que venga como lista de strings
        if value is None:
            return value
        if not isinstance(value, list) or not all(
            isinstance(item, str) for item in value
        ):
            raise serializers.ValidationError(
                "tech_list debe ser una lista de cadenas de texto."
            )
        if not value:
            raise serializers.ValidationError(
                "La lista tech_list no puede estar vacía."
            )

        found = set(value) & self.VALID_TECHS
        if not found:
            raise serializers.ValidationError(
                f"Ninguna tecnología encontrada en tech_list; se esperaban al menos una de {sorted(self.VALID_TECHS)}."
            )
        return value

    def validate_file(self, file):
        if not file.name.endswith((".csv", ".xls", ".xlsx")):
            raise serializers.ValidationError("Formato de archivo inválido.")
        if file.size > 5 * 1024 * 1024:  # 5 MB límite
            raise serializers.ValidationError("El archivo es demasiado grande.")
        return file

    def validate(self, data):
        file = data.get("file")
        tech_list = data.get("tech_list")
        latitude = data.get("latitude")
        longitude = data.get("longitude")

        if file:
            if not tech_list:
                raise serializers.ValidationError(
                    {"tech_list": "Este campo es obligatorio si se envía un archivo."}
                )
        if tech_list and not file:
            raise serializers.ValidationError(
                {"file": "Debe enviar el archivo si envía tech_list."}
            )

        if not file and not tech_list:
            if latitude is None or longitude is None:
                raise serializers.ValidationError(
                    "Debe enviar coordenadas latitude y longitude."
                )
        return data
