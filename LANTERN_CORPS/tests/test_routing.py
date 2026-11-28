"""Tests for graph data structures, Dijkstra shortest paths, BFS, and DFS."""

import pytest
from backend.routing.graph import Graph
from backend.routing.dijkstra import dijkstra
from backend.routing.traversal import bfs, dfs
from backend.routing.path_utils import reconstruct_path
from backend.services.routing_service import find_shortest_path, load_road_network


def test_graph_construction():
    """Verify nodes, edges, and negative weight rejection."""
    g = Graph(directed=False)
    g.add_node("A", label="Alpha")
    g.add_edge("A", "B", 5.0)

    assert g.has_node("A") is True
    assert g.has_node("B") is True
    assert g.node_count() == 2

    # Undirected graph has edge in both directions
    neighbors_a = dict(g.get_neighbors("A"))
    neighbors_b = dict(g.get_neighbors("B"))
    assert neighbors_a["B"] == 5.0
    assert neighbors_b["A"] == 5.0

    # Negative weight error
    with pytest.raises(ValueError):
        g.add_edge("B", "C", -2.0)


def test_dijkstra_and_path_reconstruction():
    """Verify Dijkstra finds optimal path and detects unreachable destinations."""
    g = Graph(directed=True)
    g.add_edge("A", "B", 2.0)
    g.add_edge("B", "C", 3.0)
    g.add_edge("A", "C", 10.0)
    g.add_node("Z")  # Isolated

    distances, previous = dijkstra(g, "A")
    assert distances["C"] == 5.0

    path = reconstruct_path(previous, "A", "C")
    assert path == ["A", "B", "C"]

    path_z = reconstruct_path(previous, "A", "Z")
    assert path_z == []


def test_bfs_dfs_traversals():
    """Verify BFS and DFS traversal sequences."""
    g = Graph(directed=True)
    g.add_edge("A", "B", 1.0)
    g.add_edge("A", "C", 1.0)
    g.add_edge("B", "D", 1.0)
    g.add_edge("C", "E", 1.0)

    bfs_order = bfs(g, "A")
    assert bfs_order[0] == "A"
    assert set(bfs_order) == {"A", "B", "C", "D", "E"}

    dfs_order = dfs(g, "A")
    assert dfs_order[0] == "A"
    assert len(dfs_order) == 5


def test_routing_service():
    """Verify service shortest path with roads.csv graph."""
    res_success = find_shortest_path("A", "T")
    assert res_success['success'] is True
    assert len(res_success['path']) > 2
    assert res_success['total_cost'] is not None

    # Node Z is isolated in roads.csv
    res_isolated = find_shortest_path("A", "Z")
    assert res_isolated['success'] is False
    assert res_isolated['path'] == []


def test_road_route_and_patrol_optimization():
    """Verify OSRM road-following routing and multi-stop patrol route calculation."""
    from backend.services.routing_service import get_osrm_route, get_patrol_route, get_routing_locations

    # Point to point road route
    res_route = get_osrm_route(28.6315, 77.2167, 28.6415, 77.3714, "Connaught Place", "Indirapuram")
    assert res_route["success"] is True
    assert res_route["distance_km"] > 0
    assert len(res_route["geometry"]) >= 2
    assert "steps" in res_route

    # Multi-stop patrol route
    stops = [
        {"name": "Delhi Central HQ", "lat": 28.6315, "lon": 77.2167},
        {"name": "Indirapuram Outpost", "lat": 28.6415, "lon": 77.3714},
        {"name": "Civil Lines Sector", "lat": 28.7035, "lon": 77.1023}
    ]
    res_patrol = get_patrol_route(stops, roundtrip=True)
    assert res_patrol["success"] is True
    assert res_patrol["total_distance_km"] > 0
    assert len(res_patrol["ordered_stops"]) >= 3
    assert len(res_patrol["geometry"]) >= 2

    # Routing locations
    locs = get_routing_locations()
    assert len(locs) >= 5


import unittest

class TestRoutingModule(unittest.TestCase):
    """Unittest test suite runner for member 4 routing and graph algorithms."""
    def test_graph_construction(self):
        test_graph_construction()

    def test_dijkstra_and_path_reconstruction(self):
        test_dijkstra_and_path_reconstruction()

    def test_bfs_dfs_traversals(self):
        test_bfs_dfs_traversals()

    def test_routing_service(self):
        test_routing_service()

    def test_road_route_and_patrol_optimization(self):
        test_road_route_and_patrol_optimization()


if __name__ == '__main__':
    unittest.main()
