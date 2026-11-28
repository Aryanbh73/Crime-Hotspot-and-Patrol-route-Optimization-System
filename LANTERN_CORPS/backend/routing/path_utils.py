"""Utilities for path reconstruction and graph navigation."""

from typing import Dict, List, Optional


def reconstruct_path(
    previous: Dict[str, Optional[str]],
    start: str,
    end: str
) -> List[str]:
    """Reconstruct the sequence of nodes along the shortest path from start to end.

    Traces backwards from the destination node to the starting node using
    the predecessors map produced by Dijkstra's algorithm.

    Args:
        previous: Predecessor map {node: predecessor_node}.
        start: Starting node identifier.
        end: Destination node identifier.

    Returns:
        List of node IDs from start to end (inclusive).
        Returns an empty list if the destination is unreachable or nodes are absent.
    """
    start_key = str(start)
    end_key = str(end)

    if not previous:
        return []

    if start_key == end_key:
        return [start_key] if start_key in previous else []

    if end_key not in previous:
        return []

    path: List[str] = []
    curr: Optional[str] = end_key

    # Trace backward while guarding against cyclic references
    visited_trace = set()
    while curr is not None:
        if curr in visited_trace:
            # Cycle detected in previous map, invalid path
            return []
        visited_trace.add(curr)
        path.append(curr)

        if curr == start_key:
            break

        curr = previous.get(curr)

    if not path or path[-1] != start_key:
        return []

    path.reverse()
    return path
