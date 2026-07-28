from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from httpx import HTTPError

from app.schemas.lines import LineCreated, LinesRequest
from app.services.lines_service import PbxLinesService

router = APIRouter(tags=["lines"])


def get_service() -> PbxLinesService:
    return PbxLinesService()


@router.post(
    "/lines",
    response_model=list[LineCreated],
    status_code=status.HTTP_201_CREATED,
)
async def create_lines(
    payload: LinesRequest,
    service: PbxLinesService = Depends(get_service),
):
    """
    Crea una línea en Mavenir.

    Tipos soportados (campo `usage_type`):

    - `pilot`    → Pilot Number
    - `main`     → Main Number
    - `distinct` → Distinct Number
    - `wildcard` → Rango (number_start / number_end)

    Campos principales por tipo:

    - **Pilot / Main / Distinct**
        - `entity_id`: entityId del PBX (ej. "576015968686-tg-0@siptrunk.movistar.co")
        - `number`: número a provisionar (ej. "576015968686")
        - `infix` (solo distinct): true / false

    - **Wildcard**
        - `entity_id`: entityId del PBX
        - `number_start`: inicio del rango
        - `number_end`: fin del rango
        - `infix`: false 7 true

    Ejemplos de body
    ----------------

    1) Crear línea tipo **PILOT**:

    ```json
        {
            "lines": [
                {
                "entity_id": "576015968686-tg-0@siptrunk.movistar.co",
                "usage_type": "pilot",
                "number": "57200060015968686"
                }
            ]
        }
    ```

    2) Crear línea tipo **MAIN**:

    ```json
        {
            "lines": [
                {
                "entity_id": "576015968686-tg-0@siptrunk.movistar.co",
                "usage_type": "main",
                "number": "576015968686"
                }
            ]
        }
    ```

    3) Crear línea tipo **DISTINCT**:

    ```json
        {
            "lines": [
                {
                "entity_id": "access-ST-hossocsant-tg-0",
                "usage_type": "distinct",
                "number": "576077274564",
                "infix": true
                }
            ]
        }
    ```

    4) Crear línea tipo **WILDCARD** (rango):

    ```json
        {
            "lines": [
                {
                "entity_id": "576084366100-tg-0@siptrunk.movistar.co",
                "usage_type": "wildcard",
                "number_start": "576084366100",
                "number_end": "576084366129",
                "infix": false
                }
            ]
        }
    ```
    """
    try:
        return await service.create_lines(payload)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir /lines: {str(exc)}",
        )


@router.delete(
    "/lines/{number}",
    summary="Eliminar línea (pilot, main, wildcard, distinct)",
)
async def delete_line(
    number: str,
    service: PbxLinesService = Depends(get_service),
):
    """
    Elimina una línea ya provisionada en Mavenir.

    - **number**: identificador de la línea (el mismo valor usado al crearla).

    #### Ejemplo (pilot)

    Línea creada originalmente con:

    ```json
    {
      "Line": {
        "number": "5719920006015968686",
        "type": "pbx",
        "usageType": "pilot",
        "entityId": "576015968686-tg-0@siptrunk.movistar.co"
      }
    }
    ```

    Para eliminarla:

    ```http
    DELETE /pbx/lines/5719920006015968686
    ```
    """
    try:
        return await service.delete_line(number)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {exc}",
        )
    
@router.get(
    "/lines/{number}",
    summary="Consultar una línea por número",
)
async def get_line(
    number: str,
    service: PbxLinesService = Depends(get_service),
) -> Dict[str, Any]:
    """
    Recupera una línea específica en Mavenir.

    Usa el **número exacto** según el tipo:

    - **Pilot**: `number` del pilot.
    - **Main**: `number` del main.
    - **Distinct**: número distinct.
    - **Wildcard full range**: `numberStart` del rango.
    """
    try:
        return await service.get_line(number)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {exc}",
        )


@router.get(
    "/entities/{pbx_entity_id}/lines",
    summary="Listar líneas asociadas a un PBX",
)
async def get_lines_for_pbx(
    pbx_entity_id: str,
    service: PbxLinesService = Depends(get_service),
) -> Dict[str, Any]:
    """
    Devuelve todas las líneas asociadas a un **PBX dinámico**.

    - `pbx_entity_id` = `entityId` del PBX en Mavenir,
      por ejemplo: `576084366100-tg-0@siptrunk.movistar.co`.

    Internamente llama a:
    `/wsg/v1/references/Entity.{pbx_entity_id}.Line`
    """
    try:
        return await service.get_lines_for_pbx(pbx_entity_id)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {exc}",
        )
