from rest_framework import status

# Estados personalizados de la lógica de negocio
SUCCESS = "success"
ERROR = "error"
INVALID_CREDENTIALS = "invalid credentials"
REMEDY_NOT_CONFIGURED = "remedy not configured"
EXTERNAL_API_ERROR = "external api error"
VALIDATION_ERROR = "validation error"
NOT_FOUND = "not found"
UNAUTHORIZED = "unauthorized"
FORBIDDEN = "forbidden"
TIMEOUT = "timeout"
DUPLICATE = "duplicate"
CONFLICT = "conflict"
CREATED = "created"
UPDATED = "updated"
DELETED = "deleted"

# Mapeo a códigos HTTP DRF
HTTP_MAP = {
    SUCCESS: status.HTTP_200_OK,
    CREATED: status.HTTP_201_CREATED,
    UPDATED: status.HTTP_202_ACCEPTED,
    DELETED: status.HTTP_204_NO_CONTENT,
    VALIDATION_ERROR: status.HTTP_400_BAD_REQUEST,
    REMEDY_NOT_CONFIGURED: status.HTTP_400_BAD_REQUEST,
    INVALID_CREDENTIALS: status.HTTP_401_UNAUTHORIZED,
    UNAUTHORIZED: status.HTTP_401_UNAUTHORIZED,
    FORBIDDEN: status.HTTP_403_FORBIDDEN,
    NOT_FOUND: status.HTTP_404_NOT_FOUND,
    CONFLICT: status.HTTP_409_CONFLICT,
    DUPLICATE: status.HTTP_409_CONFLICT,
    TIMEOUT: status.HTTP_504_GATEWAY_TIMEOUT,
    EXTERNAL_API_ERROR: status.HTTP_502_BAD_GATEWAY,
    ERROR: status.HTTP_500_INTERNAL_SERVER_ERROR,
}
