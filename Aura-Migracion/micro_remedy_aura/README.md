# Microservicio Remedy API

Este microservicio proporciona una API REST para interactuar con el sistema Remedy, permitiendo la autenticación y la gestión integral de incidentes. Las principales funcionalidades incluyen:

- **authenticate_with_remedy:** Autenticación segura contra Remedy para obtener un token de acceso.
- **remedy_get_info:** Consulta detallada de la información de un incidente específico.
- **remedy_get_status:** Obtención rápida del estado actual de un incidente.
- **remedy_add_note:** Adición de notas (Worklog) a un incidente determinado.
- **remedy_resolve_inc:** Resolución de incidentes, registrando tanto la nota de resolución como el motivo correspondiente.

El microservicio está desarrollado con Django REST Framework, facilitando su integración en sistemas que requieran automatización y gestión eficiente de incidentes en Remedy.

## Endpoints

### 1. Autenticación

- **POST /remedy/api/login/**
  - Autentica contra el sistema Remedy usando credenciales almacenadas.
  - **Request:** `{}` (sin cuerpo)
  - **Response:**
    - `200 OK`: `{ "token_key": str }`
    - `400 Bad Request`: `{ "error": str }`
    - `500 Internal Server Error`: `{ "error": str }`

### 2. Consultar información de un incidente

- **POST /remedy/api/incident/info/**
  - Consulta la información completa de un incidente en Remedy.
  - **Request:**
    ```json
    {
      "token_key": "string",
      "incident": "string"
    }
    ```
  - **Response:**
    - `200 OK`: `{ "data": dict }`
    - `400 Bad Request`: `{ "error": str }`
    - `500 Internal Server Error`: `{ "error": str }`

### 3. Agregar nota a un incidente

- **PUT /remedy/api/incident/note/**
  - Agrega una nota (Worklog) al incidente especificado en Remedy.
  - **Request:**
    ```json
    {
      "token_key": "string",
      "incident": "string",
      "note": "string"
    }
    ```
  - **Response:**
    - `200 OK`: `{ "message": str }`
    - `400 Bad Request`: `{ "error": str }`
    - `500 Internal Server Error`: `{ "error": str }`

### 4. Resolver un incidente

- **PUT /remedy/incident/resolve/**
  - Marca el incidente como resuelto en Remedy, asignando una nota y un motivo de resolución.
  - **Request:**
    ```json
    {
      "token_key": "string",
      "incident": "string",
      "resolution_note": "string",
      "reason": "string"
    }
    ```
  - **Response:**
    - `200 OK`: `{ "message": str }`
    - `400 Bad Request`: `{ "error": str }`
    - `500 Internal Server Error`: `{ "error": str }`

### 5. Consultar estado de un incidente

- **POST /remedy/api/incident/status/**
  - Consulta únicamente el estado actual del incidente.
  - **Request:**
    ```json
    {
      "token_key": "string",
      "incident": "string"
    }
    ```
  - **Response:**
    - `200 OK`: `{ "status": str }`
    - `400 Bad Request`: `{ "error": str }`
    - `500 Internal Server Error`: `{ "error": str }`

### 6. Consultar resumen de incidente

- **POST /remedy/api/incident/summary/**
  - Permite obtener un resumen procesado de la información de un incidente en Remedy. Este endpoint recibe el identificador del incidente y retorna los datos más relevantes de manera simplificada, facilitando la visualización rápida del estado y detalles principales del incidente.
  - **Request:**
    ```json
    {
      "token_key": "string",
      "incident": "string"
    }
    ```
  - **Response:**
    - `200 OK`: `{ "status": str }`
    - `400 Bad Request`: `{ "error": str }`
    - `500 Internal Server Error`: `{ "error": str }`

---

## Notas

- Todos los endpoints requieren un `token_key` válido obtenido mediante el endpoint de autenticación.
- Las respuestas de error incluyen un mensaje descriptivo en el campo `"error"`.
- El microservicio está orientado a la integración con sistemas que requieran automatización de operaciones sobre incidentes en Remedy.

## Configuración Inicial

### Requisitos

- **Python:** 3.12 o superior
- **uv:** 0.7.4 o superior
- **Django:** 5.2.1 o superior
- **Django REST Framework:** 3.16.0 o superior

### Pasos para la configuración del entorno

1. **Instalar `uv`**  
   Desde la consola (cmd), ejecute:

   ```bash
   pip install uv
   ```

2. **Crear y activar el entorno virtual con `uv`**

   ```bash
   uv venv
   uv venv exec  # En Windows: uv venv exec
   ```

3. **Instalar dependencias del proyecto**  
   Todas las dependencias requeridas están definidas en el archivo `pyproject.toml`. Para instalarlas, ejecute:

   ```bash
   uv run o uv sync
   ```

4. **Agregar nuevas librerías**

   - Para instalar una librería de uso general:
     ```bash
     uv add <librería>
     ```
   - Para instalar una librería de desarrollo:
     ```bash
     uv add --dev <librería>
     ```

5. **Ejecutar pre-commit**  
   Después de realizar un `git add .`, ejecute:

   ```bash
   uv run pre-commit run --all-files
   ```

   Este comando ejecuta todos los hooks de pre-commit configurados en el repositorio sobre los archivos añadidos. Los hooks pueden incluir tareas como formateo de código, análisis estático, verificación de estilos y otras comprobaciones automáticas antes de realizar un commit. Esto ayuda a mantener la calidad y consistencia del código en el proyecto.

6. **Ejecutar el proyecto**  
   Para iniciar el servidor de desarrollo:

   ```bash
   uv run manage.py runserver
   ```

7. **Ayuda y documentación de `uv`**
   - Para ver las opciones disponibles:
     ```bash
     uv --help
     ```
   - Para consultar la documentación oficial:  
     [https://astral.sh/blog/uv-unified-python-packaging](https://astral.sh/blog/uv-unified-python-packaging)

### Variables de entorno (`.env`)

Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
REMEDY_API_URL=https://remedy.example.com/api
REMEDY_USERNAME=usuario_remedy
REMEDY_PASSWORD=contraseña_remedy
REMEDY_CLIENT_ID=tu_client_id
REMEDY_CLIENT_SECRET=tu_client_secret
SECRET_KEY=clave_secreta_django
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Asegúrate de mantener este archivo seguro y no compartirlo públicamente.
