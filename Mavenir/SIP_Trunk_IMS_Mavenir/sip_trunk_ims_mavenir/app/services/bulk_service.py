# app/services/bulk_service.py
from typing import List, Set

import pandas as pd
from fastapi import UploadFile

from app.schemas.bulk import BulkSummary, ProvisionItem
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
        df = pd.read_excel(
            file.file,
            sheet_name="Consolidado MAVENIR",
            dtype=str,
        ).fillna("")

        attempted_enterprises: Set[str] = set()
        attempted_pbx: Set[str] = set()
        attempted_lines: Set[str] = set()

        registered_map: dict[str, ProvisionItem] = {}
        not_registered_map: dict[str, ProvisionItem] = {}

        enterprises_created = 0
        pbx_created = 0
        total_lines_created = 0

        def is_registered(status_code: int, already_exists: bool) -> bool:
            if 200 <= status_code < 300:
                return True
            if status_code == 409 and already_exists:
                return True
            return False

        def add_item(item: ProvisionItem) -> None:
            key = (
                f"{item.kind}:{item.identifier}"
                if item.kind != "line"
                else f"line:{item.usage_type}:{item.entity_id}:{item.identifier}"
            )

            # evita repetidos (solo una vez)
            if key in registered_map or key in not_registered_map:
                return

            if is_registered(item.status_code, bool(item.body is not None and item.status_code == 409) and True):
                # OJO: el criterio real de already_exists lo tomamos del raw en líneas
                registered_map[key] = item
            else:
                not_registered_map[key] = item

        for _, row in df.iterrows():
            # --------------------------
            # 1) Enterprise
            # --------------------------
            enterprise_id = row.get("EntityEnterprise,entityId", "").strip()
            if enterprise_id and enterprise_id not in attempted_enterprises:
                attempted_enterprises.add(enterprise_id)

                max_calls_raw = row.get("EntityEnterprise,settings,value", "30") or "30"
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
                    entityDomain="",
                )

                ent_resp = await self.entity_service.create_entity(ent_req)
                raw = ent_resp.raw_response or {}

                status_code = int(raw.get("status_code", 0) or 0)
                already_exists = bool(raw.get("already_exists", False))

                item = ProvisionItem(
                    kind="enterprise",
                    identifier=enterprise_id,
                    status_code=status_code,
                    body=raw.get("body"),
                )

                # registrar en lista limpia
                key = f"enterprise:{enterprise_id}"
                if is_registered(status_code, already_exists):
                    registered_map[key] = item
                    if 200 <= status_code < 300:
                        enterprises_created += 1
                else:
                    not_registered_map[key] = item

            # --------------------------
            # 2) PBX
            # --------------------------
            pbx_id = row.get("EntityPBX,entityId", "").strip()
            if pbx_id and pbx_id not in attempted_pbx:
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

                status_code = int(raw.get("status_code", 0) or 0)
                already_exists = bool(raw.get("already_exists", False))

                item = ProvisionItem(
                    kind="pbx",
                    identifier=pbx_id,
                    status_code=status_code,
                    body=raw.get("body"),
                )

                key = f"pbx:{pbx_id}"
                if is_registered(status_code, already_exists):
                    registered_map[key] = item
                    if 200 <= status_code < 300:
                        pbx_created += 1
                else:
                    not_registered_map[key] = item

            # --------------------------
            # 3) Lines
            # --------------------------
            lines_to_create: List[LineCreate] = []

            pilot_number = row.get("EntityPilot,Line,number", "").strip()
            pilot_entity = row.get("EntityPilot,Line,entityId", "").strip()
            if pilot_number and pilot_entity:
                lines_to_create.append(LineCreate(entity_id=pilot_entity, usage_type=LineUsageType.PILOT, number=pilot_number))

            main_number = row.get("EntityMain,Line,number", "").strip()
            main_entity = row.get("EntityMain,Line,entityId", "").strip()
            if main_number and main_entity:
                lines_to_create.append(LineCreate(entity_id=main_entity, usage_type=LineUsageType.MAIN, number=main_number))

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

            d1 = row.get("EntityDisctinct,Line,number", "").strip()
            d1_entity = row.get("EntityDisctinct,Line,entityId", "").strip()
            if d1 and d1_entity:
                lines_to_create.append(LineCreate(entity_id=d1_entity, usage_type=LineUsageType.DISTINCT, number=d1, infix=True))

            d2 = row.get("EntityDisctinct,Line,number.1", "").strip()
            d2_entity = row.get("EntityDisctinct,Line,entityId.1", "").strip()
            if d2 and d2_entity:
                lines_to_create.append(LineCreate(entity_id=d2_entity, usage_type=LineUsageType.DISTINCT, number=d2, infix=True))

            # dedupe antes de llamar
            unique_lines: List[LineCreate] = []
            for ln in lines_to_create:
                if ln.usage_type == LineUsageType.WILDCARD:
                    ident = f"{ln.number_start}-{ln.number_end}"
                else:
                    ident = ln.number

                lkey = f"{ln.usage_type.value}:{ln.entity_id}:{ident}:{ln.infix}"
                if lkey in attempted_lines:
                    continue
                attempted_lines.add(lkey)
                unique_lines.append(ln)

            if unique_lines:
                results = await self.lines_service.create_lines_results(LinesRequest(lines=unique_lines))

                for r in results:
                    line: LineCreate = r["line"]
                    identifier = r["identifier"]
                    status_code = int(r["status_code"])
                    already_exists = bool(r["already_exists"])

                    item = ProvisionItem(
                        kind="line",
                        usage_type=line.usage_type,
                        identifier=identifier,
                        entity_id=line.entity_id,
                        status_code=status_code,
                        body=r.get("body"),
                    )

                    key = f"line:{line.usage_type}:{line.entity_id}:{identifier}"
                    if is_registered(status_code, already_exists):
                        registered_map[key] = item
                        if 200 <= status_code < 300:
                            total_lines_created += 1
                    else:
                        not_registered_map[key] = item

        return BulkSummary(
            total_rows=len(df),
            enterprises_created=enterprises_created,
            pbx_created=pbx_created,
            lines_created=total_lines_created,
            registered=list(registered_map.values()),
            not_registered=list(not_registered_map.values()),
        )
