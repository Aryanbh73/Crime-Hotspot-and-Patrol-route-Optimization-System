# Team Responsibilities & Integration Guide: LANTERN CORPS

LANTERN CORPS is specifically structured for collaborative development by a four-member engineering team. Each member is assigned exclusive ownership of decoupled functional modules, enabling parallel development without merge conflicts or overlapping responsibilities.

---

## 1. Member Ownership Matrix

```mermaid
graph TD
    subgraph Member 1 [Member 1: Backend & Integration]
        M1_Files[main.py, config.py, data_processing/, api/, services/, data/]
    end
    subgraph Member 2 [Member 2: Spatial Analysis]
        M2_Files[spatial/ dbscan, quadtree, kdtree, test_spatial.py]
    end
    subgraph Member 3 [Member 3: Priority System]
        M3_Files[priority/ scoring, max_heap, area_hash, test_priority.py]
    end
    subgraph Member 4 [Member 4: Frontend & Routing]
        M4_Files[frontend/, routing/ graph, dijkstra, traversal, test_routing.py]
    end
    
    M2_Files -->|Spatial Clusters| M1_Files
    M3_Files -->|Ranked Heaps| M1_Files
    M4_Files -->|Routing & UI| M1_Files
```

---

## 2. Detailed Member Assignments

### MEMBER 1 — BACKEND, DATA PROCESSING AND INTEGRATION
- **Role Title**: Lead Backend Engineer & Integration Architect
- **Files Owned**:
  - `backend/main.py`
  - `backend/config.py`
  - `backend/data_processing/` (`__init__.py`, `data_loader.py`, `data_cleaner.py`, `validators.py`)
  - `backend/api/` (`__init__.py`, `health.py`, `incidents.py`, `hotspots.py`, `priority.py`, `routing.py`)
  - `backend/services/` (`__init__.py`, `incident_service.py`, `hotspot_service.py`, `priority_service.py`, `routing_service.py`)
  - `data/` (`sample_incidents.csv`, `roads.csv`, `uploads/`)
  - `requirements.txt` & `backend/requirements.txt`
  - `tests/test_data.py` & `tests/test_api.py`
- **Core Tasks**:
  1. Initialize repository directory hierarchy and virtual environment setup.
  2. Implement data ingestion, CSV parsing, coordinate bounding validation, and data cleaning pipelines.
  3. Configure FastAPI application, CORS middleware, global exception handlers, and routing controllers.
  4. Build the service orchestration layer connecting spatial, priority, and routing modules to API endpoints.
  5. Execute end-to-end integration tests and verify full-stack system interoperability.

---

### MEMBER 2 — SPATIAL ANALYSIS
- **Role Title**: Geospatial Algorithms & Spatial Data Structures Specialist
- **Files Owned**:
  - `backend/spatial/` (`__init__.py`, `dbscan_hotspots.py`, `hotspot_summary.py`, `kdtree.py`, `quadtree.py`)
  - `tests/test_spatial.py`
- **Core Tasks**:
  1. Implement DBSCAN clustering algorithm leveraging Haversine spherical distance metrics on radian coordinates.
  2. Implement 2D QuadTree space partitioning (`Point`, `Boundary`, `QuadTree`) with sub-division and range query logic.
  3. Implement KD-Tree / BallTree for fast $k$-nearest neighbor incident lookup.
  4. Implement hotspot cluster summarizer to compute geographical centroids, average severities, and temporal spans.
  5. Author unit tests verifying cluster formation, noise filtering, QuadTree bounding box queries, and KD-Tree lookups.

---

### MEMBER 3 — PRIORITY SYSTEM
- **Role Title**: Decision Systems & Priority Queue Engineer
- **Files Owned**:
  - `backend/priority/` (`__init__.py`, `priority_score.py`, `max_heap.py`, `area_hash.py`)
  - `tests/test_priority.py`
- **Core Tasks**:
  1. Implement min-max feature normalization scaling raw metrics to a $[0, 100]$ interval.
  2. Implement multi-factor priority scoring algorithm ($w_{\text{freq}} \times F + w_{\text{sev}} \times S + w_{\text{rec}} \times R$) with configurable weight vectors.
  3. Implement custom Binary Max-Heap using Python’s `heapq` with inverted keys for $O(1)$ peek and $O(\log n)$ extraction.
  4. Implement `AreaLookup` hash table class for $O(1)$ average-time retrieval of zone metadata.
  5. Author unit tests verifying normalization edges, heap invariant maintenance, and hash map operations.

---

### MEMBER 4 — REACT WEBSITE AND ROUTING
- **Role Title**: Frontend UI/UX Developer & Graph Routing Specialist
- **Files Owned**:
  - `frontend/` (All files: `package.json`, `vite.config.js`, `src/pages/`, `src/components/`, `src/api/`)
  - `backend/routing/` (`__init__.py`, `graph.py`, `dijkstra.py`, `traversal.py`, `path_utils.py`)
  - `tests/test_routing.py`
- **Core Tasks**:
  1. Implement Adjacency List `Graph` supporting directed and undirected configurations, node/edge lookups, and negative weight rejection.
  2. Implement Dijkstra's algorithm with priority queue optimization and predecessor path reconstruction.
  3. Implement Breadth-First Search (BFS) and Depth-First Search (DFS) graph traversals with cycle protection.
  4. Develop the React 18 Single-Page Application with responsive Tailwind CSS layouts.
  5. Integrate interactive Leaflet maps with cluster markers, route polylines, and analytical Recharts visualizations.

---

## 3. Collaborative Integration Process (No GitHub Required)

The project is deliberately structured to support non-cloud integration using a **Local Shared Folder**, **Local Network Share (LAN)**, or **USB Flash Drive**.

### Shared-Folder Workflow

```text
[SHARED DIRECTORY: /LANTERN_CORPS_INTEGRATION/]
├── backend/
│   ├── api/               <-- Written by Member 1
│   ├── config.py          <-- Written by Member 1
│   ├── data_processing/   <-- Written by Member 1
│   ├── main.py            <-- Written by Member 1
│   ├── priority/          <-- Written by Member 3
│   ├── routing/           <-- Written by Member 4
│   ├── services/          <-- Written by Member 1
│   └── spatial/           <-- Written by Member 2
├── data/                  <-- Written by Member 1
├── docs/                  <-- Shared documentation
├── frontend/              <-- Written by Member 4
└── tests/
    ├── test_api.py        <-- Written by Member 1
    ├── test_data.py       <-- Written by Member 1
    ├── test_priority.py   <-- Written by Member 3
    ├── test_routing.py    <-- Written by Member 4
    └── test_spatial.py    <-- Written by Member 2
```

### Step-by-Step Integration Protocol

1. **Step 1: Foundation Setup (Member 1)**
   - Member 1 creates the primary project directory structure (`backend/`, `data/`, `frontend/`, `tests/`, `docs/`).
   - Copies `data/sample_incidents.csv` and `data/roads.csv` into `data/`.
   - Creates root `requirements.txt` and `backend/config.py`.

2. **Step 2: Module Placement (Members 2, 3, 4)**
   - **Member 2** copies their completed `spatial/` folder into `backend/spatial/` and `test_spatial.py` into `tests/`.
   - **Member 3** copies their completed `priority/` folder into `backend/priority/` and `test_priority.py` into `tests/`.
   - **Member 4** copies their completed `routing/` folder into `backend/routing/`, `test_routing.py` into `tests/`, and the entire `frontend/` directory to the project root.

3. **Step 3: Service & API Wiring (Member 1)**
   - Member 1 completes `backend/services/` and `backend/api/`, verifying that routers correctly import functions from `spatial`, `priority`, and `routing`.
   - Starts the backend server: `uvicorn main:app --reload --app-dir backend`.

4. **Step 4: Independent Module Testing**
   - Each member runs their respective test file:
     - Member 1: `pytest tests/test_data.py -v`
     - Member 2: `pytest tests/test_spatial.py -v`
     - Member 3: `pytest tests/test_priority.py -v`
     - Member 4: `pytest tests/test_routing.py -v`

5. **Step 5: Full Integration & Demonstration Verification**
   - Run the complete test suite: `pytest tests/ -v`.
   - Member 4 launches the React frontend (`npm run dev`) and verifies live API connectivity to `http://127.0.0.1:8000`.
