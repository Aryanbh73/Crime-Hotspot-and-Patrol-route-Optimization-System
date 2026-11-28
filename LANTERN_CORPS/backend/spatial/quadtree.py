"""QuadTree spatial index implementation for 2D spatial partitioning and range queries."""

from typing import List, Dict, Any, Optional


class Point:
    """A 2D spatial point with associated payload data."""

    def __init__(self, x: float, y: float, data: Optional[Dict[str, Any]] = None):
        """Initialize a spatial point.

        Args:
            x: Longitude coordinate.
            y: Latitude coordinate.
            data: Arbitrary metadata dictionary attached to the point.
        """
        self.x: float = float(x)
        self.y: float = float(y)
        self.data: Dict[str, Any] = data if data is not None else {}

    def __repr__(self) -> str:
        return f"Point(x={self.x}, y={self.y}, data={self.data})"


class Boundary:
    """Axis-aligned rectangular boundary defined by center coordinates and half dimensions."""

    def __init__(self, cx: float, cy: float, half_width: float, half_height: float):
        """Initialize the boundary box.

        Args:
            cx: Center X coordinate (longitude).
            cy: Center Y coordinate (latitude).
            half_width: Half-width of the bounding box along the X axis.
            half_height: Half-height of the bounding box along the Y axis.
        """
        self.cx: float = float(cx)
        self.cy: float = float(cy)
        self.half_width: float = abs(float(half_width))
        self.half_height: float = abs(float(half_height))

    def contains(self, point: Point) -> bool:
        """Check if a point lies within this boundary box (inclusive borders).

        Args:
            point: The Point to check.

        Returns:
            True if point is within the bounding box, False otherwise.
        """
        return (
            (self.cx - self.half_width) <= point.x <= (self.cx + self.half_width) and
            (self.cy - self.half_height) <= point.y <= (self.cy + self.half_height)
        )

    def intersects(self, range_boundary: 'Boundary') -> bool:
        """Determine if this boundary intersects with another boundary box.

        Args:
            range_boundary: Another Boundary instance to check intersection with.

        Returns:
            True if the two bounding boxes overlap or touch, False otherwise.
        """
        return not (
            (range_boundary.cx - range_boundary.half_width) > (self.cx + self.half_width) or
            (range_boundary.cx + range_boundary.half_width) < (self.cx - self.half_width) or
            (range_boundary.cy - range_boundary.half_height) > (self.cy + self.half_height) or
            (range_boundary.cy + range_boundary.half_height) < (self.cy - self.half_height)
        )

    def __repr__(self) -> str:
        return f"Boundary(cx={self.cx}, cy={self.cy}, hw={self.half_width}, hh={self.half_height})"


class QuadTree:
    """Recursive QuadTree spatial data structure for point indexing and window queries."""

    def __init__(self, boundary: Boundary, capacity: int = 4):
        """Initialize an empty QuadTree node.

        Args:
            boundary: The spatial Boundary this node covers.
            capacity: Maximum number of points this node holds before subdividing.
        """
        self.boundary: Boundary = boundary
        self.capacity: int = max(1, capacity)
        self.points: List[Point] = []
        self.divided: bool = False

        self.northwest: Optional['QuadTree'] = None
        self.northeast: Optional['QuadTree'] = None
        self.southwest: Optional['QuadTree'] = None
        self.southeast: Optional['QuadTree'] = None

    def subdivide(self) -> None:
        """Subdivide this node into four quadrant children: NW, NE, SW, SE."""
        hw = self.boundary.half_width / 2.0
        hh = self.boundary.half_height / 2.0
        cx = self.boundary.cx
        cy = self.boundary.cy

        nw_boundary = Boundary(cx - hw, cy + hh, hw, hh)
        self.northwest = QuadTree(nw_boundary, self.capacity)

        ne_boundary = Boundary(cx + hw, cy + hh, hw, hh)
        self.northeast = QuadTree(ne_boundary, self.capacity)

        sw_boundary = Boundary(cx - hw, cy - hh, hw, hh)
        self.southwest = QuadTree(sw_boundary, self.capacity)

        se_boundary = Boundary(cx + hw, cy - hh, hw, hh)
        self.southeast = QuadTree(se_boundary, self.capacity)

        self.divided = True

    def insert(self, point: Point) -> bool:
        """Insert a point into the QuadTree.

        Args:
            point: The Point object to insert.

        Returns:
            True if insertion succeeded, False if the point is outside the boundary.
        """
        if not self.boundary.contains(point):
            return False

        if len(self.points) < self.capacity and not self.divided:
            self.points.append(point)
            return True

        if not self.divided:
            self.subdivide()

        if self.northwest.insert(point):
            return True
        if self.northeast.insert(point):
            return True
        if self.southwest.insert(point):
            return True
        if self.southeast.insert(point):
            return True

        # In case point is exactly on boundary lines handled by floating precision
        self.points.append(point)
        return True

    def query(self, range_boundary: Boundary) -> List[Point]:
        """Find all points residing within the given query boundary box.

        Args:
            range_boundary: The search window Boundary.

        Returns:
            List of Point objects located inside the query boundary.
        """
        found_points: List[Point] = []

        if not self.boundary.intersects(range_boundary):
            return found_points

        for p in self.points:
            if range_boundary.contains(p):
                found_points.append(p)

        if self.divided:
            found_points.extend(self.northwest.query(range_boundary))
            found_points.extend(self.northeast.query(range_boundary))
            found_points.extend(self.southwest.query(range_boundary))
            found_points.extend(self.southeast.query(range_boundary))

        return found_points

    def query_range(self, range_boundary: Boundary) -> List[Point]:
        """Alias for query() for specification compatibility."""
        return self.query(range_boundary)
        return self.query(range_boundary)

    def __len__(self) -> int:
        """Return the total number of points contained in this tree and subtrees."""
        count = len(self.points)
        if self.divided:
            count += len(self.northwest)
            count += len(self.northeast)
            count += len(self.southwest)
            count += len(self.southeast)
        return count
