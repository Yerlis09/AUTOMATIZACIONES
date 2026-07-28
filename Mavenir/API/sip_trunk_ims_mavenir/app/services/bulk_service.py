# app/services/bulk_service.py
from typing import List, Set

import pandas as pd
from fastapi import UploadFile

from app.schemas.bulk import BulkRowResult, BulkSummary
from app.schemas.entities import EntityType, PbxEntityRequest
from app.schemas.lines import LineCreate, LinesRequest, LineUsageType
from app.services.entities_service import PbxEntityService
from app.services.lines_service import PbxLinesService


class BulkProvisionService:
    """
    Procesa el Excel de Mavenir y crea:
    - Entity Enterprise
    - Entity PBX
    - Pilot / Main / Wildcard / Distinct lines

    Solo contabiliza como creados aquellos que Mavenir
    respondió con código 2xx.
    """

    def __init__(
        self,
        entity_service: PbxEntityService | None = None,
        lines_service: PbxLinesService | None = None,
    ) -> None:
        self.entity_service = entity_service or PbxEntityService()
        self.lines_service = lines_service or PbxLinesService()

    async def process_file(self, file: UploadFile) -> BulkSummary:
        # Leemos el Excel SIEMPRE como texto para no dañar números.
        df = pd.read_excel(
            file.file,
            sheet_name="Consolidado MAVENIR",
            dtype=str,
        ).fillna("")

        # IDs sobre los que ya intentamos crear algo
        attempted_enterprises: Set[str] = set()
        attempted_pbx: Set[str] = set()

        # Contadores REALES (solo 2xx)
        enterprises_created = 0
        pbx_created = 0
        total_lines_created = 0

        # Solo para referencia / depuración
        enterprise_ids: List[str] = []
        pbx_ids: List[str] = []

        row_results: List[BulkRowResult] = []

        for idx, row in df.iterrows():
            row_result = BulkRowResult(row_index=idx)

            # --------------------------
            # 1) Enterprise
            # --------------------------
            enterprise_id = row.get("EntityEnterprise,entityId", "").strip()
            if enterprise_id:
                row_result.enterprise_id = enterprise_id

                # Evitar pegarle mil veces a Mavenir por el mismo ID
                if enterprise_id not in attempted_enterprises:
                    attempted_enterprises.add(enterprise_id)

                    max_calls_raw = row.get(
                        "EntityEnterprise,settings,value", "30"
                    ) or "30"
                    try:
                        max_calls = int(max_calls_raw)
                    except ValueError:
                        max_calls = 30

                    parent_id = str(row.get("EntityEnterprise,parentId", "")).strip()

                    ent_req = PbxEntityRequest(
                        entityType=EntityType.ENTERPRISE,
                        entity_id=enterprise_id,
                        parent_id=parent_id,
                        max_active_calls=max_calls,
                        # Para Enterprise normalmente no usas entityDomain;
                        # en el esquema ya lo tienes como requerido solo a nivel PBX.
                        entityDomain="",  # o un valor por defecto si tu modelo lo exige
                    )

                    ent_resp = await self.entity_service.create_entity(ent_req)
                    raw = ent_resp.raw_response or {}
                    status = raw.get("status_code", 0)
                    error = raw.get("error", False)

                    # Solo contamos si realmente fue 2xx y sin error
                    if 200 <= status < 300 and not error:
                        enterprises_created += 1
                        enterprise_ids.append(enterprise_id)

            # --------------------------
            # 2) PBX
            # --------------------------
            pbx_id = row.get("EntityPBX,entityId", "").strip()
            if pbx_id:
                row_result.pbx_id = pbx_id

                if pbx_id not in attempted_pbx:
                    attempted_pbx.add(pbx_id)

                    max_calls_raw = row.get("EntityPBX,settings,value", "30") or "30"
                    try:
                        max_calls = int(max_calls_raw)
                    except ValueError:
                        max_calls = 30

                    pbx_parent_id = str(row.get("EntityPBX,parentId", "")).strip()
                    pbx_domain = str(row.get("EntityPBX,entityDomain", "")).strip()

                    pbx_req = PbxEntityRequest(
                        entityType=EntityType.PBX,
                        entity_id=pbx_id,
                        parent_id=pbx_parent_id,
                        max_active_calls=max_calls,
                        entityDomain=pbx_domain,
                    )

                    pbx_resp = await self.entity_service.create_entity(pbx_req)
                    raw = pbx_resp.raw_response or {}
                    status = raw.get("status_code", 0)
                    error = raw.get("error", False)

                    if 200 <= status < 300 and not error:
                        pbx_created += 1
                        pbx_ids.append(pbx_id)

            # --------------------------
            # 3) Lines (pilot, main, wildcard, distinct)
            # --------------------------
            lines_to_create: List[LineCreate] = []

            # Pilot
            pilot_number = row.get("EntityPilot,Line,number", "").strip()
            pilot_entity = row.get("EntityPilot,Line,entityId", "").strip()
            if pilot_number and pilot_entity:
                lines_to_create.append(
                    LineCreate(
                        entity_id=pilot_entity,
                        usage_type=LineUsageType.PILOT,
                        number=pilot_number,
                    )
                )

            # Main
            main_number = row.get("EntityMain,Line,number", "").strip()
            main_entity = row.get("EntityMain,Line,entityId", "").strip()
            if main_number and main_entity:
                lines_to_create.append(
                    LineCreate(
                        entity_id=main_entity,
                        usage_type=LineUsageType.MAIN,
                        number=main_number,
                    )
                )

            # Wildcard range
            w_start = row.get("EntityWilcard,Line,numberStart", "").strip()
            w_end = row.get("EntityWilcard,Line,numberEnd", "").strip()
            w_entity = row.get("EntityWilcard,Line,entityId", "").strip()
            w_infix_raw = row.get("EntityWilcard,Line,infix", "").strip()
            if w_start and w_end and w_entity:
                w_infix = w_infix_raw.lower() == "true"
                lines_to_create.append(
                    LineCreate(
                        entity_id=w_entity,
                        usage_type=LineUsageType.WILDCARD,
                        number_start=w_start,
                        number_end=w_end,
                        infix=w_infix,
                    )
                )

            # Distinct 1
            d1 = row.get("EntityDisctinct,Line,number", "").strip()
            d1_entity = row.get("EntityDisctinct,Line,entityId", "").strip()
            if d1 and d1_entity:
                lines_to_create.append(
                    LineCreate(
                        entity_id=d1_entity,
                        usage_type=LineUsageType.DISTINCT,
                        number=d1,
                        infix=True,
                    )
                )

            # Distinct 2 (si viene)
            d2 = row.get("EntityDisctinct,Line,number.1", "").strip()
            d2_entity = row.get("EntityDisctinct,Line,entityId.1", "").strip()
            if d2 and d2_entity:
                lines_to_create.append(
                    LineCreate(
                        entity_id=d2_entity,
                        usage_type=LineUsageType.DISTINCT,
                        number=d2,
                        infix=True,
                    )
                )

            # Llamar a Mavenir para las líneas de esta fila
            if lines_to_create:
                lines_resp = await self.lines_service.create_lines(
                    LinesRequest(lines=lines_to_create)
                )
                # IMPORTANTE: aquí asumimos que lines_resp
                # solo contiene líneas que tuvieron status 2xx.
                row_result.lines_created = len(lines_resp)
                total_lines_created += len(lines_resp)

            row_results.append(row_result)

        return BulkSummary(
            total_rows=len(df),
            enterprises_created=enterprises_created,
            pbx_created=pbx_created,
            lines_created=total_lines_created,
        )