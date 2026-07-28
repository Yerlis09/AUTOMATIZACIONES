# app/schemas/entities.py
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, model_validator



class EntityType(str, Enum):
    ENTERPRISE = "Enterprise"
    PBX = "PBX"


class PbxEntityRequest(BaseModel):
    """
    Request que recibe la API para crear Enterprise o PBX.
    - Para Enterprise NO es necesario `entityDomain`.
    - Para PBX `entityDomain` es obligatorio (dominio SIP).
    """
    entityType: EntityType = Field(..., description="Enterprise o PBX")

    # Estos van directico al JSON de Mavenir
    entity_id: str = Field(
        ...,
        description=(
            "ID de la entidad en Mavenir, ej: "
            '"576015968686@PONAL_CUNDINAMARCA.co" o '
            '"576015968686-tg-0@siptrunk.movistar.co"'
        ),
    )
    parent_id: str = Field(
        ...,
        description=(
            'Para Enterprise: "000000001" (Service Provider). '
            'Para PBX: entityId del Enterprise.'
        ),
    )
    max_active_calls: int = Field(
        30,
        description="Valor para settings.maxActiveCalls (por defecto 30).",
    )
    entityDomain: Optional[str] = Field(
        None,
        description=(
            'Solo para PBX: dominio SIP, por ejemplo "siptrunk.movistar.co". '
            "Para Enterprise puede omitirse."
        ),
    )

    @model_validator(mode="after")
    def validate_entity_domain_for_pbx(self) -> "PbxEntityRequest":
        """
        Reglas:
        - Si es PBX -> entityDomain es obligatorio.
        - Si es Enterprise -> entityDomain se ignora.
        """
        if self.entityType == EntityType.PBX and not self.entityDomain:
            raise ValueError(
                "Para entityType='PBX' el campo 'entityDomain' es obligatorio "
                '(ejemplo: "siptrunk.movistar.co").'
            )
        return self


class PbxEntityResponse(BaseModel):
    """
    Lo que tu API le devuelve al consumidor después de llamar a Mavenir.
    """
    entityType: EntityType
    entity_id: str
    raw_response: dict | None = None


class PbxEntityUpdate(BaseModel):
    """
    Datos que el usuario puede actualizar sobre una Entity.

    - entityType: tipo de entidad ("Enterprise" o "PBX").
    - parent_id: solo aplica realmente a PBX (columna EntityPBX,parentId).
    - max_active_calls: valor de settings,value (maxActiveCalls).
    """
    entityType: EntityType = Field(..., description="Enterprise o PBX")
    parent_id: Optional[str] = None
    max_active_calls: Optional[int] = Field(
        default=None,
        ge=1,
        description="Nuevo valor para maxActiveCalls (llamadas/sesiones simultáneas)",
    )