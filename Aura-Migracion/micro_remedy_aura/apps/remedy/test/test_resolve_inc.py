# Create your tests here.
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase


class ResolveIncidentRemedyTests(APITestCase):
    """Pruebas para el endpoint de resolución de incidentes en la API de Remedy."""

    ENDPOINT = "/remedy/api/incident/resolve/"

    def setUp(self):
        """Set up the test environment, including mocks and payloads."""

        self.patcher_resolve_inc = patch(
            "apps.remedy.views.remedy_resolve_inc",
            return_value={
                "status": "success",
                "detail": "Incident updated successfully.",
            },
        )
        self.mock_resolve_inc = self.patcher_resolve_inc.start()

        self.patcher_auth = patch(
            "apps.remedy.views.authenticate_with_remedy",
            return_value={"token_key": "fake-token"},
        )
        self.patcher_cred = patch(
            "apps.remedy.views.get_db_credentials",
            return_value={"REMEDY_UPDATE": "http://mocked.url"},
        )

        self.mock_auth = self.patcher_auth.start()
        self.mock_cred = self.patcher_cred.start()

    def tearDown(self):
        """
        Desmonta el entorno de pruebas deteniendo todos los parches activos.
        Este método se llama después de cada método de prueba para asegurar
        que cualquier parche aplicado durante la prueba se limpie correctamente.
        """
        patch.stopall()

    def test_200_resolve_incident_success(self):
        """
        Prueba el endpoint resolve_incident con datos válidos.
        Este test verifica que, al enviar un payload correcto, el endpoint responde con un código 200 OK,
        retorna un estado de éxito y llama al método remedy_resolve_inc con los parámetros esperados,
        incluyendo la transformación de los valores 'reason' y 'status' al formato requerido por el backend.
        """
        self.payload = {
            "incident": "INC000008558303",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "Proyecto Requerido",
            "status": "Asignado",
        }
        response = self.client.put(
            self.ENDPOINT,
            data=self.payload,
            content_type="application/json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            msg="resolve_incident did not respond with 200",
        )
        self.assertEqual(response.json()["status"], "success")

        expected_payload = {
            "incident": "INC000008558303",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "Project Required",
            "status": "Assigned",
        }

        self.mock_resolve_inc.assert_called_once_with(
            expected_payload,
            token={"token_key": "fake-token"},
            cred={"REMEDY_UPDATE": "http://mocked.url"},
        )

    def test_400_resolve_incident_invalid_incident(self):
        """
        Prueba el endpoint resolve_incident con un formato de incidente inválido.
        Este test verifica que, al enviar un identificador de incidente que no cumple con el formato esperado,
        el endpoint responde con un código de error (distinto de 200 OK), retorna un mensaje de error asociado
        al campo 'incident' y asegura que la función remedy_resolve_inc no sea llamada, ya que la validación
        debe fallar antes de intentar resolver el incidente en el backend.
        """
        payload = {
            "incident": "INC000008558303___",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "Proyecto Requerido",
            "status": "Asignado",
        }
        response = self.client.put(
            self.ENDPOINT,
            data=payload,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("incident", response.json())
        self.mock_resolve_inc.assert_not_called()

    def test_400_resolve_incident_empty_incident(self):
        """
        Prueba el endpoint resolve_incident con el campo 'incident' vacío.
        Este test verifica que, al enviar un payload donde el identificador del incidente está vacío,
        el endpoint responde con un código de error (distinto de 200 OK), retorna un mensaje de error
        asociado al campo 'incident' y asegura que la función remedy_resolve_inc no sea llamada.
        Es importante validar que el sistema no procese solicitudes incompletas y que la validación
        de los datos de entrada funcione correctamente para evitar errores en el backend.
        """
        payload = {
            "incident": "",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "Proyecto Requerido",
            "status": "Asignado",
        }

        response = self.client.put(
            self.ENDPOINT,
            data=payload,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("incident", response.json())
        self.mock_resolve_inc.assert_not_called()

    def test_400_resolve_incident_empty_resolution_note(self):
        """
        Prueba el endpoint resolve_incident con el campo 'resolution_note' vacío.
        Este test verifica que, al enviar un payload donde la nota de resolución está vacía,
        el endpoint responde con un código de error (distinto de 200 OK), retorna un mensaje de error
        asociado al campo 'resolution_note' y asegura que la función remedy_resolve_inc no sea llamada.
        Es fundamental validar que el sistema no procese solicitudes incompletas y que la validación
        de los datos de entrada funcione correctamente para evitar errores en el backend y garantizar
        que siempre se proporcione una nota de resolución al cerrar un incidente.
        """
        payload = {
            "incident": "INC000008558303",
            "resolution_note": "",
            "reason": "Proyecto Requerido",
            "status": "Asignado",
        }

        response = self.client.put(
            self.ENDPOINT,
            data=payload,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("resolution_note", response.json())
        self.mock_resolve_inc.assert_not_called()

    def test_400_resolve_incident_empty_reason(self):
        """
        Prueba el endpoint resolve_incident con el campo 'reason' vacío.
        Este test verifica que, al enviar un payload donde el motivo de resolución ('reason') está vacío,
        el endpoint responde con un código de error (distinto de 200 OK), retorna un mensaje de error
        asociado al campo 'reason' y asegura que la función remedy_resolve_inc no sea llamada.
        Es fundamental validar que el sistema no procese solicitudes incompletas y que la validación
        de los datos de entrada funcione correctamente para evitar errores en el backend y garantizar
        que siempre se proporcione un motivo válido al resolver un incidente.
        """
        payload = {
            "incident": "INC000008558303",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "",
            "status": "Asignado",
        }

        response = self.client.put(
            self.ENDPOINT,
            data=payload,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("reason", response.json())
        self.mock_resolve_inc.assert_not_called()

    def test_400_resolve_incident_invalid_reason(self):
        """
        Prueba el endpoint resolve_incident con un valor de 'reason' inválido.
        Este test verifica que, al enviar un motivo de resolución ('reason') que no está permitido por el sistema,
        el endpoint responde con un código de error (distinto de 200 OK), retorna un mensaje de error asociado
        al campo 'reason' y asegura que la función remedy_resolve_inc no sea llamada.
        Es fundamental validar que el sistema solo acepte motivos válidos y definidos previamente, evitando así
        inconsistencias en la gestión de incidentes y garantizando la integridad de los datos enviados al backend.
        """
        payload = {
            "incident": "INC000008558303",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "Invalid",
            "status": "Asignado",
        }

        response = self.client.put(
            self.ENDPOINT,
            data=payload,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("reason", response.json())
        self.mock_resolve_inc.assert_not_called()

    def test_400_resolve_incident_empty_status(self):
        """
        Prueba el endpoint resolve_incident con el campo 'status' vacío.
        Este test verifica que, al enviar un payload donde el estado ('status') está vacío,
        el endpoint responde con un código de error (distinto de 200 OK), retorna un mensaje de error
        asociado al campo 'status' y asegura que la función remedy_resolve_inc no sea llamada.
        Es fundamental validar que el sistema no procese solicitudes incompletas y que la validación
        de los datos de entrada funcione correctamente para evitar errores en el backend y garantizar
        que siempre se proporcione un estado válido al resolver un incidente.
        """
        payload = {
            "incident": "INC000008558303",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "Proyecto Requerido",
            "status": "",
        }

        response = self.client.put(
            self.ENDPOINT,
            data=payload,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("status", response.json())
        self.mock_resolve_inc.assert_not_called()

    def test_400_resolve_incident_invalid_status(self):
        """
        Prueba el endpoint resolve_incident con un valor de 'status' inválido.
        Este test verifica que, al enviar un estado ('status') que no está permitido por el sistema,
        el endpoint responde con un código de error (distinto de 200 OK), retorna un mensaje de error
        asociado al campo 'status' y asegura que la función remedy_resolve_inc no sea llamada.
        Es fundamental validar que el sistema solo acepte estados válidos y definidos previamente, evitando así
        inconsistencias en la gestión de incidentes y garantizando la integridad de los datos enviados al backend.
        Además, este test ayuda a asegurar que la lógica de validación en el backend es robusta y previene la
        actualización de incidentes con estados no reconocidos, lo que podría causar errores o comportamientos
        inesperados en la plataforma de Remedy.
        """
        payload = {
            "incident": "INC000008558303",
            "resolution_note": "Nota de resolución de prueba",
            "reason": "Proyecto Requerido",
            "status": "Invalid",
        }

        response = self.client.put(
            self.ENDPOINT,
            data=payload,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("status", response.json())
        self.mock_resolve_inc.assert_not_called()

    def test_400_resolve_incident_empty_payload(self):
        """
        Prueba el endpoint resolve_incident con un payload completamente vacío.
        Este test verifica que, al enviar una solicitud sin ningún dato (payload vacío), el endpoint responde con un código de error (distinto de 200 OK).
        Además, valida que el mensaje de error incluya el campo 'incident', indicando que es obligatorio.
        También asegura que la función remedy_resolve_inc no sea llamada, ya que la validación debe fallar antes de intentar procesar la solicitud en el backend.
        Este caso es fundamental para garantizar que el sistema no procese solicitudes incompletas y que la validación de los datos de entrada funcione correctamente,
        previniendo así errores en el backend y asegurando la integridad de la información enviada.
        """
        response = self.client.put(
            self.ENDPOINT,
            data={},
            content_type="application/json",
        )
        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("incident", response.json())
        self.mock_resolve_inc.assert_not_called()
