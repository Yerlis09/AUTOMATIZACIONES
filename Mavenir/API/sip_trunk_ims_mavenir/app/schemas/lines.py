# app/schemas/lines.py
from enum import Enum
from typing import Optional, List, Dict

from pydantic import BaseModel, Field, model_validator


class LineUsageType(str, Enum):
    PILOT = "pilot"
    MAIN = "main"
    DISTINCT = "distinct"
    WILDCARD = "wildcard"


class LineCreate(BaseModel):
    """
    Representa UNA línea que se va a crear en Mavenir.
    El JSON final depende de usage_type:

    - pilot / main / distinct -> usa 'number'
    - wildcard                -> usa 'numberStart' y 'numberEnd'
    """
    entity_id: str = Field(
        ...,
        description="entityId del PBX o recurso al que pertenece la línea",
    )
    usage_type: LineUsageType = Field(...)

    # Para pilot / main / distinct:
    number: Optional[str] = Field(
        default=None,
        description="Número único para pilot/main/distinct",
    )

    # Para wildcard:
    number_start: Optional[str] = Field(
        default=None,
        description="Inicio del rango (solo wildcard)",
    )
    number_end: Optional[str] = Field(
        default=None,
        description="Fin del rango (solo wildcard)",
    )

    # Solo aplica cuando lo envíes (distinct / wildcard)
    infix: Optional[bool] = Field(
        default=None,
        description="true/false según se requiera en distinct/wildcard",
    )

    @model_validator(mode="after")
    def validate_line(self) -> "LineCreate":
        """
        Valida la combinación de campos según el tipo de línea.
        (Usamos model_validator porque en Pydantic v2 ya no se recomienda
        el viejo @validator con field/config).
        """
        # pilot / main / distinct -> requieren 'number'
        if self.usage_type in {
            LineUsageType.PILOT,
            LineUsageType.MAIN,
            LineUsageType.DISTINCT,
        }:
            if not self.number or not self.number.strip():
                raise ValueError(
                    f"'number' es obligatorio para {self.usage_type.value}"
                )

        # wildcard -> requieren number_start y number_end
        if self.usage_type == LineUsageType.WILDCARD:
            if not self.number_start or not self.number_end:
                raise ValueError(
                    "'number_start' y 'number_end' son obligatorios para 'wildcard'"
                )

        return self


class LinesRequest(BaseModel):
    """
    Request masivo para crear varias líneas en una sola llamada.
    """
    lines: List[LineCreate]


class LineCreated(BaseModel):
    usage_type: LineUsageType
    number: str
    raw_response: Dict | None = None
