# app/core/mavenir_client.py
from datetime import datetime
from typing import Any, Dict
import httpx

from app.core.logger import mavenir_logger

def _safe_json(resp: httpx.Response) -> Any:
    """
    Try to decode JSON; if it fails, return plain text or None.
    """
    if not resp.content:
        return None
    try:
        return resp.json()
    except Exception:
        return resp.text


def _parse_response(
    resp: httpx.Response,
    tag: str,
    context: str = "",
) -> Dict[str, Any]:
    """
    Normaliza la respuesta de Mavenir.

    Siempre devuelve un dict con al menos:
    - status_code: int
    - body: dict | str | None
    - error: bool (solo 'error grave')
    - conflict: bool (solo 409)
    - already_exists: bool (para 409 de "ya existe")
    """
    status = resp.status_code
    body = _safe_json(resp)
    now = datetime.utcnow().isoformat(timespec="seconds")

    # 2xx → OK
    if 200 <= status < 300:
        mavenir_logger.info(
            "%s;INFO;[%s] status=%s context=%s body=%s",
            now,
            tag,
            status,
            context,
            body,
        )
        return {
            "status_code": status,
            "body": body,
            "error": False,
            "conflict": False,
            "already_exists": False,
        }

    # Intentamos ver si viene estructura {"errors":[...]}
    errors = []
    if isinstance(body, dict):
        errors = body.get("errors") or []

    # 409 CONFLICT → lo tratamos como conflicto (idempotente), no como fallo grave
    if status == 409:
        mavenir_logger.error(
            "%s;ERROR;[%s CONFLICT] status=%s context=%s body=%s",
            now,
            tag,
            status,
            context,
            body,
        )

        already_exists = (
            # Caso especial: a veces viene {"errors": []}
            len(errors) == 0
            or any(
                isinstance(e, dict)
                and e.get("code") in (
                    "LINE_ALREADY_EXISTS",
                    "ENTITY_ALREADY_EXISTS",
                )
                for e in errors
            )
        )

        return {
            "status_code": status,
            "body": body,
            "error": False,          # NO lo tratamos como error fatal
            "conflict": True,
            "already_exists": already_exists,
        }

    # Otros códigos de error → fallo real
    mavenir_logger.error(
        "%s;ERROR;[%s ERROR] status=%s context=%s body=%s",
        now,
        tag,
        status,
        context,
        body,
    )
    return {
        "status_code": status,
        "body": body,
        "error": True,
        "conflict": False,
        "already_exists": False,
    }