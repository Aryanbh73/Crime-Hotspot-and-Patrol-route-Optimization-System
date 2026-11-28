"""API endpoints for road network inspection, Dijkstra routing, OSRM real road navigation, and graph traversals."""

from typing import List
from fastapi import APIRouter, HTTPException, status
from backend.models.schemas import (
    RoadNetworkResponse,
    ShortestPathRequest,
    ShortestPathResponse,
    TraversalRequest,
    TraversalResponse,
    EdgeInfo,
    RoadRouteRequest,
    RoadRouteResponse,
    PatrolRouteRequest,
    PatrolRouteResponse,
    RoutingLocation
)
from backend.services.routing_service import (
    get_network_info,
    find_shortest_path,
    get_bfs_traversal,
    get_dfs_traversal,
    get_osrm_route,
    get_patrol_route,
    get_routing_locations
)

router = APIRouter(prefix="/routing", tags=["Routing"])


@router.get("/locations", response_model=List[RoutingLocation])
def list_routing_locations() -> List[RoutingLocation]:
    """Retrieve all available routing points including Priority Hotspots and Police Stations."""
    try:
        locs = get_routing_locations()
        return [RoutingLocation(**l) for l in locs]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch routing locations: {str(exc)}"
        ) from exc


@router.post("/road-route", response_model=RoadRouteResponse)
def compute_road_route(request: RoadRouteRequest) -> RoadRouteResponse:
    """Compute the shortest feasible route following actual roads via OpenStreetMap / OSRM."""
    try:
        result = get_osrm_route(
            start_lat=request.start_lat,
            start_lon=request.start_lon,
            end_lat=request.end_lat,
            end_lon=request.end_lon,
            start_name=request.start_name or "Origin",
            end_name=request.end_name or "Destination"
        )
        return RoadRouteResponse(**result)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Road route calculation failed: {str(exc)}"
        ) from exc


@router.post("/patrol-route", response_model=PatrolRouteResponse)
def compute_patrol_route(request: PatrolRouteRequest) -> PatrolRouteResponse:
    """Compute an optimized multi-stop patrol route visiting multiple high-priority crime hotspots."""
    try:
        stops_payload = [s.model_dump() for s in request.stops]
        result = get_patrol_route(
            stops=stops_payload,
            roundtrip=request.roundtrip or False
        )
        return PatrolRouteResponse(**result)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Patrol route optimization failed: {str(exc)}"
        ) from exc


@router.get("/nodes", response_model=RoadNetworkResponse)
def get_road_network_nodes() -> RoadNetworkResponse:
    """Retrieve all road network nodes, edges, and connectivity metrics."""
    try:
        info = get_network_info()
        edges = [EdgeInfo(**e) for e in info['edges']]
        return RoadNetworkResponse(
            nodes=info['nodes'],
            edges=edges,
            total_nodes=info['total_nodes'],
            total_edges=info['total_edges']
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load road network: {str(exc)}"
        ) from exc


@router.post("/shortest-path", response_model=ShortestPathResponse)
def compute_shortest_path(request: ShortestPathRequest) -> ShortestPathResponse:
    """Compute the optimal shortest path between two network nodes using Dijkstra's algorithm."""
    try:
        start_id = request.get_start()
        end_id = request.get_end()
        result = find_shortest_path(start=start_id, end=end_id)
        return ShortestPathResponse(**result)
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(val_err)
        ) from val_err
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Routing calculation failed: {str(exc)}"
        ) from exc


@router.post("/bfs", response_model=TraversalResponse)
def run_bfs(request: TraversalRequest) -> TraversalResponse:
    """Execute Breadth-First Search traversal from a specified origin node."""
    try:
        start_id = request.get_start()
        result = get_bfs_traversal(start=start_id)
        return TraversalResponse(**result)
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(val_err)
        ) from val_err
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"BFS traversal failed: {str(exc)}"
        ) from exc


@router.post("/dfs", response_model=TraversalResponse)
def run_dfs(request: TraversalRequest) -> TraversalResponse:
    """Execute Depth-First Search traversal from a specified origin node."""
    try:
        start_id = request.get_start()
        result = get_dfs_traversal(start=start_id)
        return TraversalResponse(**result)
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(val_err)
        ) from val_err
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"DFS traversal failed: {str(exc)}"
        ) from exc
