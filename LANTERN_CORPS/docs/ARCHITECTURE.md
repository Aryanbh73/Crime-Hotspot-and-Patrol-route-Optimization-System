# System Architecture: LANTERN CORPS

## 1. High-Level Architecture Overview

LANTERN CORPS is architected around a modern **Three-Tier Software Architecture**:
1. **Presentation Tier (Frontend)**: A React 18 Single-Page Application (SPA) providing an interactive user interface, data visualizations, dynamic parameter forms, and geospatial map rendering.
2. **Application Tier (Backend API & Services)**: A high-performance Python FastAPI service layer responsible for request validation, workflow orchestration, caching, and serving JSON endpoints.
3. **Domain & Computational Tier (Core DSA & Processing Modules)**: Independent, pure-Python modules implementing core data structures, algorithms, spatial indexing, scoring engines, and graph solvers.

---

## 2. Three-Tier Architecture Diagram

```mermaid
graph TD
    subgraph Presentation Tier [Frontend - React 18 / Vite]
        UI[User Interface]
        Pages[Dashboard / Hotspots / Priority / Routing / Data]
        Components[Leaflet Map / Recharts / Forms / Tables]
        APIClient[Axios API Client]
        UI --> Pages --> Components --> APIClient
    end

    subgraph Application Tier [Backend API - FastAPI / Uvicorn]
        Router[FastAPI Route Controllers]
        Middleware[CORS & Exception Handlers]
        Services[Service Layer: Incident, Hotspot, Priority, Routing]
        APIClient <==>|HTTP / JSON REST| Router
        Router --> Middleware --> Services
    end

    subgraph Domain & Processing Tier [Algorithms & Data Structures]
        DataProc[Data Processing & Cleaner]
        Spatial[Spatial Indexing & DBSCAN]
        Priority[Priority Scoring & Max-Heap]
        RoutingEng[Graph Engine & Dijkstra]
        
        Services --> DataProc
        Services --> Spatial
        Services --> Priority
        Services --> RoutingEng
    end

    subgraph Data Tier [File & Storage Layer]
        CSVFiles[(CSV Datasets: sample_incidents.csv, roads.csv)]
        Uploads[(Uploaded Files / cleaned_incidents.csv)]
        DataProc <--> CSVFiles
        DataProc <--> Uploads
    end
```

---

## 3. End-to-End Data Flow

The core system workflow proceeds in a deterministic, sequential pipeline:

```mermaid
sequenceDiagram
    autonumber
    actor User as Security Analyst
    participant UI as React Dashboard
    participant API as FastAPI Controllers
    participant Service as Service Orchestrators
    participant Core as DSA & Processing Modules
    participant Storage as CSV Storage

    User->>UI: Request Incident Ingestion & Cleaning
    UI->>API: POST /api/incidents/clean
    API->>Service: clean_and_save()
    Service->>Storage: Read raw CSV
    Service->>Core: Validate schema & sanitize coordinates
    Core-->>Service: Return cleaned DataFrame & metric counts
    Service->>Storage: Persist cleaned CSV
    Service-->>API: Cleaning summary JSON
    API-->>UI: 200 OK + Cleaning Metrics

    User->>UI: Configure DBSCAN (eps_km, min_samples) & Detect
    UI->>API: POST /api/hotspots/detect
    API->>Service: detect_and_summarize()
    Service->>Core: DBSCAN with Haversine metric on radians
    Core-->>Service: Clustered incidents & Centroid summaries
    Service-->>API: Hotspots summary list
    API-->>UI: 200 OK + GeoJSON / Hotspot Clusters

    User->>UI: Set Priority Weights (Frequency, Severity, Recency)
    UI->>API: POST /api/priority/calculate
    API->>Service: calculate_priorities(weights)
    Service->>Core: Normalize features & push to MaxHeap
    Core-->>Service: MaxHeap ranked priority queue & AreaLookup map
    Service-->>API: Ordered priority list
    API-->>UI: 200 OK + Ranked Hotspots

    User->>UI: Select Start Node & Destination Node
    UI->>API: POST /api/routing/shortest-path
    API->>Service: find_shortest_path(start, end)
    Service->>Core: Dijkstra's Algorithm on Adjacency List Graph
    Core-->>Service: Minimum distance & predecessor sequence
    Service-->>API: {success: true, path: [...], total_cost: N}
    API-->>UI: 200 OK + Route Overlay on Map
```

---

## 4. Module Interconnections & Dependency Flow

The system maintains strict architectural layering to prevent cyclic dependencies:

```text
[Data Processing Layer]
   data_loader.py + data_cleaner.py + validators.py
          │
          ▼
   [Spatial Analysis Layer]
   dbscan_hotspots.py + hotspot_summary.py + quadtree.py + kdtree.py
          │
          ▼
   [Priority System Layer]
   priority_score.py + max_heap.py + area_hash.py
          │
          ▼
   [Routing & Graph Layer]
   graph.py + dijkstra.py + traversal.py + path_utils.py
          │
          ▼
   [Service Orchestration Layer]
   incident_service.py + hotspot_service.py + priority_service.py + routing_service.py
          │
          ▼
   [REST API Layer]
   incidents.py + hotspots.py + priority.py + routing.py + health.py
          │
          ▼
   [React Frontend Presentation]
```

### Module Responsibilities:
- **`data_processing`**: Responsible solely for I/O, column validation, type coercion, and coordinate bounds filtering. Does not import spatial or routing code.
- **`spatial`**: Receives clean DataFrames and produces cluster labels, centroid coordinates, and spatial indexes.
- **`priority`**: Ingests aggregated hotspot statistics and outputs prioritized queues and lookup tables.
- **`routing`**: Builds topological graph networks and calculates traversals and shortest paths.
- **`services`**: Bridges core computational algorithms with API state management and persistent caching.
- **`api`**: Translates HTTP requests into Pydantic models, calls the service layer, and returns formatted HTTP responses.

---

## 5. Frontend Architecture (React 18 SPA)

The frontend is structured as a component-driven Single Page Application using **React Router v6**:

```text
frontend/src/
├── main.jsx                 # React root DOM rendering
├── App.jsx                  # Application layout, Navbar, and Route definitions
├── index.css                # Global styles and Tailwind directives
├── api/
│   └── client.js            # Central Axios HTTP client with baseURL and interceptors
├── components/
│   ├── Navbar.jsx           # Top navigation bar with active route indicators
│   ├── Footer.jsx           # Application footer and project acknowledgments
│   ├── MapView.jsx          # Leaflet map component with cluster markers & route polylines
│   ├── IncidentChart.jsx    # Recharts bar and pie charts for incident analytics
│   ├── StatCard.jsx         # Metric display card for KPIs
│   └── LoadingSpinner.jsx   # Consistent loading state indicator
└── pages/
    ├── HomePage.jsx         # Landing page and architectural summary
    ├── DashboardPage.jsx    # High-level overview: stats, mini-map, analytical charts
    ├── HotspotsPage.jsx     # DBSCAN hyperparameter controls and hotspot cluster table
    ├── PriorityPage.jsx     # Weight sliders, priority recalculation, and ranked list
    ├── RoutingPage.jsx      # Source/Destination selectors, Dijkstra output, BFS/DFS
    ├── DataPage.jsx         # CSV file upload, validation review, and cleaning triggers
    └── AboutPage.jsx        # Project info, team responsibilities, and algorithm details
```

### Key Frontend Design Patterns:
- **Custom Axios Wrapper**: Consistently points to `http://127.0.0.1:8000/api` with automated JSON parsing and error handling.
- **Declarative Geospatial Rendering**: Leaflet `MapContainer`, `TileLayer`, `CircleMarker`, and `Polyline` components render dynamic coordinates received from FastAPI.
- **Responsive Layout**: Designed using Tailwind CSS for fluid grid alignment across desktop, laptop, and tablet displays.

---

## 6. Backend Architecture (FastAPI & Modular Services)

The backend follows an asynchronous, modular micro-framework architecture:

- **`main.py`**:
  - Initializes FastAPI application with metadata.
  - Registers `CORSMiddleware` supporting `http://localhost:5173` and `http://127.0.0.1:8000`.
  - Mounts routers under `/api` (`/health`, `/incidents`, `/hotspots`, `/priority`, `/routing`).
  - Registers a lifespan/startup event verifying the existence of `data/`, `data/uploads/`, and default datasets.
- **`config.py`**:
  - Centralizes configuration parameters (paths, default clustering radius, default priority weights, server host/port).
- **Service Layer Pattern**:
  - Decouples HTTP request/response logic from domain computations.
  - Facilitates unit testing of business logic without spinning up an HTTP server.
  - Implements in-memory module caching for fast subsequent data retrieval.

---

## 7. Data Storage & Management

LANTERN CORPS employs a file-based storage architecture with in-memory caching:
- **`data/sample_incidents.csv`**: Baseline immutable synthetic incident dataset.
- **`data/cleaned_incidents.csv`**: Sanitized dataset generated following validation and cleaning runs.
- **`data/roads.csv`**: Road network topology containing source, destination, and edge weights.
- **`data/uploads/`**: Isolated storage for user-submitted CSV files uploaded via the web interface.
- **In-Memory Cache**: Service modules retain active DataFrames and calculated Max-Heap structures in memory for instant response times without redundant disk I/O.
