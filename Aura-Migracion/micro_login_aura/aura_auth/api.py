"""Aura Auth api module."""
import requests
import logging

from rest_framework import exceptions


def get_api_token(auth: dict) -> str:
    """
    Consume y obtiene el token de la API de OCP de autenticación.

    Args:
        auth (dict): Las credenciales y URL del endpoint de autenticación.

    Returns:
        str: El token de acceso si la autenticación es exitosa, Raise en caso contrario.
    """
    try:
        form_data = {
            'grant_type': (None, auth['GRANT_TYPE']),
            'client_id': (None, auth['CLIENT_ID']),
            'client_secret': (None, auth['CLIENT_SECRET']),
            'scope': (None, auth['SCOPE']),
            'channel': (None, auth['CHANNEL'])
        }
        response = requests.post(auth['TOKEN_API'], files=form_data)
        response.raise_for_status()
        return response.json().get('access_token')
    except (requests.RequestException, KeyError) as error:
        logging.error("No: %s", error)
        raise exceptions.AuthenticationFailed(error) from error


def get_ocp_user_scopes(username: str, password: str, token: str, auth: dict) -> dict:
    """
    Get user profile from ops using username and password.

    Args:
        username (str): El usuario para autenticación.
        password (str): La contraseña.
        token (str): El token de acceso para la autenticación.
        auth_url (dict): La URL del endpoint y llaves de autenticación.

    Returns:
        dict: El perfil del usuario y sus grupos si la autenticación es exitosa,
            Raise en caso contrario.
    """
    try:
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        data = {
            'username': username,
            'password': password
        }
        response = requests.post(auth.get('USER_API'), data=data, headers=headers)
        response.raise_for_status()
        response_json = response.json()
        if response_json.get('serviceResponse', {}).get('code') in [200, 404]:
            groups = response_json['serviceResponse'].get('message', {}).get('groups', [])
            user = response_json['serviceResponse'].get('message', {}).get('user', {})
            return {
                'groups': groups,
                'user': user,
                'username': response_json['serviceResponse'].get('username')
            }, response_json.get('serviceResponse', {}).get('code')
        else:
            logging.error("Authenticación fallida: %s", 
                          response_json.get('serviceResponse', {}).get('message', 'Unknown error'))
            raise exceptions.AuthenticationFailed("Authenticación fallida")
    except requests.RequestException as error:
        logging.error("No: %s", error)
        raise exceptions.AuthenticationFailed(error) from error
