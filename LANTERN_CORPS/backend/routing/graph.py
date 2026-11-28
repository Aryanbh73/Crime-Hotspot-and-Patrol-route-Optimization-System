"""Graph data structure with adjacency list representation for road networks."""

from typing import Dict, List, Tuple, Any, Optional


class Graph:
    """Graph representation using an adjacency list.

    Supports both directed and undirected road network modeling.
    Edges must have non-negative weights.
    """

    def __init__(self, directed: bool = False) -> None:
        """Initialize a Graph.

        Args:
            directed: If True, edges are one-way. If False, edges are bidirectional.
        """
        self.directed: bool = directed
        self._adjacency: Dict[str, List[Tuple[str, float]]] = {}
        self._node_attributes: Dict[str, Dict[str, Any]] = {}
        self._edge_set: List[Tuple[str, str, float]] = []

    def add_node(self, node_id: str, **attributes: Any) -> None:
        """Add a vertex/node to the graph.

        Args:
            node_id: Unique string identifier for the node.
            **attributes: Arbitrary optional node attributes (e.g., coordinates).
        """
        node_key = str(node_id)
        if node_key not in self._adjacency:
            self._adjacency[node_key] = []
            self._node_attributes[node_key] = attributes
        else:
            self._node_attributes[node_key].update(attributes)

    def add_edge(self, source: str, destination: str, weight: float) -> None:
        """Add a weighted edge between source and destination.

        Args:
            source: Source node identifier.
            destination: Destination node identifier.
            weight: Positive edge weight (travel cost/distance).

        Raises:
            ValueError: If the weight is negative.
        """
        if weight < 0:
            raise ValueError(f"Negative edge weights are not allowed. Received: {weight}")

        src = str(source)
        dst = str(destination)
        w = float(weight)

        # Automatically register nodes if not yet added
        if src not in self._adjacency:
            self.add_node(src)
        if dst not in self._adjacency:
            self.add_node(dst)

        # Add directed edge to adjacency list
        self._adjacency[src].append((dst, w))
        self._edge_set.append((src, dst, w))

        # If undirected, add reverse edge
        if not self.directed and src != dst:
            self._adjacency[dst].append((src, w))

    def get_neighbors(self, node_id: str) -> List[Tuple[str, float]]:
        """Return the outgoing neighbors and edge weights for a given node.

        Args:
            node_id: Node identifier.

        Returns:
            List of (neighbor_node_id, edge_weight) tuples.
        """
        return list(self._adjacency.get(str(node_id), []))

    def get_nodes(self) -> List[str]:
        """Return a list of all node identifiers in the graph.

        Returns:
            List of string node IDs.
        """
        return list(self._adjacency.keys())

    def get_edges(self) -> List[Tuple[str, str, float]]:
        """Return all edges in the graph.

        Returns:
            List of (source, destination, weight) tuples.
        """
        return list(self._edge_set)

    def has_node(self, node_id: str) -> bool:
        """Check if a node exists in the graph.

        Args:
            node_id: String node identifier.

        Returns:
            True if the node exists, False otherwise.
        """
        return str(node_id) in self._adjacency

    def node_count(self) -> int:
        """Return the total number of nodes in the graph.

        Returns:
            Integer node count.
        """
        return len(self._adjacency)

    def edge_count(self) -> int:
        """Return the total number of edges in the graph.

        Returns:
            Integer edge count.
        """
        return len(self._edge_set)

    def get_node_attributes(self, node_id: str) -> Dict[str, Any]:
        """Return attributes stored for a node.

        Args:
            node_id: String node identifier.

        Returns:
            Dictionary of attributes associated with the node.
        """
        return dict(self._node_attributes.get(str(node_id), {}))

