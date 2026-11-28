"""QuadTree spatial index for 2D spatial partitioning and range queries."""
from backend.spatial.quadtree import QuadTree, Boundary, Point

# Also provide query_range alias for query as mentioned in the project guide
def _query_range(self, query_boundary):
    return self.query(query_boundary)

QuadTree.query_range = _query_range

__all__ = ['QuadTree', 'Boundary', 'Point']
