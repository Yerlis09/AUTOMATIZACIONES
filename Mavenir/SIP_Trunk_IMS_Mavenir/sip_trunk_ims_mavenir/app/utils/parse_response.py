from datetime import datetime
from typing import Any, Dict
import httpx

def _safe_json(resp: httpx.Response) -> Any:
    if not resp.content:
        return None
    try:
        return resp.json()
    except Exception:
        return resp.text


def _parse_response(resp: httpx.Response, tag: str, context: str = "") -> Dict[str, Any]:
    status = resp.status_code
    body = _safe_json(resp)

    # 2xx → OK
    if 200 <= status < 300:
        return {
            "tag": tag,
            "context": context,
            "status_code": status,
            "body": body,
            "error": False,
            "conflict": False,
            "already_exists": False,
        }

    errors = []
    if isinstance(body, dict):
        errors = body.get("errors") or []

    # 409 CONFLICT → idempotente
    if status == 409:
        already_exists = (
            len(errors) == 0
            or any(
                isinstance(e, dict)
                and e.get("code") in ("LINE_ALREADY_EXISTS", "ENTITY_ALREADY_EXISTS")
                for e in errors
            )
        )
        return {
            "tag": f"{tag} CONFLICT",
            "context": context,
            "status_code": status,
            "body": body,
            "error": False,
            "conflict": True,
            "already_exists": already_exists,
        }

    # Otros errores → fatal
    return {
        "tag": f"{tag} ERROR",
        "context": context,
        "status_code": status,
        "body": body,
        "error": True,
        "conflict": False,
        "already_exists": False,
    }
