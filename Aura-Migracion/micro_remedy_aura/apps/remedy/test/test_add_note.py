# Create your tests here.
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase


class AddNoteRemedyTests(APITestCase):
    """Pruebas para el endpoint add_note_to_incident en la API de Remedy."""

    ENDPOINT = "/remedy/api/incident/note/"

    def setUp(self):
        """Configura el entorno de prueba, incluyendo mocks y cargas útiles."""

        self.patcher_add_note = patch(
            "apps.remedy.views.remedy_add_note",
            return_value={
                "status": "success",
                "message": "Nota agregada exitosamente al incidente.",
            },
        )
        self.mock_add_note = self.patcher_add_note.start()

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

    def test_200_add_note_success(self):
        """
        Prueba que una nota puede ser agregada exitosamente a un incidente vía la API.
        Esta prueba verifica que:
        - Una petición PUT al endpoint '/remedy/api/incident/note/' con un payload válido retorna un estado 200 OK.
        - El JSON de respuesta contiene un 'status' igual a 'success' y un mensaje indicando que la nota fue agregada exitosamente.
        - El método 'add_note' es llamado una vez con el payload, token y credenciales correctos.
        Aserciones:
            - El código de estado de la respuesta es 200.
            - El campo 'status' del JSON de respuesta es 'success'.
            - El campo 'message' del JSON de respuesta confirma la adición exitosa de la nota.
            - 'mock_add_note' es llamado una vez con los argumentos esperados.
        """

        self.payload = {
            "incident": "INC000008558303",
            "note": "PRUEBA DESDE TESTS",
        }
        response = self.client.put(
            self.ENDPOINT,
            data=self.payload,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["status"], "success")
        self.assertEqual(
            response.json()["message"], "Nota agregada exitosamente al incidente."
        )

        self.mock_add_note.assert_called_once_with(
            self.payload,
            token={"token_key": "fake-token"},
            cred={"REMEDY_UPDATE": "http://mocked.url"},
        )

    def test_400_add_note_incident_invalid(self):
        """Prueba el endpoint add_note_to_incident con un formato de incidente inválido.
        Este test verifica que cuando se envía una solicitud PUT al endpoint para agregar una nota a un incidente,
        pero el identificador del incidente tiene un formato incorrecto, la API responde correctamente con un error.
        Se espera que el código de estado de la respuesta no sea 200 OK, que el mensaje de error indique "Incidente inválido"
        y que el método mock_add_note no sea llamado.
        Escenario:
            - Se envía un payload con un incidente cuyo formato es inválido.
            - Se espera que la respuesta contenga el mensaje de error adecuado y que no se intente agregar la nota.
        Resultado esperado:
            - Código de estado diferente de 200 OK.
            - Mensaje de error: "Incidente inválido".
            - El método mock_add_note no debe ser llamado.
        """
        self.payload_invalid_incident = {
            "incident": "INC000008558303___",
            "note": "PRUEBA DESDE TESTS",
        }
        response = self.client.put(
            self.ENDPOINT,
            data=self.payload_invalid_incident,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["incident"], ["Incidente inválido"])
        self.mock_add_note.assert_not_called()

    def test_400_add_note_empty_incident(self):
        """
        Prueba el endpoint add_note_to_incident con un campo de incidente vacío.
        Este test verifica que cuando se envía una solicitud PUT al endpoint para agregar una nota a un incidente,
        pero el campo 'incident' está vacío, la API responde correctamente con un error.
        Se espera que el código de estado de la respuesta no sea 200 OK, que el mensaje de error indique que se debe especificar el ID del incidente.
        Escenario:
            - Se envía un payload con el campo 'incident' vacío.
            - Se espera que la respuesta contenga el mensaje de error adecuado y que no se intente agregar la nota.
        Resultado esperado:
            - Código de estado diferente de 200 OK.
            - Mensaje de error: "Debe especificar el ID del incidente."
        """
        self.payload_empty_incident = {
            "incident": "",
            "note": "PRUEBA DESDE TESTS",
        }

        response = self.client.put(
            self.ENDPOINT,
            data=self.payload_empty_incident,
            content_type="application/json",
        )

        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.json()["incident"], ["You must specify the incident ID."]
        )

    def test_400_add_note_empty_note(self):
        """
        Prueba el endpoint add_note_to_incident con un campo de nota vacío.
        Este test verifica que cuando se envía una solicitud PUT al endpoint para agregar una nota a un incidente,
        pero el campo 'note' está vacío, la API responde correctamente con un error.
        Se espera que el código de estado de la respuesta no sea 200 OK, que el mensaje de error indique que la nota no puede estar vacía.
        Escenario:
            - Se envía un payload con el campo 'note' vacío.
            - Se espera que la respuesta contenga el mensaje de error adecuado y que no se intente agregar la nota.
        Resultado esperado:
            - Código de estado diferente de 200 OK.
            - Mensaje de error: "La nota no puede estar vacía."
        """
        self.payload_empty_note = {
            "incident": "INC000008558303",
            "note": "",
        }
        response = self.client.put(
            self.ENDPOINT,
            data=self.payload_empty_note,
            content_type="application/json",
        )
        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["note"], ["The note cannot be blank."])

    def test_400_add_note_empty_payload(self):
        """
        Prueba el endpoint add_note_to_incident con un payload vacío.
        Este test verifica que cuando se envía una solicitud PUT al endpoint para agregar una nota a un incidente,
        pero el payload está vacío, la API responde correctamente indicando que los campos 'incident' y 'note' son requeridos.
        Escenario:
            - Se envía un payload vacío.
            - Se espera que la respuesta contenga los mensajes de error adecuados y que no se intente agregar la nota.
        Resultado esperado:
            - Código de estado diferente de 200 OK.
            - Mensaje de error: "This field is required." para los campos 'incident' y 'note'.
            - El método mock_add_note no debe ser llamado.
        """
        response = self.client.put(
            self.ENDPOINT,
            data={},
            content_type="application/json",
        )
        self.assertNotEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["incident"], ["This field is required."])
        self.assertEqual(response.json()["note"], ["This field is required."])
        self.mock_add_note.assert_not_called()
