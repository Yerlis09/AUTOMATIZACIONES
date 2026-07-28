"""Aura auth tests"""
from rest_framework.test import APIClient, APITestCase
from unittest.mock import patch
from django.contrib.auth.models import Group


class AuraAuthTest(APITestCase):
    """Pruebas generales de la api aura de autenticacion"""
    def setUp(self):
        """Iniciaiza los grupos de autenticacion"""
        self.client = APIClient()
        Group.objects.get_or_create(name='AuraUser')
        return super().setUp()

    @patch('aura_auth.serializers.get_ocp_user_scopes')
    def test_login(self, mock_get_ocp_user_scopes):
        """Prueba de login exitoso"""
        data = {
            "username": "testUserEncrypted",
            "password": "passwordEncrypted"
        }
        mock_get_ocp_user_scopes.return_value = {
            'groups': [
                "AuraUser"
            ],
            'user': {
                "name": "Test User",
                "email": "test.user@test.com"
            },
            'username': 'testUser'
        }, 200
        response = self.client.post('/api/token/', data)
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertIn('access', response_data)
        self.assertIn('refresh', response_data)
        self.assertIn('access_token_expires_in', response_data)
        self.assertIn('scopes', response_data)

    def test_api_error(self):
        """Prueba de error en la api de autenticacion"""
        data = {
            "username": "testUserEncrypted",
            "password": "passwordEncrypted"
        }
        response = self.client.post('/api/token/', data)
        self.assertEqual(response.status_code, 401)
        response_data = response.json()
        self.assertIn('500', response_data.get('detail', ''))
        self.assertIn('authentication-resource-management', response_data.get('detail', ''))

    @patch('aura_auth.serializers.get_ocp_user_scopes')
    def test_login_wrong_password(self, mock_get_ocp_user_scopes):
        """Prueba de error de contraseña con la api de autenticacion"""
        data = {
            "username": "testUserEncrypted",
            "password": "passwordWrong"
        }
        mock_get_ocp_user_scopes.return_value = {
            'groups': [],
            'user': {},
            'username': 'testUser'
        }, 404
        response = self.client.post('/api/token/', data)
        self.assertEqual(response.status_code, 401)

    def test_login_wrong_user(self):
        """Prueba de error de usuario con la api de autenticacion"""
        username = (
            "JdA2rHEDLuEtsDEN+ubf0DvfPAD0dSy/tytqCIAZXwBNDf2tN2+NDyDkcnF2CYLCoTuqXEhBbendISlOSy"
            "nH3Zlapjj8Enyj/0FtlWcvAmIMtvBaH7xQELtSzPryXcCP5inUDQ7mmDXCSvYVPFslgcfrA3Fkgb/ohVi1"
            "zZB+Hyw=")
        password = (
            "YxkG56dhuS++ptKNKTV6MAc7D742sgc32Yy1gycEJ/sI30gsZvv7s3P1OgIGoQyFbhfC00gzkv0bg/sF0z"
            "vS3PxAm1q6RwUIGO4O+U3PgkUgSDxDOskAnR261+gSaYNYXUEmrbLbbKohGckdaa2HPa1zGJ0WJqUj34OG"
            "jh+Zo4g="
        )
        data = {
            "username": username,
            "password": password
        }
        response = self.client.post('/api/token/', data)
        self.assertEqual(response.status_code, 401)

    @patch('aura_auth.serializers.get_ocp_user_scopes')
    def test_login_wrong_password_three_times(self, mock_get_ocp_user_scopes):
        """Prueba de error de contraseña con la api de autenticacion"""
        data = {
            "username": "testUser3",
            "password": "password"
        }
        mock_get_ocp_user_scopes.return_value = {
            'groups': [],
            'user': {},
            'username': 'testUser3'
        }, 404
        response = self.client.post('/api/token/', data)
        response = self.client.post('/api/token/', data)
        response = self.client.post('/api/token/', data)
        response = self.client.post('/api/token/', data)
        self.assertEqual(response.status_code, 401)
        response_data = response.json()
        self.assertEqual(response_data.get('detail'), 
                         'Muchos reintentos registrados. Por favor, inténtelo más tarde.')
