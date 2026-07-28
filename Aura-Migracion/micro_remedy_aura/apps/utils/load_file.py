import json


def load_fixture(filename):
    """
    Carga y devuelve el contenido de un archivo de datos de prueba (fixture) en formato JSON.

    Parámetros:
        filename (str): Nombre del archivo de fixture a cargar, ubicado en 'apps/remedy/test/fixtures/'.

    Retorna:
        dict: Contenido del archivo JSON cargado como un diccionario de Python.

    Lanza:
        FileNotFoundError: Si el archivo especificado no existe.
        json.JSONDecodeError: Si el archivo no contiene un JSON válido.
    """
    with open(f"apps/remedy/test/fixtures/{filename}", "r", encoding="utf-8") as f:
        return json.load(f)
