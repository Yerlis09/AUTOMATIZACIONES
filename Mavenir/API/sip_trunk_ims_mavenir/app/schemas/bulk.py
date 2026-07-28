# app/schemas/bulk.py
from typing import Dict, List

from pydantic import BaseModel


class BulkRowResult(BaseModel):
    row_index: int
    enterprise_id: str | None = None
    pbx_id: str | None = None
    lines_created: int = 0


class BulkSummary(BaseModel):
    total_rows: int
    enterprises_created: int
    pbx_created: int
    lines_created: int
