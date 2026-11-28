"""Health check API endpoints."""

from datetime import datetime, timezone
from fastapi import APIRouter
from backend.config import SAMPLE_INCIDENTS_PATH, ROADS_PATH, CLEANED_DATA_PATH
from backend.models.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    """Return system operational status and data file availability check."""
    data_files = {
        'sample_incidents.csv': SAMPLE_INCIDENTS_PATH.exists(),
        'roads.csv': ROADS_PATH.exists(),
        'cleaned_incidents.csv': CLEANED_DATA_PATH.exists()
    }

    all_critical_present = data_files['sample_incidents.csv'] and data_files['roads.csv']
    status_str = "healthy" if all_critical_present else "degraded"

    return HealthResponse(
        status=status_str,
        timestamp=datetime.now(timezone.utc).isoformat(),
        data_files=data_files
    )
