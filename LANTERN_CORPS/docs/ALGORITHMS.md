# Algorithms and Data Structures: LANTERN CORPS

LANTERN CORPS implements and integrates classical and modern data structures and algorithms across spatial analysis, priority ranking, and network graph routing. This document provides formal technical specifications, time and space complexity evaluations, and implementation references.

---

## Summary Matrix

| # | Algorithm / Data Structure | Primary Purpose in LANTERN CORPS | Time Complexity (Average) | Time Complexity (Worst) | Space Complexity | Implementation File |
|---|----------------------------|-----------------------------------|---------------------------|-------------------------|------------------|---------------------|
| 1 | **DBSCAN Clustering** | Unsupervised geographic cluster discovery | $O(n \log n)$ (with tree) | $O(n^2)$ | $O(n)$ | [dbscan_hotspots.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/spatial/dbscan_hotspots.py) |
| 2 | **KD-Tree / BallTree** | Proximity search & $k$-nearest incidents | $O(\log n)$ (query) | $O(n)$ | $O(n)$ | [kdtree.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/spatial/kdtree.py) |
| 3 | **2D QuadTree** | Spatial bounding-box window filtering | $O(\log n)$ (query) | $O(n)$ | $O(n)$ | [quadtree.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/spatial/quadtree.py) |
| 4 | **Binary Max-Heap** | Priority ranking of dynamic hotspot zones | $O(\log n)$ (insert/pop) | $O(\log n)$ | $O(n)$ | [max_heap.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/priority/max_heap.py) |
| 5 | **Hash Table (AreaLookup)** | Instant $O(1)$ area metadata access | $O(1)$ | $O(n)$ | $O(n)$ | [area_hash.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/priority/area_hash.py) |
| 6 | **Adjacency List Graph** | Topological road network representation | $O(1)$ edge add | $O(\text{deg}(u))$ lookup | $O(V + E)$ | [graph.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/routing/graph.py) |
| 7 | **Dijkstra’s Algorithm** | Shortest path patrol computation | $O((V + E) \log V)$ | $O((V + E) \log V)$ | $O(V)$ | [dijkstra.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/routing/dijkstra.py) |
| 8 | **Breadth-First Search (BFS)** | Shortest hops & level-by-level exploration | $O(V + E)$ | $O(V + E)$ | $O(V)$ | [traversal.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/routing/traversal.py) |
| 9 | **Depth-First Search (DFS)** | Topological exploration & cycle detection | $O(V + E)$ | $O(V + E)$ | $O(V)$ | [traversal.py](file:///C:/Users/hp/.gemini/antigravity/scratch/LANTERN_CORPS/backend/routing/traversal.py) |

---

## 1. DBSCAN (Density-Based Spatial Clustering of Applications with Noise)

### Description
DBSCAN is an unsupervised machine learning clustering algorithm that groups together points that are closely packed together (points with many nearby neighbors), marking points that lie alone in low-density regions as noise outliers (assigned cluster ID `-1`).

### Mathematical Formulation
Given a dataset $D$ of points on Earth's surface:
1. Coordinates $(\text{lat}, \text{lon})$ are converted to radians:
   $$\phi = \text{lat} \times \frac{\pi}{180}, \quad \lambda = \text{lon} \times \frac{\pi}{180}$$
2. The distance between points $p_1, p_2$ is computed using the Great-Circle Haversine metric:
   $$d(p_1, p_2) = 2 R \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos \phi_1 \cos \phi_2 \sin^2\left(\frac{\Delta \lambda}{2}\right)} \right)$$
   Where $R \approx 6371.0\text{ km}$.
3. The neighborhood threshold $\epsilon$ in radians is defined as:
   $$\epsilon_{\text{rad}} = \frac{\text{radius\_km}}{6371.0}$$
4. A point $p$ is a **core point** if $|\mathcal{N}_{\epsilon}(p)| \ge \text{min\_samples}$.

### Usage in Project
DBSCAN groups thousands of disparate historical incidents into distinct operational hotspots without requiring an arbitrary pre-defined cluster count $k$ (unlike $k$-means), while filtering out isolated false alarms as noise.

- **Time Complexity**: $O(n \log n)$ when backed by spatial indexing; $O(n^2)$ worst-case brute-force.
- **Space Complexity**: $O(n)$ to store cluster labels and neighborhood graphs.
- **File**: `backend/spatial/dbscan_hotspots.py`

---

## 2. KD-Tree / BallTree (k-Dimensional Spatial Index)

### Description
A KD-Tree is a binary space-partitioning tree used for organizing points in a $k$-dimensional space. For geographic coordinates, a BallTree utilizing the Haversine metric partitions space into nested hyperspheres (balls).

### Usage in Project
Used for $k$-nearest neighbor ($k$-NN) incident queries. When a patrol unit or analyst selects a coordinate on the map, the KD-Tree quickly retrieves the nearest historical incidents within milliseconds.

- **Time Complexity**:
  - Build: $O(n \log n)$
  - Nearest Neighbor Query: $O(\log n)$ average, $O(n)$ worst-case.
- **Space Complexity**: $O(n)$ tree storage.
- **File**: `backend/spatial/kdtree.py`

---

## 3. 2D QuadTree

### Description
A QuadTree is a hierarchical 2D space-partitioning tree where every internal node has exactly four children:
- Northwest (`nw`)
- Northeast (`ne`)
- Southwest (`sw`)
- Southeast (`se`)

Each node maintains a rectangular `Boundary` specified by center coordinates $(c_x, c_y)$ and half-dimensions $(h_w, h_h)$. When the number of points within a node exceeds `capacity` (default 4), the node subdivides into four sub-quadrants and redistributes subsequent insertions.

### Algorithmic Operations
- **`insert(Point)`**:
  - If boundary does not contain point $\to$ return `False`.
  - If capacity not reached and not subdivided $\to$ append point and return `True`.
  - Otherwise, subdivide if not already divided, then recursively insert into child quadrants.
- **`query(Boundary)`**:
  - If query boundary does not intersect node boundary $\to$ prune subtree and return empty list.
  - Check internal points against query boundary.
  - Recursively query all four child quadrants and aggregate.

### Usage in Project
Accelerates rectangular viewport and bounding-box queries on the React Leaflet map.

- **Time Complexity**:
  - Insertion: $O(\log n)$ average, $O(n)$ degenerate worst-case.
  - Window Query: $O(k + \log n)$ where $k$ is number of points retrieved.
- **Space Complexity**: $O(n)$
- **File**: `backend/spatial/quadtree.py`

---

## 4. Binary Max-Heap (Priority Queue)

### Description
A binary heap is a complete binary tree that satisfies the heap property: in a max-heap, for any given node $C$, if $P$ is a parent node of $C$, then the priority value of $P$ is greater than or equal to the priority value of $C$.

### Multi-Criteria Priority Formula
The priority score $S$ of a hotspot area is calculated as:
$$S = w_f \cdot \tilde{F} + w_s \cdot \tilde{S} + w_r \cdot \tilde{R}$$
Where:
- $\tilde{F} \in [0, 100]$: Min-max normalized incident frequency (count).
- $\tilde{S} \in [0, 100]$: Min-max normalized average incident severity.
- $\tilde{R} \in [0, 100]$: Min-max normalized recency score ($100 - \Delta\text{days normalized}$).
- Weights satisfy $w_f + w_s + w_r = 1.0$.

### Implementation Details
Implemented via Python’s `heapq` module using negated priority tuples: `(-priority, counter, item)`. This transforms Python's min-heap into a stable max-heap.

- **Time Complexity**:
  - `insert()`: $O(\log n)$
  - `peek()`: $O(1)$
  - `pop_max()`: $O(\log n)$
  - `get_all_sorted()`: $O(n \log n)$
- **Space Complexity**: $O(n)$
- **File**: `backend/priority/max_heap.py`

---

## 5. Hash Table (AreaLookup)

### Description
A direct-address hash table storing key-value pairs where key is `area_id` and value is the aggregated incident dictionary.

### Usage in Project
Provides $O(1)$ constant-time lookup when the frontend or routing engine queries metadata for a specific neighborhood or cluster ID.

- **Time Complexity**:
  - Insert: $O(1)$ average
  - Lookup (`get`): $O(1)$ average
  - Delete (`remove`): $O(1)$ average
- **Space Complexity**: $O(n)$
- **File**: `backend/priority/area_hash.py`

---

## 6. Adjacency List Graph

### Description
A graph $G = (V, E)$ where $V$ is a set of road intersections (nodes) and $E$ is a set of weighted edges representing street segments. Stored internally as an adjacency list:
```python
self.adj = {
    "A": [("B", 4.5), ("C", 8.0)],
    "B": [("A", 4.5), ("C", 2.1)],
    "C": [("A", 8.0), ("B", 2.1)]
}
```

### Safety Constraints
Edges with negative weights are strictly rejected by raising `ValueError("Weights must be positive")`, preventing invalid distance states and infinite cycles.

- **Space Complexity**: $O(V + E)$
- **File**: `backend/routing/graph.py`

---

## 7. Dijkstra's Shortest Path Algorithm

### Description
Dijkstra’s algorithm finds the shortest path between nodes in a graph with non-negative edge weights.

### Execution Steps
1. Initialize `dist[start] = 0` and `dist[v] = ∞` for all $v \ne \text{start}$.
2. Insert `(0, start)` into a min-priority queue (binary heap).
3. While priority queue is not empty:
   - Extract node $u$ with minimum tentative distance $d$.
   - If $d > \text{dist}[u]$, continue (stale entry).
   - For each neighbor $(v, w)$ of $u$:
     - If $\text{dist}[u] + w < \text{dist}[v]$:
       - Update $\text{dist}[v] = \text{dist}[u] + w$
       - Set $\text{previous}[v] = u$
       - Push $(\text{dist}[v], v)$ into priority queue.
4. Backtrack from destination node to start node using `previous` dictionary to reconstruct the ordered path sequence.

### Disconnected Node Handling
If a target node is unreachable (such as isolated node `Z`), `dist[Z]` remains $\infty$ and `reconstruct_path()` returns an empty list `[]`, signaling to the API to return a descriptive unreachable response.

- **Time Complexity**: $O((V + E) \log V)$ using binary min-heap.
- **Space Complexity**: $O(V)$ for distance table, visited set, and predecessor map.
- **Files**: `backend/routing/dijkstra.py`, `backend/routing/path_utils.py`

---

## 8. Breadth-First Search (BFS)

### Description
BFS explores graph vertices level by level using a First-In-First-Out (FIFO) queue (`collections.deque`), visiting all immediate neighbors before advancing deeper.

### Usage in Project
Calculates minimum hop-distance patrol sweeps and verifies network connectivity. Maintains a `visited` set to prevent infinite loops in cyclic graphs.

- **Time Complexity**: $O(V + E)$
- **Space Complexity**: $O(V)$
- **File**: `backend/routing/traversal.py`

---

## 9. Depth-First Search (DFS)

### Description
DFS explores as deep as possible along each branch before backtracking using a Last-In-First-Out (LIFO) stack or recursion.

### Usage in Project
Explores alternative perimeter patrol paths and identifies connected components in the road network. Maintains a `visited` set to avoid cyclic traps.

- **Time Complexity**: $O(V + E)$
- **Space Complexity**: $O(V)$
- **File**: `backend/routing/traversal.py`
