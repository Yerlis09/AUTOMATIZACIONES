# app/api/bulk.py
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from httpx import HTTPError

from app.schemas.bulk import BulkSummary
from app.services.bulk_service import BulkProvisionService

router = APIRouter(tags=["bulk"])


def get_service() -> BulkProvisionService:
    return BulkProvisionService()


@router.post(
    "/bulk",
    response_model=BulkSummary,
    status_code=status.HTTP_201_CREATED,
)
async def bulk_provision(
    file: UploadFile = File(...),
    service: BulkProvisionService = Depends(get_service),
):
    """
    Recibe un archivo Excel (.xlsx) con la hoja 'Consolidado MAVENIR'
    y crea de forma masiva:

    - Enterprises
    - PBX dinámicos
    - Pilot Number
    - Main Number
    - Wildcard ranges
    - Distinct numbers
    """
    if not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo debe ser .xlsx",
        )

    try:
        return await service.process_file(file)
    except HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Error llamando a Mavenir: {str(exc)}",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error procesando el archivo: {str(exc)}",
        )
