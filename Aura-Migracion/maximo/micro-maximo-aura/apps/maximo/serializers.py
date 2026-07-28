from rest_framework import serializers


class CINUMListSerializer(serializers.Serializer):
    """
    Serializer para validar una lista de CINUMs.

    Atributos:
        cinums (ListField): Lista de cadenas que representan los CINUMs.
            - No se permite que la lista esté vacía.
            - Mensaje de error personalizado si la lista es nula o vacía.

    Uso:
        Este serializer se utiliza para asegurar que se reciba una lista válida de CINUMs como entrada.
    """

    cinums = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=False,
        error_messages={
            "null": "Debe proporcionar una lista de CINUMs.",
            "empty": "La lista de CINUMs no puede estar vacía.",
        },
    )


class CINUMABListSerializer(serializers.Serializer):
    """
    Serializer para manejar listas de CINUMs de voz y datos.

    Atributos:
        cinums_voz (ListField): Lista opcional de CINUMs de voz. Puede estar vacía.
            Muestra un mensaje de error personalizado si el valor es nulo.
        cinums_datos (ListField): Lista opcional de CINUMs de datos. Puede estar vacía.
            Muestra un mensaje de error personalizado si el valor es nulo.
    """

    cinums_voz = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=True,
        required=False,
        error_messages={
            "null": "Debe proporcionar una lista de CINUMs de datos.",
        },
    )
    cinums_datos = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=True,
        required=False,
        error_messages={
            "null": "Debe proporcionar una lista de CINUMs de voz.",
        },
    )
