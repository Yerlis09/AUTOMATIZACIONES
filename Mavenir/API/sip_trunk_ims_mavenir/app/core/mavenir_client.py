# app/core/mavenir_client.py
import asyncio
from typing import Any, Dict, Optional
import os
from app.core.logger import mavenir_logger
import httpx

from app.utils.parse_response import _parse_response


class MavenirClient:
    def __init__(self) -> None:
        self.entities_url = os.getenv("URL_ENTITY")
        self.line_url = os.getenv("URL_LINE")
        self.base_url = os.getenv("BASE_URL")
        self._headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Basic {os.getenv('AUTH')}",
        }

    # ---------- ENTITIES ----------

    async def create_entity(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        entity_id = payload.get("Entity", {}).get("entityId")
        context = f"entity_id={entity_id}"
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                self.entities_url,
                json=payload,
                headers=self._headers,
                timeout=30,
            )

        return _parse_response(resp, tag="ENTITY CREATE", context=context)

    async def update_entity(self, entity_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        context = f"entity_id={entity_id}"
        url = f"{self.entities_url}/{entity_id}"
        async with httpx.AsyncClient() as client:
            resp = await client.put(
                url,
                json=payload,
                headers=self._headers,
                timeout=30,
            )

        return _parse_response(resp, tag="ENTITY UPDATE", context=context)

    # ---------- LINES ----------


    async def create_line(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Crea una línea (pilot, main, wildcard o distinct) usando /wsg/v1/lines.

        - Para `wildcard` reintenta hasta 5 veces si recibe 409.
        - Solo se escribe en el log de `_parse_response` en el ÚLTIMO intento.
        """
        line = payload.get("Line", {}) or {}

        entity_id = line.get("entityId")
        number = line.get("number")
        number_start = line.get("numberStart")
        number_end = line.get("numberEnd")
        usage_type = line.get("usageType")  # "pilot" | "main" | "distinct" | "wildcard"

        # Contexto para logs (incluye PBX y rango si aplica)
        if number:
            context = (
                f"usageType={usage_type}, number={number}"
            )
        else:
            context = (
                f"usageType={usage_type}, "
                f"numberStart={number_start}, numberEnd={number_end}"
            )

        # Solo wildcard tiene reintentos
        max_retries = 5 if usage_type == "wildcard" else 1
        delay = 1  # segundos entre intentos

        last_resp: httpx.Response | None = None

        for attempt in range(max_retries):
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    self.line_url,
                    json=payload,
                    headers=self._headers,
                    timeout=30,
                )

            status = resp.status_code
            last_resp = resp

            # Si ya es 2xx → éxito, se parsea y se devuelve
            if 200 <= status < 300:
                return _parse_response(
                    resp,
                    tag="MAVENIR LINES CREATE",
                    context=context,
                )

            # Si es wildcard + 409 y NO es el último intento → solo warning y reintenta
            if (
                usage_type == "wildcard"
                and status == 409
                and attempt < max_retries - 1
            ):
                mavenir_logger.warning(
                    "[MAVENIR LINES RETRY] intento=%s status=%s context=%s body=%s",
                    attempt + 1,
                    status,
                    context,
                    resp.text,
                )
                await asyncio.sleep(delay)
                continue

            # Cualquier otro caso (o último intento fallido) → rompemos el bucle
            break

        # Solo llegas aquí si:
        # - Se agotaron los reintentos sin 2xx, o
        # - No cumplía la condición de reintento.
        # Aquí SÍ llamamos a _parse_response (y por tanto, se escribe en el log).
        return _parse_response(
            last_resp,
            tag="MAVENIR LINES CREATE",
            context=context,
        )


    async def delete_entity(self, entity_id: str, forced: bool = False) -> Dict[str, Any]:
        """
        DELETE /wsg/v1/entities/{entityId}[?forced=true]
        """
        context = f"entity_id={entity_id}"
        if not self.entities_url.startswith("http"):
            raise ValueError("URL_ENTITY no es válida (falta http/https).")

        url = f"{self.entities_url}/{entity_id}"
        params: Optional[Dict[str, str]] = {"forced": "true"} if forced else None

        async with httpx.AsyncClient() as client:
            resp = await client.delete(
                url,
                headers={"Authorization": self._headers["Authorization"]},
                params=params,
                timeout=30,
            )
        return _parse_response(resp, "DELETE ENTITY", context=context)
    

    async def delete_line(self, number: str) -> Dict[str, Any]:
        """
        DELETE /wsg/v1/lines/{number}
        """
        context = f"entity_id={number}"
        if not self.line_url.startswith("http"):
            raise ValueError("URL_POST_LINE no es válida (falta http/https).")

        url = f"{self.line_url}/{number}"

        async with httpx.AsyncClient() as client:
            resp = await client.delete(
                url,
                headers={"Authorization": self._headers["Authorization"]},
                timeout=30,
            )
        return _parse_response(resp, "DELETE LINE", context=context)
    

    async def get_entity(self, entity_id: str) -> Dict[str, Any]:
        """
        GET /wsg/v1/entities?entityIds={entity_id}
        entity_id puede ser Enterprise o PBX.
        """
        context = f"entity_id={entity_id}"
        url = f"{self.entities_url}?entityIds={entity_id}"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=self._headers, timeout=30)
        return _parse_response(resp, "ENTITY_GET", context=context)

    async def get_line(self, number: str) -> Dict[str, Any]:
        """
        GET /wsg/v1/lines/{number}
        - pilot/main/distinct -> 'number'
        - wildcard            -> 'numberStart'
        """
        context = f"number={number}"
        url = f"{self.line_url}/{number}"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=self._headers, timeout=30)
        return _parse_response(resp, "LINE_GET", context=context)

    async def get_lines_by_pbx(self, pbx_entity_id: str) -> Dict[str, Any]:
        """
        GET //wsg/v1/references/Entity.{pbx_entity_id}.Line
        Devuelve todas las líneas asociadas a un PBX.
        """
        context = f"pbx_entity_id={pbx_entity_id}"
        if not self.base_url:
            raise RuntimeError("REFERENCES URL no configurada (revisa URL_ENTITY)")

        url = f"{self.base_url}/references/Entity.{pbx_entity_id}.Line"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=self._headers, timeout=30)
        return _parse_response(resp, "LINE_REFERENCES", context=context)