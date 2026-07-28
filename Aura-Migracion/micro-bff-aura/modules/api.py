"""api module."""
import requests
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from modules.crypto import decrypt_data


class AuraAPI:
    """Aura API client."""
    def __init__(self, base_url: str, headers: dict = {}):
        self.base_url = base_url
        self.headers = headers

    def decrypt_body(self, body: dict):
        """Desencripta el cuerpo de la respuesta de la API."""
        decrypted_body = {}
        for key, value in body.items():
            if isinstance(value, str):
                try:
                    decrypted_body[key] = decrypt_data(value)
                except Exception:
                    raise ValidationError(f'La key {key} no esta encriptada')
            else:
                decrypted_body[key] = value
        return decrypted_body
    
    def encrypt_selected(self, payload: dict, keys_to_encrypt={'username','fullname','email'}) -> dict:
        out = {}
        for k, v in payload.items():
            if k in keys_to_encrypt and isinstance(v, (str, int, float, dict, list, bytes)):
                out[k] = decrypt_data(v)
            else:
                out[k] = v
        return out


    def handle_endpoints(self, endpoint: str = '', data: dict | None = None):
        """Maneja los endpoints del Login."""
        handler = self.endpoints.get(endpoint)
        if not handler:
            raise ValueError(f"Endpoint '{endpoint}' not found in LoginAPI.")
        return self.post(handler, data)

    def create_response(self, data: dict, status_code: int):
        """Crea una respuesta de la API."""
        try:
            response = {
                'code': status_code,
                'data': data,
            }
            if status_code not in (200, 201, 202, 204):
                response['error'] = data.get('error', 'Error en la solicitud')
                response['details'] = data
                response.pop('data')
                print("entro al error", response)
            print("response final", response)
            return Response(response)
        except Exception as e:
            print("entro al except create response", e)
            return Response({'error': str(e)}, status=500)

    def parse_files_body(self, body: dict):
        """Convierte los datos del cuerpo en un formato adecuado para archivos."""
        files = {}
        data = {}
        for key, value in body.items():
            if not isinstance(value, str):
                files[key] = (value.name, value.file, value.content_type)
            else:
                data[key] = value
        return files, data

    def get(self, endpoint: str, params: dict | list | None = None, headers: dict | None = None):
        """Realiza una solicitud GET a la API de Aura."""
        url = f"{self.base_url}/{endpoint}"
        response = requests.get(url, params=params, headers=headers or self.headers)
        try:
            response_data = response.json()
        except ValueError:
            response_data = {'raw_message': response.text}
        return response.status_code, response_data

    def post(self, endpoint: str, data: dict | None = None, files: dict | None = None, headers: dict | None = None):
        """Realiza una solicitud POST a la API de Aura."""
        url = f"{self.base_url}/{endpoint}"
        try:
            if files or files == {}:
                headers = dict(headers or self.headers)
                headers.pop('Content-Type')  # Remueve el Content-Type para que requests maneje los archivos
                response = requests.post(url, data=data, files=files, headers=headers or self.headers, timeout=(10, 1500))  # connect timeout 10s, read timeout 600s
            else:
                response = requests.post(url, json=data, headers=headers or self.headers, timeout=30)
                print("response post", response, "url", url, "data", data)
            response_data = response.json()
        except ValueError:
            response_data = {'raw_message': response.text}
        except requests.exceptions.Timeout:
            return Response(
                {"detail": "Upstream service timed out."},
                status=status.HTTP_504_GATEWAY_TIMEOUT,
            )
        except requests.exceptions.ConnectionError:
            response_data = {'error': 'Servicio no disponible'}
            return self.create_response(response_data, 408)
        except requests.exceptions.ReadTimeout:
            response_data = {'error': 'Tiempo de espera agotado'}
            return self.create_response(response_data, 408)
        return self.create_response(response_data, response.status_code)


class LoginAPI(AuraAPI):
    """Login API client."""
    base_route = 'api/'
    endpoints = {
        'token': base_route + 'token/',
        'refresh': base_route + 'token/refresh/',
    }

    @property
    def get_endpoints(self):
        """Devuelve los endpoints de la API de Login."""
        return self.endpoints

    def handle_endpoints(self, endpoint: str = '', data: dict | None = None):
        """Maneja los endpoints del Login."""
        handler = self.endpoints.get(endpoint)
        if not handler:
            raise ValueError(f"Endpoint '{endpoint}' no encontrado en Login API.")
        return self.post(handler, data)


class SocAPI(AuraAPI):
    """SOC API client."""
    base_route = 'soc/api/'
    endpoints = {
        'get_details': base_route + 'details/',
        'get_cells_data': base_route + 'cells/',
        'get_summary': base_route + 'summary/',
        'get_device_events': base_route + 'device_events/',
    }

    @property
    def get_endpoints(self):
        """Devuelve los endpoints de la API de SOC."""
        return self.endpoints

    def handle_endpoints(self, endpoint, data):
        """Maneja los endpoints de SOC."""
        handler = self.endpoints.get(endpoint)
        if not handler:
            raise ValueError(f"Endpoint '{endpoint}' no encontrado en SOC API.")
        data = self.decrypt_body(data)
        return self.post(handler, data)


class RemedyAPI(AuraAPI):
    """Remedy API client."""
    base_route = 'remedy/api/incident/'
    post_endpoints = {
        'get_incident_info_view': base_route + 'info/',
        'summarize_incident_info_view': base_route + 'summary/',
        'get_incident_status_view': base_route + 'status/',
    }
    put_endpoints = {
        'add_note_to_incident_view': base_route + 'note/',
        'resolve_incident_view': base_route + 'resolve/',
    }

    @property
    def endpoints(self):
        """Devuelve los endpoints de la API de Remedy."""
        return {**self.post_endpoints, **self.put_endpoints}

    def handle_endpoints(self, endpoint, data):
        """Maneja los endpoints de Remedy."""
        handler = self.endpoints.get(endpoint)
        if not handler:
            raise ValueError(f"Endpoint '{endpoint}' no encontrado en Remedy API.")
        data = self.decrypt_body(data)
        if endpoint in self.put_endpoints:
            return self.put(handler, data)
        return self.post(handler, data)


class MaximoAPI(AuraAPI):
    """Maximo API client."""
    base_route = 'maximo/api/'
    endpoints = {
        'get_maximo_info_inc_view': base_route + 'incidents/',
        'get_acbt_view': base_route + 'acbt/',
    }

    @property
    def get_endpoints(self):
        """Devuelve los endpoints de la API de Maximo."""
        return self.endpoints

    def handle_endpoints(self, endpoint, data):
        """Maneja los endpoints de Maximo."""
        handler = self.endpoints.get(endpoint)
        if not handler:
            raise ValueError(f"Endpoint '{endpoint}' no encontrado en Maximo API.")
        return self.post(handler, data)


class ImsAPI(AuraAPI):
    """IMS API client."""
    base_route = 'ims/api/'
    endpoints = {
        'summary': base_route + 'summary/',
    }

    @property
    def get_endpoints(self):
        """Devuelve los endpoints de la API de IMS."""
        return self.endpoints

    def handle_endpoints(self, endpoint, data):
        """Maneja los endpoints de IMS."""
        handler = self.endpoints.get(endpoint)
        if not handler:
            raise ValueError(f"Endpoint '{endpoint}' no encontrado en Ims API.")
        data = self.decrypt_body(data)
        return self.post(handler, data)


class CoverageAPI(AuraAPI):
    """Coverage API client."""
    base_route = 'coverage/api/'
    endpoints = {
        'coverage_process': base_route + 'process/',
    }

    @property
    def get_endpoints(self):
        """Devuelve los endpoints de la API de Coverage."""
        return self.endpoints

    def handle_endpoints(self, endpoint, data):
        """Maneja los endpoints de Coverage."""
        handler = self.endpoints.get(endpoint)
        files, data = self.parse_files_body(data)
        if not handler:
            raise ValueError(f"Endpoint '{endpoint}' no encontrado en Coverage API.")
        return self.post(handler, files=files, data=data)

class LogAPI(AuraAPI):
    """Log API client."""
    base_route = 'process/api/'
    endpoints = {
        'create_log': base_route + 'log/',
    }

    @property
    def get_endpoints(self):
        """Devuelve los endpoints de la API de Log."""
        return self.endpoints

    def handle_endpoints(self, endpoint, data):
        """Maneja los endpoints de Log."""
        print("entro al handle log api")
        try:
            handler = self.endpoints.get(endpoint)
            if not handler:
                print("entro al error")
                raise ValueError(f"Endpoint '{endpoint}' no encontrado en Log API.")
            data = self.encrypt_selected(data)
            print("entro al log", data)
            return self.post(handler, data)
        except ValueError as error:
            print("entro al except", error)
            return Response({'error': str(error)}, status=400)