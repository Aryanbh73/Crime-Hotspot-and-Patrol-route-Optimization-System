"""Service providing road network graph operations, shortest path routing, and traversals."""

from typing import Dict, Any, Optional, List, Union
from backend.data_processing.data_loader import load_roads, load_road_nodes
from backend.routing.graph import Graph
from backend.routing.dijkstra import dijkstra
from backend.routing.traversal import bfs, dfs
from backend.routing.path_utils import reconstruct_path

# Module-level cached road network graph
_road_graph: Optional[Graph] = None


def load_road_network(reload: bool = False) -> Graph:
    """Build and cache the road network graph from roads.csv and road_nodes.csv.

    Args:
        reload: If True, forces reloading from disk.

    Returns:
        Graph instance populated with road network nodes and edges.
    """
    global _road_graph
    if _road_graph is None or reload:
        df = load_roads()
        graph = Graph(directed=True)

        # Load road node positions/metadata if available
        try:
            df_nodes = load_road_nodes()
            for _, r in df_nodes.iterrows():
                graph.add_node(
                    str(r['node_id']).strip(),
                    name=str(r.get('name', f"Sector {r['node_id']}")).strip(),
                    latitude=float(r['latitude']) if 'latitude' in r and pd_not_na(r['latitude']) else None,
                    longitude=float(r['longitude']) if 'longitude' in r and pd_not_na(r['longitude']) else None
                )
        except Exception:
            pass

        for _, row in df.iterrows():
            graph.add_edge(
                source=str(row['source']).strip(),
                destination=str(row['destination']).strip(),
                weight=float(row['weight'])
            )
        _road_graph = graph
    return _road_graph


def pd_not_na(val: Any) -> bool:
    try:
        import math
        return val is not None and not math.isnan(float(val))
    except Exception:
        return False


def find_shortest_path(start: str, end: str) -> Dict[str, Any]:
    """Calculate the shortest path between start and end nodes via Dijkstra's algorithm.

    Args:
        start: Starting node identifier.
        end: Destination node identifier.

    Returns:
        Dictionary containing:
        - success (bool)
        - path (list of node IDs)
        - total_cost (float or None)
        - message (status text)
    """
    graph = load_road_network()
    start_key = str(start).strip()
    end_key = str(end).strip()

    if not graph.has_node(start_key):
        return {
            'success': False,
            'path': [],
            'total_cost': None,
            'message': f"Start node '{start_key}' does not exist in the road network."
        }

    if not graph.has_node(end_key):
        return {
            'success': False,
            'path': [],
            'total_cost': None,
            'message': f"Destination node '{end_key}' does not exist in the road network."
        }

    distances, previous = dijkstra(graph, start_key)
    cost = distances.get(end_key, float('inf'))

    if cost == float('inf'):
        return {
            'success': False,
            'path': [],
            'total_cost': None,
            'message': f"Node '{end_key}' is unreachable from node '{start_key}'."
        }

    path = reconstruct_path(previous, start_key, end_key)
    return {
        'success': True,
        'path': path,
        'route': path,
        'nodes': path,
        'total_cost': round(float(cost), 2),
        'message': f"Shortest path successfully found with cost {round(float(cost), 2)}."
    }


def get_bfs_traversal(start: str) -> Dict[str, Any]:
    """Perform Breadth-First Search traversal starting at a designated node.

    Args:
        start: Starting node identifier.

    Returns:
        Dictionary containing start node, traversal_order list, and visited_count.
    """
    graph = load_road_network()
    start_key = str(start).strip()

    if not graph.has_node(start_key):
        return {
            'start': start_key,
            'traversal_order': [],
            'order': [],
            'traversal': [],
            'visited_count': 0
        }

    order = bfs(graph, start_key)
    return {
        'start': start_key,
        'traversal_order': order,
        'order': order,
        'traversal': order,
        'visited_count': len(order)
    }


def get_dfs_traversal(start: str) -> Dict[str, Any]:
    """Perform Depth-First Search traversal starting at a designated node.

    Args:
        start: Starting node identifier.

    Returns:
        Dictionary containing start node, traversal_order list, and visited_count.
    """
    graph = load_road_network()
    start_key = str(start).strip()

    if not graph.has_node(start_key):
        return {
            'start': start_key,
            'traversal_order': [],
            'order': [],
            'traversal': [],
            'visited_count': 0
        }

    order = dfs(graph, start_key)
    return {
        'start': start_key,
        'traversal_order': order,
        'order': order,
        'traversal': order,
        'visited_count': len(order)
    }


def get_network_info() -> Dict[str, Any]:
    """Retrieve full structural representation of the road network graph.

    Returns:
        Dictionary containing node list (with geographic coordinates and metadata),
        edge list with weights, total node count, and total edge count.
    """
    graph = load_road_network()
    raw_nodes = sorted(graph.get_nodes())
    nodes = []
    for nid in raw_nodes:
        attrs = graph.get_node_attributes(nid)
        nodes.append({
            'id': nid,
            'node_id': nid,
            'name': attrs.get('name', f"Sector {nid}"),
            'latitude': attrs.get('latitude'),
            'longitude': attrs.get('longitude')
        })

    edges = [
        {'source': s, 'destination': d, 'weight': w}
        for s, d, w in graph.get_edges()
    ]
    return {
        'nodes': nodes,
        'edges': edges,
        'total_nodes': graph.node_count(),
        'total_edges': graph.edge_count()
    }


# ==============================================================================
# Real Road Network Routing & Multi-Stop Patrol Route Optimization (OSRM)
# ==============================================================================

import json
import math
import urllib.request
import urllib.error


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine spherical distance in kilometers between two GPS coordinates."""
    r = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2.0) ** 2 +
        math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2.0) ** 2
    )
    return r * 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def interpolate_points(lat1: float, lon1: float, lat2: float, lon2: float, num_pts: int = 15) -> List[List[float]]:
    """Generate linear interpolated waypoint coordinates between two points."""
    pts = []
    for step in range(num_pts + 1):
        frac = step / float(num_pts)
        pts.append([
            round(lat1 + frac * (lat2 - lat1), 5),
            round(lon1 + frac * (lon2 - lon1), 5)
        ])
    return pts


def get_osrm_route(
    start_lat: float,
    start_lon: float,
    end_lat: float,
    end_lon: float,
    start_name: str = "Origin",
    end_name: str = "Destination"
) -> Dict[str, Any]:
    """Retrieve shortest feasible road-following route from OpenStreetMap / OSRM.

    Snaps both coordinates to the nearest accessible road, retrieves the actual
    road geometry polyline, calculates distance and estimated travel time, and
    provides intermediate maneuver steps.

    Args:
        start_lat: Departure latitude.
        start_lon: Departure longitude.
        end_lat: Destination latitude.
        end_lon: Destination longitude.
        start_name: Descriptive name for origin location.
        end_name: Descriptive name for destination location.

    Returns:
        Dictionary containing:
        - success (bool)
        - distance_km (float)
        - duration_min (float)
        - geometry (list of [lat, lon])
        - steps (list of turn instructions)
        - summary (str)
        - start_name (str)
        - end_name (str)
        - engine (str)
    """
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{start_lon:.5f},{start_lat:.5f};{end_lon:.5f},{end_lat:.5f}"
        f"?overview=full&geometries=geojson&steps=true"
    )

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "LANTERN-CORPS-Patrol-Optimizer/1.0"}
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            if response.status == 200:
                data = json.loads(response.read().decode("utf-8"))
                if data.get("code") == "Ok" and data.get("routes"):
                    route = data["routes"][0]
                    dist_km = round(route["distance"] / 1000.0, 2)
                    dur_min = round(route["duration"] / 60.0, 1)

                    # OSRM returns coordinates as [lon, lat] - convert to [lat, lon] for Leaflet
                    raw_coords = route["geometry"]["coordinates"]
                    lat_lon_geom = [[round(coord[1], 5), round(coord[0], 5)] for coord in raw_coords]

                    # Parse turn-by-turn navigation steps
                    steps = []
                    summary_parts = []
                    legs = route.get("legs", [])
                    for leg in legs:
                        for s in leg.get("steps", []):
                            step_dist_km = round(s.get("distance", 0) / 1000.0, 2)
                            step_dur_min = round(s.get("duration", 0) / 60.0, 1)
                            maneuver = s.get("maneuver", {})
                            m_type = maneuver.get("type", "proceed")
                            modifier = maneuver.get("modifier", "")
                            st_name = s.get("name") or "Connecting Road"

                            if st_name and st_name not in summary_parts:
                                summary_parts.append(st_name)

                            action = f"{m_type.capitalize()} {modifier}".strip()
                            instruction = f"{action} onto {st_name} ({step_dist_km} km)" if st_name else action

                            steps.append({
                                "instruction": instruction,
                                "distance_km": step_dist_km,
                                "duration_min": step_dur_min,
                                "name": st_name
                            })

                    corridors = ", ".join(summary_parts[:4]) if summary_parts else f"{start_name} to {end_name}"
                    summary_text = f"Route via {corridors} ({dist_km} km, ~{dur_min} mins)"

                    return {
                        "success": True,
                        "distance_km": dist_km,
                        "duration_min": dur_min,
                        "geometry": lat_lon_geom,
                        "steps": steps,
                        "summary": summary_text,
                        "start_name": start_name,
                        "end_name": end_name,
                        "engine": "OSRM OpenStreetMap Driving Engine"
                    }
    except Exception as exc:
        pass

    # Fallback when OSRM API is unreachable or rate-limited
    direct_km = round(haversine_km(start_lat, start_lon, end_lat, end_lon), 2)
    # Road network factor ~1.35x crow-flies distance in NCR urban grid
    est_road_km = round(direct_km * 1.32, 2)
    est_dur_min = round((est_road_km / 42.0) * 60.0, 1)  # 42 km/h avg urban speed

    interpolated_coords = interpolate_points(start_lat, start_lon, end_lat, end_lon, num_pts=20)
    steps = [
        {
            "instruction": f"Depart from {start_name} toward {end_name}",
            "distance_km": round(est_road_km * 0.3, 2),
            "duration_min": round(est_dur_min * 0.3, 1),
            "name": f"{start_name} Access Road"
        },
        {
            "instruction": f"Follow arterial corridor connecting to {end_name}",
            "distance_km": round(est_road_km * 0.5, 2),
            "duration_min": round(est_dur_min * 0.5, 1),
            "name": "NCR Arterial Highway"
        },
        {
            "instruction": f"Arrive at destination: {end_name}",
            "distance_km": round(est_road_km * 0.2, 2),
            "duration_min": round(est_dur_min * 0.2, 1),
            "name": f"{end_name} Approach"
        }
    ]

    return {
        "success": True,
        "distance_km": est_road_km,
        "duration_min": est_dur_min,
        "geometry": interpolated_coords,
        "steps": steps,
        "summary": f"Direct road corridor from {start_name} to {end_name} ({est_road_km} km, ~{est_dur_min} mins)",
        "start_name": start_name,
        "end_name": end_name,
        "engine": "Geometric Fallback Corridor"
    }


def get_patrol_route(stops: List[Dict[str, Any]], roundtrip: bool = False) -> Dict[str, Any]:
    """Calculate an optimized multi-hotspot patrol route connecting priority areas.

    Uses OSRM Trip TSP engine to compute the shortest road-network sequence
    visiting all specified priority crime hotspots.

    Args:
        stops: List of dictionaries with 'lat', 'lon', 'name', etc. First stop is origin.
        roundtrip: If True, returns back to origin after visiting all stops.

    Returns:
        Dictionary containing:
        - success (bool)
        - total_distance_km (float)
        - total_duration_min (float)
        - ordered_stops (list of dict)
        - geometry (list of [lat, lon])
        - legs (list of leg details)
        - summary (str)
        - engine (str)
    """
    if not stops or len(stops) < 2:
        return {
            "success": False,
            "total_distance_km": 0.0,
            "total_duration_min": 0.0,
            "ordered_stops": stops or [],
            "geometry": [],
            "legs": [],
            "summary": "At least 2 locations are required to plan a patrol route.",
            "engine": "OSRM Trip Optimizer",
            "error": "Insufficient stops provided"
        }

    # Build OSRM trip coordinates string: lon1,lat1;lon2,lat2;...
    coords_str = ";".join([f"{s['lon']:.5f},{s['lat']:.5f}" for s in stops])
    rt_flag = "true" if roundtrip else "false"
    url = (
        f"https://router.project-osrm.org/trip/v1/driving/{coords_str}"
        f"?overview=full&geometries=geojson&steps=true&roundtrip={rt_flag}&source=first"
    )

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "LANTERN-CORPS-Patrol-Optimizer/1.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status == 200:
                data = json.loads(response.read().decode("utf-8"))
                if data.get("code") == "Ok" and data.get("trips"):
                    trip = data["trips"][0]
                    total_dist_km = round(trip["distance"] / 1000.0, 2)
                    total_dur_min = round(trip["duration"] / 60.0, 1)

                    raw_coords = trip["geometry"]["coordinates"]
                    lat_lon_geom = [[round(coord[1], 5), round(coord[0], 5)] for coord in raw_coords]

                    # Reorder stops according to OSRM optimal waypoint sequence
                    waypoints = data.get("waypoints", [])
                    # waypoint_index indicates position in the optimized order
                    indexed_stops = []
                    for orig_idx, wp in enumerate(waypoints):
                        visit_order = wp.get("waypoint_index", orig_idx)
                        stop_data = dict(stops[orig_idx])
                        stop_data["visit_order"] = visit_order + 1
                        indexed_stops.append((visit_order, stop_data))

                    indexed_stops.sort(key=lambda x: x[0])
                    ordered_stops = [s[1] for s in indexed_stops]

                    if roundtrip and len(ordered_stops) > 0:
                        # Append base return stop
                        return_stop = dict(ordered_stops[0])
                        return_stop["name"] = f"{return_stop['name']} (Return to Base)"
                        return_stop["visit_order"] = len(ordered_stops) + 1
                        ordered_stops.append(return_stop)

                    # Extract leg summaries
                    legs = []
                    for idx, leg in enumerate(trip.get("legs", [])):
                        leg_dist = round(leg.get("distance", 0) / 1000.0, 2)
                        leg_dur = round(leg.get("duration", 0) / 60.0, 1)
                        from_name = ordered_stops[idx]["name"] if idx < len(ordered_stops) else f"Stop {idx}"
                        to_name = ordered_stops[idx + 1]["name"] if idx + 1 < len(ordered_stops) else "Next Stop"
                        legs.append({
                            "from": from_name,
                            "to": to_name,
                            "distance_km": leg_dist,
                            "duration_min": leg_dur,
                            "summary": leg.get("summary") or f"{from_name} -> {to_name}"
                        })

                    stop_names = " -> ".join([s["name"] for s in ordered_stops])
                    summary_text = (
                        f"Optimized Patrol Sequence: {stop_names} | "
                        f"Total: {total_dist_km} km (~{total_dur_min} mins, {len(ordered_stops)} stops)"
                    )

                    return {
                        "success": True,
                        "total_distance_km": total_dist_km,
                        "total_duration_min": total_dur_min,
                        "ordered_stops": ordered_stops,
                        "geometry": lat_lon_geom,
                        "legs": legs,
                        "summary": summary_text,
                        "engine": "OSRM Multi-Stop TSP Engine"
                    }
    except Exception as exc:
        pass

    # Fallback: Greedy nearest-neighbor ordering
    unvisited = list(range(1, len(stops)))
    current = 0
    route_order = [0]
    total_km = 0.0

    while unvisited:
        best_dist = float("inf")
        best_next = unvisited[0]
        for candidate in unvisited:
            d = haversine_km(stops[current]["lat"], stops[current]["lon"], stops[candidate]["lat"], stops[candidate]["lon"])
            if d < best_dist:
                best_dist = d
                best_next = candidate
        route_order.append(best_next)
        total_km += best_dist * 1.32  # Road grid multiplier
        current = best_next
        unvisited.remove(best_next)

    if roundtrip:
        return_dist = haversine_km(stops[current]["lat"], stops[current]["lon"], stops[0]["lat"], stops[0]["lon"]) * 1.32
        total_km += return_dist
        route_order.append(0)

    ordered_stops = []
    combined_geom = []
    legs = []

    for visit_idx, stop_idx in enumerate(route_order):
        s_data = dict(stops[stop_idx])
        s_data["visit_order"] = visit_idx + 1
        ordered_stops.append(s_data)

    for i in range(len(ordered_stops) - 1):
        s1 = ordered_stops[i]
        s2 = ordered_stops[i + 1]
        leg_pts = interpolate_points(s1["lat"], s1["lon"], s2["lat"], s2["lon"], num_pts=15)
        combined_geom.extend(leg_pts)
        leg_km = round(haversine_km(s1["lat"], s1["lon"], s2["lat"], s2["lon"]) * 1.32, 2)
        legs.append({
            "from": s1["name"],
            "to": s2["name"],
            "distance_km": leg_km,
            "duration_min": round((leg_km / 42.0) * 60, 1),
            "summary": f"{s1['name']} -> {s2['name']}"
        })

    tot_km = round(total_km, 2)
    tot_dur = round((tot_km / 42.0) * 60.0, 1)
    stop_names = " -> ".join([s["name"] for s in ordered_stops])

    return {
        "success": True,
        "total_distance_km": tot_km,
        "total_duration_min": tot_dur,
        "ordered_stops": ordered_stops,
        "geometry": combined_geom,
        "legs": legs,
        "summary": f"Greedy Patrol Route: {stop_names} | {tot_km} km (~{tot_dur} mins)",
        "engine": "Greedy TSP Fallback Engine"
    }


def get_routing_locations() -> List[Dict[str, Any]]:
    """Return all available routing destinations including Priority Hotspots and Police Stations.

    Enables unified location selection in the Route Optimization UI.
    """
    from backend.services.priority_service import get_ranked_priorities
    from backend.data_processing.data_loader import load_road_nodes

    locations: List[Dict[str, Any]] = []

    # 1. Add Priority Hotspots from Max Heap calculation
    try:
        ranked = get_ranked_priorities()
        for h in ranked:
            locations.append({
                "id": f"hotspot_{h.get('cluster_id', h.get('rank'))}",
                "name": f"#{h.get('rank', 1)} {h.get('area', 'Priority Zone')}",
                "area": h.get("area", "Delhi NCR"),
                "latitude": float(h.get("center_lat", 28.6139)),
                "longitude": float(h.get("center_lon", 77.2090)),
                "type": "hotspot",
                "incident_count": h.get("incident_count", 0),
                "avg_severity": h.get("avg_severity", 3.0),
                "priority_level": h.get("priority_level", "Medium"),
                "priority_score": h.get("priority_score", 50.0)
            })
    except Exception:
        pass

    # 2. Add Road Network Node Stations & Outposts
    try:
        nodes_df = load_road_nodes()
        for _, r in nodes_df.iterrows():
            lat = float(r["latitude"]) if "latitude" in r and pd_not_na(r["latitude"]) else None
            lon = float(r["longitude"]) if "longitude" in r and pd_not_na(r["longitude"]) else None
            if lat is not None and lon is not None:
                locations.append({
                    "id": f"node_{r['node_id']}",
                    "name": str(r.get("name", f"Station {r['node_id']}")).strip(),
                    "area": str(r.get("name", f"Sector {r['node_id']}")).strip(),
                    "latitude": lat,
                    "longitude": lon,
                    "type": "station",
                    "incident_count": None,
                    "avg_severity": None,
                    "priority_level": "Standard",
                    "priority_score": 0.0
                })
    except Exception:
        pass

    return locations
