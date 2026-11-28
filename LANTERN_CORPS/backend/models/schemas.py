"""Pydantic schemas for request and response validation in the API."""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


# ==========================================
# Health Schemas
# ==========================================

class HealthResponse(BaseModel):
    """Schema for system health check response."""
    status: str = Field(..., description="System health status (e.g., 'healthy')")
    timestamp: str = Field(..., description="ISO 8601 current timestamp")
    data_files: Dict[str, bool] = Field(..., description="Availability status of critical data files")


# ==========================================
# Incident Schemas
# ==========================================

class IncidentRecord(BaseModel):
    """Schema representing an individual crime/incident record."""
    incident_id: str
    area: str
    latitude: float
    longitude: float
    severity: int
    incident_type: str
    date: str


class IncidentUploadResponse(BaseModel):
    """Schema for CSV upload confirmation."""
    message: str
    saved_filename: str
    total_rows: int
    preview: List[Dict[str, Any]]


class CleaningSummary(BaseModel):
    """Summary of data cleaning metrics."""
    total_original: int
    total_cleaned: int
    removed_duplicates: int
    invalid_coords: int
    missing_values: int
    invalid_severities: int


class IncidentCleaningResponse(BaseModel):
    """Schema for incident cleaning endpoint response."""
    message: str
    cleaned_file_path: str
    summary: CleaningSummary


class IncidentSummaryResponse(BaseModel):
    """Schema for aggregated incident statistics."""
    total_incidents: int
    cleaned_count: Optional[int] = None
    total_areas: Optional[int] = None
    avg_severity: Optional[float] = None
    by_type: Dict[str, int]
    by_area: Dict[str, int]
    by_month: Optional[Dict[str, int]] = None
    by_year: Optional[Dict[str, int]] = None
    by_city: Optional[Dict[str, int]] = None
    date_range: Dict[str, Optional[str]]
    severity_distribution: Dict[int, int]


# ==========================================
# Hotspot Schemas
# ==========================================

class DetectHotspotsRequest(BaseModel):
    """Request payload to initiate DBSCAN hotspot detection."""
    eps_km: float = Field(default=1.0, gt=0, description="DBSCAN epsilon radius in kilometers")
    min_samples: int = Field(default=3, ge=1, description="Minimum samples to form a dense cluster")


class HotspotSummary(BaseModel):
    """Summary details of an identified hotspot cluster."""
    cluster_id: int
    incident_count: int
    center_lat: float
    center_lon: float
    avg_severity: float
    latest_date: str
    incident_types: List[str]
    area: str
    city: Optional[str] = None
    most_common_crime: Optional[str] = None
    crime_category_distribution: Optional[Dict[str, int]] = None
    density: Optional[float] = None
    radius_km: Optional[float] = None
    priority_level: Optional[str] = None


class DetectHotspotsResponse(BaseModel):
    """Response returned upon hotspot detection."""
    total_clusters: int
    noise_points: int
    hotspots: List[HotspotSummary]


# ==========================================
# Priority Schemas
# ==========================================

class PriorityCalculateRequest(BaseModel):
    """Request payload for customizing priority scoring weights."""
    frequency: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Weight for incident frequency")
    severity: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Weight for average severity")
    recency: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Weight for recency")


class PriorityRankedHotspot(BaseModel):
    """Hotspot with calculated priority scores and rank."""
    cluster_id: int
    area: str
    city: Optional[str] = None
    incident_count: int
    center_lat: float
    center_lon: float
    avg_severity: float
    latest_date: str
    frequency_score: float
    severity_score: float
    recency_score: float
    priority_score: float
    rank: int
    priority_level: Optional[str] = None
    most_common_crime: Optional[str] = None
    incident_types: Optional[List[str]] = None
    density: Optional[float] = None
    radius_km: Optional[float] = None


class PriorityResponse(BaseModel):
    """Response containing ranked hotspots and the weights utilized."""
    ranked_hotspots: List[PriorityRankedHotspot]
    weights_used: Dict[str, float]


# ==========================================
# Routing Schemas
# ==========================================

class NodeInfo(BaseModel):
    """Representation of a node in the road network."""
    id: str
    node_id: Optional[str] = None
    name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class EdgeInfo(BaseModel):
    """Representation of a directed edge in the road network."""
    source: str
    destination: str
    weight: float


class RoadNetworkResponse(BaseModel):
    """Response describing the road network graph."""
    nodes: List[Any]
    edges: List[EdgeInfo]
    total_nodes: int
    total_edges: int


class ShortestPathRequest(BaseModel):
    """Request payload for finding shortest path between two nodes."""
    start: Optional[str] = Field(default=None, description="Starting node ID")
    end: Optional[str] = Field(default=None, description="Destination node ID")
    start_node: Optional[str] = Field(default=None, description="Alternative start node ID")
    end_node: Optional[str] = Field(default=None, description="Alternative end node ID")
    source: Optional[str] = Field(default=None, description="Alternative start node ID")
    destination: Optional[str] = Field(default=None, description="Alternative end node ID")

    def get_start(self) -> str:
        s = self.start or self.start_node or self.source
        if not s:
            raise ValueError("Start node identifier must be provided")
        return str(s)

    def get_end(self) -> str:
        e = self.end or self.end_node or self.destination
        if not e:
            raise ValueError("Destination node identifier must be provided")
        return str(e)


class ShortestPathResponse(BaseModel):
    """Response with shortest path solution."""
    success: bool
    path: List[str]
    route: Optional[List[str]] = None
    nodes: Optional[List[str]] = None
    total_cost: Optional[float] = None
    message: str


class TraversalRequest(BaseModel):
    """Request payload for BFS/DFS traversal."""
    start: Optional[str] = Field(default=None, description="Root node ID to initiate traversal from")
    start_node: Optional[str] = Field(default=None, description="Alternative root node ID")

    def get_start(self) -> str:
        s = self.start or self.start_node
        if not s:
            raise ValueError("Start node identifier must be provided")
        return str(s)


class TraversalResponse(BaseModel):
    """Response with graph traversal sequence."""
    start: str
    traversal_order: List[str]
    order: Optional[List[str]] = None
    traversal: Optional[List[str]] = None
    visited_count: int


# ==========================================
# Real Road & Patrol Routing Schemas (OSRM)
# ==========================================

class RoadRouteRequest(BaseModel):
    """Request payload for finding shortest feasible route following actual roads."""
    start_lat: float = Field(..., description="Origin latitude coordinate")
    start_lon: float = Field(..., description="Origin longitude coordinate")
    end_lat: float = Field(..., description="Destination latitude coordinate")
    end_lon: float = Field(..., description="Destination longitude coordinate")
    start_name: Optional[str] = Field(default="Origin", description="Friendly name of starting location")
    end_name: Optional[str] = Field(default="Destination", description="Friendly name of destination location")
    travel_mode: Optional[str] = Field(default="driving", description="Mode of travel: driving / patrol")


class RouteStep(BaseModel):
    """Turn-by-turn or street segment navigation instruction."""
    instruction: str
    distance_km: float
    duration_min: float
    name: Optional[str] = ""


class RoadRouteResponse(BaseModel):
    """Response containing road-following geometry, distance, ETA, and turns."""
    success: bool
    distance_km: float
    duration_min: float
    geometry: List[List[float]] = Field(..., description="Polyline coordinates as [lat, lon] pairs")
    steps: List[RouteStep] = Field(default_factory=list)
    summary: str
    start_name: str
    end_name: str
    engine: str = Field(default="OSRM", description="Routing engine used")
    error: Optional[str] = None


class PatrolStop(BaseModel):
    """A designated patrol stop / high-priority hotspot."""
    id: Optional[str] = None
    name: str
    lat: float
    lon: float
    incident_count: Optional[int] = None
    avg_severity: Optional[float] = None
    priority_level: Optional[str] = None


class PatrolRouteRequest(BaseModel):
    """Request payload for multi-stop patrol route optimization."""
    stops: List[PatrolStop] = Field(..., min_length=2, description="List of waypoints starting with origin")
    roundtrip: Optional[bool] = Field(default=False, description="Whether patrol returns to base/starting location")
    vehicle_mode: Optional[str] = Field(default="driving", description="Travel mode")


class PatrolRouteResponse(BaseModel):
    """Response containing optimized multi-hotspot patrol route."""
    success: bool
    total_distance_km: float
    total_duration_min: float
    ordered_stops: List[PatrolStop]
    geometry: List[List[float]] = Field(..., description="Combined road-following polyline as [lat, lon]")
    legs: List[Dict[str, Any]] = Field(default_factory=list)
    summary: str
    engine: str = Field(default="OSRM Multi-Stop Trip Optimizer")
    error: Optional[str] = None


class RoutingLocation(BaseModel):
    """A selectable location or hotspot for route planning."""
    id: str
    name: str
    latitude: float
    longitude: float
    type: str = Field(default="hotspot", description="'hotspot', 'station', or 'node'")
    incident_count: Optional[int] = None
    avg_severity: Optional[float] = None
    priority_level: Optional[str] = None
