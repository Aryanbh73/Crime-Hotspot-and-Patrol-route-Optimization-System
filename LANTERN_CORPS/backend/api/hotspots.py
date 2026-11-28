"""API endpoints for spatial DBSCAN clustering and hotspot discovery."""

from typing import List
from fastapi import APIRouter, HTTPException, status
from backend.models.schemas import (
    DetectHotspotsRequest,
    DetectHotspotsResponse,
    HotspotSummary
)
from backend.services.hotspot_service import (
    detect_and_summarize,
    get_hotspots,
    get_hotspot_by_id
)

router = APIRouter(prefix="/hotspots", tags=["Hotspots"])


@router.post("/detect", response_model=DetectHotspotsResponse)
def detect_incident_hotspots(request: DetectHotspotsRequest = DetectHotspotsRequest()) -> DetectHotspotsResponse:
    """Run DBSCAN clustering on incident coordinates and extract hotspot profiles."""
    try:
        result = detect_and_summarize(eps_km=request.eps_km, min_samples=request.min_samples)
        return DetectHotspotsResponse(**result)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Hotspot detection failed: {str(exc)}"
        ) from exc


@router.get("/", response_model=List[HotspotSummary])
def list_hotspots() -> List[HotspotSummary]:
    """Retrieve all identified hotspots from cache or previous detection run."""
    try:
        hotspots = get_hotspots()
        return [HotspotSummary(**h) for h in hotspots]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve hotspots: {str(exc)}"
        ) from exc


@router.get("/{hotspot_id}", response_model=HotspotSummary)
def get_hotspot_details(hotspot_id: int) -> HotspotSummary:
    """Retrieve detailed profile for an individual hotspot by cluster ID."""
    hotspot = get_hotspot_by_id(hotspot_id)
    if hotspot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Hotspot cluster with ID {hotspot_id} not found."
        )
    return HotspotSummary(**hotspot)
