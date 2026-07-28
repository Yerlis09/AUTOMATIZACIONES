# main.py
from fastapi import FastAPI

from app.api.bulk import router as bulk_router
from app.api.entities import router as entities_router
from app.api.lines import router as lines_router

app = FastAPI(title="SIP Trunk IMS Mavenir")

# prefix /pbx es solo un ejemplo, puedes usar /api si quieres
app.include_router(entities_router, prefix="/pbx")
app.include_router(lines_router, prefix="/pbx")
app.include_router(bulk_router, prefix="/pbx")