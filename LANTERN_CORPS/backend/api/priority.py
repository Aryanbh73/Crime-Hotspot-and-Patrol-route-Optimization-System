"""API endpoints for hotspot priority scoring and resource allocation ranking."""

from fastapi import APIRouter, HTTPException, status
from backend.models.schemas import (
    PriorityCalculateRequest,
    PriorityResponse,
    PriorityRankedHotspot
)
from backend.services.priority_service import (
    calculate_priorities,
    get_ranked_priorities
)

router = APIRouter(prefix="/priority", tags=["Priority"])


@router.get("/", response_model=PriorityResponse)
def get_priority_ranking() -> PriorityResponse:
    """Retrieve ranked hotspots ordered by multi-criteria priority scores."""
    try:
        ranked = get_ranked_priorities()
        from backend.services.priority_service import _last_weights
        return PriorityResponse(
            ranked_hotspots=[PriorityRankedHotspot(**item) for item in ranked],
            weights_used=_last_weights
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch priority rankings: {str(exc)}"
        ) from exc


@router.post("/calculate", response_model=PriorityResponse)
def recalculate_priorities(request: PriorityCalculateRequest = PriorityCalculateRequest()) -> PriorityResponse:
    """Recompute hotspot priority scores using custom or default criteria weights."""
    try:
        custom_weights = {}
        if request.frequency is not None:
            custom_weights['frequency'] = request.frequency
        if request.severity is not None:
            custom_weights['severity'] = request.severity
        if request.recency is not None:
            custom_weights['recency'] = request.recency

        result = calculate_priorities(weights=custom_weights if custom_weights else None)
        return PriorityResponse(
            ranked_hotspots=[PriorityRankedHotspot(**item) for item in result['ranked_hotspots']],
            weights_used=result['weights_used']
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Priority calculation failed: {str(exc)}"
        ) from exc
