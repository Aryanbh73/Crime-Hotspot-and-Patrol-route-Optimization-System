"""Dijkstra's shortest path algorithm implementation."""

import heapq
from typing import Dict, Tuple, Optional
from backend.routing.graph import Graph


def dijkstra(graph: Graph, start: str) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
    """Calculate shortest paths from a start node to all reachable nodes.

    Uses a binary min-heap priority queue via heapq.

    Args:
        graph: The Graph instance representing the road network.
        start: Identifier of the starting node.

    Returns:
        Tuple (distances, previous):
        - distances: Dictionary mapping each node to the shortest distance from start.
        - previous: Dictionary mapping each node to its predecessor node on the path.
          Returns ({}, {}) if the start node is not present in the graph.
    """
    start_key = str(start)
    if not graph.has_node(start_key):
        return {}, {}

    # Initialize distances and predecessors
    all_nodes = graph.get_nodes()
    distances: Dict[str, float] = {node: float('inf') for node in all_nodes}
    previous: Dict[str, Optional[str]] = {node: None for node in all_nodes}

    distances[start_key] = 0.0

    # Priority queue stores (cost, node)
    pq = [(0.0, start_key)]

    while pq:
        curr_dist, curr_node = heapq.heappop(pq)

        # Ignore if we found a shorter path to this node already
        if curr_dist > distances[curr_node]:
            continue

        for neighbor, weight in graph.get_neighbors(curr_node):
            new_dist = curr_dist + weight

            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = curr_node
                heapq.heappush(pq, (new_dist, neighbor))

    return distances, previous
