# app/api/entities.py
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, Query, status
from httpx import HTTPError

from app.schemas.entities import (
    PbxEntityRequest,
    PbxEntityResponse,
    PbxEntityUpdate,
)
from app.services.entities_service import PbxEntityService

router = APIRouter(tags=["entities"])


def get_service() -> PbxEntityService:
    return PbxEntityService()


@router.post(
    "/entities",
    response_model=PbxEntityResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_entity(
    payload: PbxEntityRequest,
    service: PbxEntityService = Depends(get_service),
):
   
    """
    Crea una entidad en Mavenir (Enterprise o PBX) usando la WSG API.

    **Uso general**

    - `entityType`:
        - `"Enterprise"` para crear una entidad Enterprise.
        - `"PBX"` para crear una entidad PBX.
    - `entity_id`: `entityId` que tendrá la entidad en Mavenir.
    - `parent_id`:
        - Para **Enterprise**: siempre `"000000001"` (Service Provider).
        - Para **PBX**: `entityId` del Enterprise al que estará asociado.
    - `max_active_calls`: valor que se enviará como `settings.maxActiveCalls`.
    - `entityDomain`:
        - Para **Enterprise**: no aplica (puede omitirse).
        - Para **PBX**: dominio SIP, por ejemplo `"siptrunk.movistar.co"`.

    **Ejemplo Enterprise**

    ```json
    {
      "entityType": "Enterprise",
      "entity_id": "576015968686@PONAL_CUNDINAMARCA.co",
      "parent_id": "000000001",
      "max_active_calls": 30
    }
    ```

    **Ejemplo PBX**

    ```json
    {
      "entityType": "PBX",
      "entity_id": "576015968686-tg-0@siptrunk.movistar.co",
      "parent_id": "576015968686@PONAL_CUNDINAMARCA.co",
      "max_active_calls": 30,
      "entityDomain": "siptrunk.movistar.co"
    }
    ```
    """
        
    try:
        return await service.create_entity(payload)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {str(exc)}",
        )


@router.put(
    "/entities/{entity_id}",
    summary="Actualizar Entity (Enterprise o PBX)",
)
async def update_entity(
    entity_id: str,
    payload: PbxEntityUpdate,
    service: PbxEntityService = Depends(get_service),
):
    """
    Actualiza parámetros de una Entity en Mavenir.

    ### Parámetro de ruta

    - **entity_id**: identificador de la Entity en Mavenir.
        - Si es **Enterprise**: entityId del Enterprise.
          - Ejemplo: `576015968686@PONAL_CUNDINAMARCA.co`
        - Si es **PBX**: entityId del PBX.
          - Ejemplo: `576023930400-tg-0@siptrunk.movistar.co`

    ### Cuerpo (body) de la petición

    Depende del tipo de Entity que quieras actualizar.

    #### 1. Actualizar un Enterprise

    Body esperado:

    ```json
    {
      "entityType": "Enterprise",
      "max_active_calls": 10
    }
    ```

    Ejemplo de llamada completa:

    ```http
    PUT /pbx/entities/576015968686@PONAL_CUNDINAMARCA.co
    Content-Type: application/json

    {
      "entityType": "Enterprise",
      "max_active_calls": 10
    }
    ```

    #### 2. Actualizar un PBX (Dynamic PBX)

    Body esperado:

    ```json
    {
      "entityType": "PBX",
      "parent_id": "576015968686@PONAL_CUNDINAMARCA.co",
      "max_active_calls": 20
    }
    ```

    Ejemplo de llamada completa:

    ```http
    PUT /pbx/entities/576023930400-tg-0@siptrunk.movistar.co
    Content-Type: application/json

    {
      "entityType": "PBX",
      "parent_id": "576015968686@PONAL_CUNDINAMARCA.co",
      "max_active_calls": 20
    }
    ```

    ### Campos que se pueden actualizar

    - **Enterprise**
      - `max_active_calls` → se envía a Mavenir como `maxActiveCalls`.

    - **PBX**
      - `parent_id` → se envía a Mavenir como `parentId`.
      - `max_active_calls` → se envía a Mavenir como `maxActiveCalls`.
    """
    try:
        return await service.update_entity(entity_id, payload)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {exc}",
        )


@router.delete(
    "/entities/{entity_id}",
    summary="Eliminar Entity (Enterprise o PBX)",
)
async def delete_entity(
    entity_id: str,
    forced: bool = Query(
        False,
        description="Si es true, elimina también entidades hijas y numeraciones asociadas.",
    ),
    service: PbxEntityService = Depends(get_service),
):
    """
    Elimina un Enterprise en Mavenir.

    ### Parámetro de ruta

    - **entity_id**: identificador de la Entity Enterprise  en Mavenir.
          - Ejemplo: `576015968686@PONAL_CUNDINAMARCA.co`

    ### Parámetro query

    - **forced** (opcional, por defecto `false`):
        - `forced = false` → elimina solo la Entity.
        - `forced = true` → elimina la Entity **y** sus descendientes
          (PBX hijos y líneas asociadas).

    #### Ejemplos

    **1. Eliminar un Enterprise sin afectar descendientes**

    ```http
    DELETE /pbx/entities/576015968686@PONAL_CUNDINAMARCA.co
    ```

    **2. Eliminar un Enterprise con borrado forzado**

    ```http
    DELETE /pbx/entities/576015968686@PONAL_CUNDINAMARCA.co?forced=true
    ```
    """
    try:
        return await service.delete_entity(entity_id, forced=forced)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {exc}",
        )
    
@router.get(
    "/entities/{entity_id}",
    summary="Consultar Entity (Enterprise o PBX)",
)
async def get_entity(
    entity_id: str,
    service: PbxEntityService = Depends(get_service),
) -> Dict[str, Any]:
    """
    Consulta la información completa de una **Entity**.

    - El parámetro `entity_id` es el `entityId` en Mavenir.
    - Puede ser:
        * **EntityId Enterprise**, por ejemplo:
          `576084366100@PONAL_FLORENCIA.co`
        * **EntityId PBX**, por ejemplo:
          `576084366100-tg-0@siptrunk.movistar.co`
    """
    try:
        return await service.get_entity(entity_id)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {exc}",
        )