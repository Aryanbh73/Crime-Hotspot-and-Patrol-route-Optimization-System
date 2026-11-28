"""Breadth-First Search (BFS) and Depth-First Search (DFS) graph traversals."""

from collections import deque
from typing import List, Set
from backend.routing.graph import Graph


def bfs(graph: Graph, start: str) -> List[str]:
    """Execute Breadth-First Search starting from a given node.

    Visits all reachable nodes in breadth-first sequence.
    Handles cycles gracefully with a visited set. In disconnected graphs,
    traversal visits only nodes in the connected component of start.

    Args:
        graph: Graph instance.
        start: Starting node identifier.

    Returns:
        List of node IDs in BFS discovery order. Empty if start does not exist.
    """
    start_key = str(start)
    if not graph.has_node(start_key):
        return []

    visited: Set[str] = {start_key}
    queue: deque[str] = deque([start_key])
    order: List[str] = []

    while queue:
        node = queue.popleft()
        order.append(node)

        for neighbor, _ in graph.get_neighbors(node):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    return order


def dfs(graph: Graph, start: str) -> List[str]:
    """Execute Depth-First Search starting from a given node.

    Visits all reachable nodes in depth-first sequence.
    Handles cycles gracefully with a visited set. In disconnected graphs,
    traversal visits only nodes in the connected component of start.

    Args:
        graph: Graph instance.
        start: Starting node identifier.

    Returns:
        List of node IDs in DFS discovery order. Empty if start does not exist.
    """
    start_key = str(start)
    if not graph.has_node(start_key):
        return []

    visited: Set[str] = set()
    order: List[str] = []

    # Iterative DFS using a stack
    stack: List[str] = [start_key]

    while stack:
        node = stack.pop()
        if node not in visited:
            visited.add(node)
            order.append(node)

            # Reverse neighbor order when pushing to stack so first neighbor is popped first
            neighbors = [nbr for nbr, _ in graph.get_neighbors(node)]
            for neighbor in reversed(neighbors):
                if neighbor not in visited:
                    stack.append(neighbor)

    return order
