# Diccionario con los valores de RadioMap y Color para cada tecnología y banda
# Mapeo común nivel → color

power_ranges_aura = {
    1: "No se garantiza, RSRP(dBm) < -115, RSCP(dBm) < -110",
    2: "Deficiente, -115 <= RSRP(dBm) < -110, -110 <= RSCP(dBm) < -105",
    3: "Regular, -110 <= RSRP(dBm) < -100, -105 <= RSCP(dBm) < -95",
    4: "Bueno, -100 <= RSRP(dBm) < -90, -95 <= RSCP(dBm) < -85",
    5: "Excelente, RSRP(dBm) >= -90, RSCP(dBm) >= -85",
}

sector_cfg_hex = {
    "LTE": {
        "AWS": [75, "#FFA500"],  # orange
        "1900": [70, "#FFFF00"],  # yellow
        "850": [65, "#008000"],  # green
        "700": [60, "#FF0000"],  # red
    },
    "UMTS": {
        "1900": [75, "#0000FF"],  # blue
        "850": [60, "#008000"],  # green
    },
}

# Variables Cobertura
RADIO = 5  # Radio en kilometros para cálculo de sitios cercanos e imagen de predicción
RADIO_PRED = 30  # Radio en kilometros para cálculo de predicción
