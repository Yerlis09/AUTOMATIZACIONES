# app/schemas/bulk.py
from __future__ import annotations

from typing import Any, List, Literal, Optional

from pydantic import BaseModel, Field

from app.schemas.lines import LineUsageType


class BulkRowResult(BaseModel):
    """
    (Opcional) Si ya no quieres resultados por fila, puedes borrar esta clase.
    La dejo para no romper imports si la estás usando en otro lado.
    """
    row_index: int
    enterprise_id: str | None = None
    pbx_id: str | None = None
    lines_created: int = 0


class ProvisionItem(BaseModel):
    """
    Item único (sin repetidos) para mostrar en Swagger.
    - enterprise: identifier = enterprise_id
    - pbx:        identifier = pbx_id
    - line:       identifier = number o "start-end"
    """
    kind: Literal["enterprise", "pbx", "line"]

    # Solo aplica para líneas
    usage_type: Optional[LineUsageType] = None

    # enterprise_id / pbx_id / number o "start-end"
    identifier: str

    # Solo aplica para líneas (entityId del PBX)
    entity_id: Optional[str] = None

    # Resultado final (después de reintentos si aplica)
    status_code: int
    body: Any = None


class BulkSummary(BaseModel):
    total_rows: int
    enterprises_created: int
    pbx_created: int
    lines_created: int

    # Vista limpia:
    registered: List[ProvisionItem] = Field(default_factory=list)
    not_registered: List[ProvisionItem] = Field(default_factory=list)
