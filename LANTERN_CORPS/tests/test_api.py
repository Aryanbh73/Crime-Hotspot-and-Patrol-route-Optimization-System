"""Integration tests for all FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_root_endpoint():
    """Verify root endpoint returns API identity."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "LANTERN CORPS API", "version": "1.0.0"}


def test_health_endpoint():
    """Verify health endpoint reports status and file presence."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert "timestamp" in data
    assert "data_files" in data


def test_incidents_endpoints():
    """Verify /api/incidents endpoints: list, summary, and cleaning."""
    # List incidents
    res_list = client.get("/api/incidents/")
    assert res_list.status_code == 200
    incidents = res_list.json()
    assert len(incidents) >= 50

    # Summary
    res_summary = client.get("/api/incidents/summary")
    assert res_summary.status_code == 200
    summary = res_summary.json()
    assert summary["total_incidents"] >= 50
    assert "by_type" in summary
    assert "by_area" in summary
    assert "date_range" in summary

    # Clean
    res_clean = client.post("/api/incidents/clean")
    assert res_clean.status_code == 200
    clean_data = res_clean.json()
    assert "summary" in clean_data


def test_hotspots_endpoints():
    """Verify /api/hotspots detect, list, and get by ID."""
    # Detect
    res_detect = client.post("/api/hotspots/detect", json={"eps_km": 1.0, "min_samples": 3})
    assert res_detect.status_code == 200
    data = res_detect.json()
    assert data["total_clusters"] >= 4
    assert len(data["hotspots"]) >= 4

    # List
    res_list = client.get("/api/hotspots/")
    assert res_list.status_code == 200
    assert len(res_list.json()) >= 4

    # Get by ID
    cluster_0_id = data["hotspots"][0]["cluster_id"]
    res_single = client.get(f"/api/hotspots/{cluster_0_id}")
    assert res_single.status_code == 200
    assert res_single.json()["cluster_id"] == cluster_0_id

    # 404 for nonexistent
    res_404 = client.get("/api/hotspots/999999")
    assert res_404.status_code == 404


def test_priority_endpoints():
    """Verify /api/priority ranking and custom weight calculation."""
    # Get ranked
    res_get = client.get("/api/priority/")
    assert res_get.status_code == 200
    data = res_get.json()
    assert len(data["ranked_hotspots"]) >= 4
    assert data["ranked_hotspots"][0]["rank"] == 1

    # Recalculate with weights
    res_calc = client.post("/api/priority/calculate", json={
        "frequency": 0.7,
        "severity": 0.2,
        "recency": 0.1
    })
    assert res_calc.status_code == 200
    calc_data = res_calc.json()
    assert len(calc_data["ranked_hotspots"]) >= 4


def test_routing_endpoints():
    """Verify /api/routing nodes, shortest path, BFS, and DFS."""
    # Nodes
    res_nodes = client.get("/api/routing/nodes")
    assert res_nodes.status_code == 200
    data_nodes = res_nodes.json()
    assert data_nodes["total_nodes"] >= 15
    assert data_nodes["total_edges"] >= 25

    # Shortest path
    res_sp = client.post("/api/routing/shortest-path", json={"start": "A", "end": "T"})
    assert res_sp.status_code == 200
    sp_data = res_sp.json()
    assert sp_data["success"] is True
    assert sp_data["path"][0] == "A"
    assert sp_data["path"][-1] == "T"

    # Unreachable shortest path
    res_sp_iso = client.post("/api/routing/shortest-path", json={"start": "A", "end": "Z"})
    assert res_sp_iso.status_code == 200
    assert res_sp_iso.json()["success"] is False

    # BFS
    res_bfs = client.post("/api/routing/bfs", json={"start": "A"})
    assert res_bfs.status_code == 200
    assert res_bfs.json()["visited_count"] > 1

    # DFS
    res_dfs = client.post("/api/routing/dfs", json={"start": "A"})
    assert res_dfs.status_code == 200
    assert res_dfs.json()["visited_count"] > 1

    # Locations
    res_locs = client.get("/api/routing/locations")
    assert res_locs.status_code == 200
    locs = res_locs.json()
    assert len(locs) >= 5
    assert "latitude" in locs[0]
    assert "longitude" in locs[0]

    # Road Route (OSRM / Fallback)
    res_road = client.post("/api/routing/road-route", json={
        "start_lat": 28.6315,
        "start_lon": 77.2167,
        "end_lat": 28.6415,
        "end_lon": 77.3714,
        "start_name": "Connaught Place",
        "end_name": "Indirapuram"
    })
    assert res_road.status_code == 200
    road_data = res_road.json()
    assert road_data["success"] is True
    assert road_data["distance_km"] > 0
    assert len(road_data["geometry"]) >= 2
    assert "steps" in road_data

    # Patrol Route
    res_patrol = client.post("/api/routing/patrol-route", json={
        "stops": [
            {"name": "Delhi Central HQ", "lat": 28.6315, "lon": 77.2167},
            {"name": "Indirapuram", "lat": 28.6415, "lon": 77.3714},
            {"name": "Civil Lines", "lat": 28.7035, "lon": 77.1023}
        ],
        "roundtrip": True
    })
    assert res_patrol.status_code == 200
    patrol_data = res_patrol.json()
    assert patrol_data["success"] is True
    assert patrol_data["total_distance_km"] > 0
    assert len(patrol_data["ordered_stops"]) >= 3


import unittest

class TestApiModule(unittest.TestCase):
    """Unittest test suite runner for FastAPI integration endpoints."""
    def test_root_endpoint(self):
        test_root_endpoint()

    def test_health_endpoint(self):
        test_health_endpoint()

    def test_incidents_endpoints(self):
        test_incidents_endpoints()

    def test_hotspots_endpoints(self):
        test_hotspots_endpoints()

    def test_priority_endpoints(self):
        test_priority_endpoints()

    def test_routing_endpoints(self):
        test_routing_endpoints()


if __name__ == '__main__':
    unittest.main()
