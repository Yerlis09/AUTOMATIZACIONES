import requests

try:
    response = requests.get("https://orquestador-remedy-prod.telefonicawebsites.co", timeout=5)
    print("Status:", response.status_code)
    print("Response:", response.text)
except Exception as e:
    print("Error al conectar:", e)