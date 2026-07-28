# app/services/entities_service.py
from typing import Any, Dict

from app.core.mavenir_client import MavenirClient
from app.schemas.entities import EntityType, PbxEntityRequest, PbxEntityResponse, PbxEntityUpdate


class PbxEntityService:
    """
    Lógica para construir el JSON y llamar a Mavenir.
    """

    def __init__(self, client: MavenirClient | None = None) -> None:
        self.client = client or MavenirClient()

    def _build_payload(self, req: PbxEntityRequest) -> Dict:
        """
        Convierte el PbxEntityRequest en el JSON que espera Mavenir:
        {
          "Entity": {
            "entityId": "...",
            "entityType": "Enterprise" | "PBX",
            "parentId": "...",
            "status": "Active",
            "additionalType": "Dynamic",
            "entityDomain": "...",       # SOLO PBX
            "settings": [
              { "name": "maxActiveCalls", "value": ["30"] }
            ]
          }
        }
        """
        entity: Dict[str, Any] = {
            "entityId": req.entity_id,
            "entityType": req.entityType.value,
            "parentId": req.parent_id,
            "status": "Active",
            "additionalType": "Dynamic",
            "settings": [
                {
                    "name": "maxActiveCalls",
                    "value": [str(req.max_active_calls)],
                }
            ],
        }

        # Solo PBX: enviamos entityDomain a Mavenir
        if req.entityType == EntityType.PBX and req.entityDomain:
            entity["entityDomain"] = req.entityDomain

        return {"Entity": entity}

    async def create_entity(self, req: PbxEntityRequest) -> PbxEntityResponse:
        payload = self._build_payload(req)
        raw = await self.client.create_entity(payload)
        entity = raw.get("Entity", {})

        return PbxEntityResponse(
            entityType=req.entityType,
            entity_id=entity.get("entityId", req.entity_id),
            raw_response=raw,
        )
    
    def _build_entity_payload_for_update(
        self,
        entity_id: str,
        data: PbxEntityUpdate,
    ) -> Dict[str, Any]:
        """
        Construye el JSON que espera Mavenir para el PUT de actualización.

        Solo toca:
        - maxActiveCalls (Enterprise + PBX)
        - parentId (solo PBX, según tu plantilla)
        """
        entity_type = data.entityType.value  # "Enterprise" o "PBX"

        base: Dict[str, Any] = {
            "entityId": entity_id,
            "entityType": entity_type,
            "status": "Active",
        }

        # parentId solo tiene sentido para PBX (columna EntityPBX,parentId)
        if data.entityType == EntityType.PBX and data.parent_id:
            base["parentId"] = data.parent_id

        # En tu flujo, las entities son Dynamic
        base["additionalType"] = "Dynamic"

        settings: list[Dict[str, Any]] = []
        if data.max_active_calls is not None:
            settings.append(
                {
                    "name": "maxActiveCalls",
                    "value": [str(data.max_active_calls)],
                }
            )

        payload: Dict[str, Any] = {"Entity": base}
        if settings:
            payload["Entity"]["settings"] = settings

        return payload

    async def update_entity(
        self,
        entity_id: str,
        data: PbxEntityUpdate,
    ) -> Dict[str, Any]:
        """
        Actualiza una Entity (Enterprise o PBX) en Mavenir.

        - Enterprise:
            * maxActiveCalls (EntityEnterprise,settings,value)
        - PBX:
            * parentId (EntityPBX,parentId)
            * maxActiveCalls (EntityPBX,settings,value)
        """
        body = self._build_entity_payload_for_update(entity_id, data)
        raw = await self.client.update_entity(entity_id, body)
        return raw
    
    async def delete_entity(self, entity_id: str, forced: bool = False) -> Dict[str, Any]:
        """
        Elimina una Entity en Mavenir.

        - Si forced = False -> DELETE normal (solo la Entity).
        - Si forced = True  -> DELETE con ?forced=true (borra también PBX/lines descendientes).
        """
        return await self.client.delete_entity(entity_id, forced=forced)
    
    async def get_entity(self, entity_id: str) -> Dict[str, Any]:
        """
        Consulta una Entity en Mavenir (Enterprise o PBX).
        """
        return await self.client.get_entity(entity_id)