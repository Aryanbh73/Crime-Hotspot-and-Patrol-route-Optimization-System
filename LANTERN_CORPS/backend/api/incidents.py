"""API endpoints for incident records management, upload, cleaning, and summaries."""

from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from backend.models.schemas import (
    IncidentRecord,
    IncidentUploadResponse,
    IncidentCleaningResponse,
    IncidentSummaryResponse
)
from backend.services.incident_service import (
    get_all_incidents,
    upload_and_validate,
    clean_and_save,
    get_incident_summary
)

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get("/", response_model=List[IncidentRecord])
def list_incidents() -> List[IncidentRecord]:
    """Retrieve all available incident records."""
    try:
        incidents = get_all_incidents()
        return [IncidentRecord(**rec) for rec in incidents]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load incidents: {str(exc)}"
        ) from exc


@router.post("/upload", response_model=IncidentUploadResponse)
async def upload_incidents(file: UploadFile = File(...)) -> IncidentUploadResponse:
    """Upload a new incidents CSV file, validate schema, and store preview."""
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a .csv extension."
        )

    try:
        content = await file.read()
        result = upload_and_validate(content, filename=file.filename)
        return IncidentUploadResponse(**result)
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(val_err)
        ) from val_err
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process uploaded file: {str(exc)}"
        ) from exc


@router.post("/clean", response_model=IncidentCleaningResponse)
def clean_incidents_data() -> IncidentCleaningResponse:
    """Execute the data cleaning pipeline and save standardized incident records."""
    try:
        result = clean_and_save()
        return IncidentCleaningResponse(**result)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cleaning pipeline failed: {str(exc)}"
        ) from exc


@router.get("/summary", response_model=IncidentSummaryResponse)
def get_summary() -> IncidentSummaryResponse:
    """Retrieve aggregate distribution statistics for incidents."""
    try:
        summary = get_incident_summary()
        return IncidentSummaryResponse(**summary)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate incident summary: {str(exc)}"
        ) from exc
