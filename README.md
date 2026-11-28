# LANTERN CORPS — Crime Hotspot & Patrol Route Optimizer

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18.x-61DAFB.svg)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-5.x-646CFF.svg)](https://vitejs.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status: Complete](https://img.shields.io/badge/Build-Passing-brightgreen.svg)]()

**LANTERN CORPS** is an end-to-end full-stack geospatial intelligence and patrol route optimization platform. Designed as an academic and engineering prototype, LANTERN CORPS analyzes historical incident datasets, identifies geographic clusters using density-based spatial clustering, ranks priority zones with a multi-criteria priority scoring engine and max-heap, and computes optimal dispatch and patrol routes across complex road networks using Dijkstra's algorithm and graph traversals.

> [!NOTE]
> **Prototype & Synthetic Data Notice**: LANTERN CORPS is a historical data analysis and algorithmic decision-support tool. It is **not** a predictive policing tool and does not claim to predict future crimes or label geographical neighborhoods as inherently dangerous. All sample data included is purely synthetic and intended exclusively for algorithm demonstration and evaluation.

---

## 🌟 Key Features

1. **Automated Data Processing & Validation Pipeline**
   - High-throughput ingestion of CSV incident records with strict column and coordinate range validation.
   - Automated cleaning: deduplication, latitude/longitude boundary enforcement (-90° to 90°, -180° to 180°), severity bounds verification (1–5 scale), and ISO-8601 date parsing.
   - Full data cleaning summary reporting discrepancies, dropped records, and quality metrics.

2. **Geospatial Hotspot Detection & Spatial Indexing**
   - **DBSCAN (Density-Based Spatial Clustering of Applications with Noise)**: Uses the haversine metric on radian coordinates to identify spherical surface clusters with configurable radius ($\epsilon$) and minimum sample density.
   - **QuadTree Partitioning**: 2D recursive space-partitioning tree for sub-linear bounding box window queries ($O(\log n)$ average).
   - **KD-Tree / BallTree Indexing**: Efficient $k$-nearest neighbor search ($O(\log n)$ search time) for rapid proximity resolution.
   - Comprehensive cluster metrics: centroid calculation, incident density, severity averages, and temporal ranges.

3. **Multi-Criteria Priority Scoring & Max-Heap Ranking**
   - Weighted scoring model integrating **Frequency** ($w_f$), **Severity** ($w_s$), and **Recency** ($w_r$) with configurable weight vectors ($\sum w_i = 1.0$).
   - Dynamic min-max feature normalization (scaled to $[0, 100]$).
   - Custom **Binary Max-Heap** priority queue ensuring $O(1)$ top-priority access and $O(\log n)$ priority extractions.
   - In-memory **Hash Table** lookup providing $O(1)$ direct access to area-level hotspot metrics.

4. **Patrol Route Optimization & Graph Traversals**
   - Road network modeled as a weighted graph with bidirectional edges and adjacency lists.
   - **Dijkstra’s Algorithm** with priority queue optimization for guaranteed single-source shortest path calculation ($O((V + E) \log V)$).
   - Path reconstruction utilities and graceful handling of unreachable disconnected components.
   - **Breadth-First Search (BFS)** and **Depth-First Search (DFS)** for comprehensive network inspection and topological exploration.

5. **Modern Interactive Web Dashboard**
   - React 18 single-page application built with Vite and Tailwind CSS.
   - Interactive spatial visualization with Leaflet / OpenStreetMap layers, custom cluster markers, and route polyline overlays.
   - Dynamic analytical charts (incident type breakdowns, severity distributions, temporal trends) powered by Recharts.
   - Real-time parameter controls for DBSCAN hyperparameters and priority weight sliders.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, Vite, React Router v6, Tailwind CSS, Lucide React icons, Leaflet / React-Leaflet, Recharts, Axios |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2, Python-dotenv, Aiofiles |
| **Data Processing & AI** | Pandas, NumPy, Scikit-learn (DBSCAN), SciPy (Spatial Indexing) |
| **Algorithms** | Dijkstra's Shortest Path, DBSCAN with Haversine metric, 2D QuadTree, KD-Tree, Binary Max-Heap, Hash Table, BFS, DFS |
| **Testing** | Pytest, FastAPI TestClient, HTTPX |
| **Data Storage** | Structured CSV file storage, in-memory caching layer |

---

## 📋 Prerequisites

Ensure the following tools are installed on your workstation:
- **Python**: Version 3.10, 3.11, or 3.12 (`python --version`)
- **Node.js**: Version 18.x or 20.x LTS (`node --version`)
- **npm**: Version 9.x or 10.x (`npm --version`)
- **Git** (optional, for version control)

---

## 🚀 Quick Start & How to Run

LANTERN CORPS provides three ways to run and demonstrate the system:

### Option 1: One-Command Full Pipeline Run (Terminal)
Executes all 6 pipeline stages (Ingestion -> Cleaning -> DBSCAN -> KD/QuadTree -> Max-Heap Priority -> Dijkstra Patrol Route) with formatted console output:
```bash
python main.py
```

### Option 2: Interactive Streamlit + Folium Map Dashboard
Runs the interactive Streamlit dashboard featuring live Folium maps, dynamic parameter sliders, spatial index queries, and Dijkstra patrol routes:
```bash
streamlit run src/dashboard/app.py
```
*(Or double-click `run_streamlit.bat` on Windows)*

### Option 3: Full-Stack React 18 + FastAPI Application
Concurrently launches the FastAPI backend (`http://127.0.0.1:8000`) and the Vite React frontend (`http://localhost:5173`):
```bash
python run.py
```
*(Or double-click `run_all.bat` on Windows)*

---

## 🧪 Running Automated Tests

All modules include unit and integration tests supporting both `unittest` and `pytest`:

```bash
# Run with Python's built-in unittest runner (as required in project specification)
python -m unittest discover -s tests -v

# Or run with pytest
pytest tests/ -v
```

---

## 🌐 Local Application URLs

| Service | URL | Description |
| :--- | :--- | :--- |
| **Streamlit Dashboard** | [http://localhost:8501](http://localhost:8501) | Streamlit & Folium Interactive Dashboard |
| **React Web Dashboard** | [http://localhost:5173](http://localhost:5173) | Modern Single-Page Application |
| **Backend API** | [http://127.0.0.1:8000](http://127.0.0.1:8000) | FastAPI REST Service |
| **Interactive API Docs** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Swagger UI for interactive testing |

---

## 📁 Project Structure

```text
LANTERN_CORPS/
├── .env.example                # Template for environment configuration
├── .gitignore                  # Git ignore rules for Python, Node, and IDE files
├── README.md                   # Primary project documentation and overview
├── requirements.txt            # Root Python package dependencies
├── backend/
│   ├── config.py               # Global settings, file paths, and default hyperparameters
│   ├── main.py                 # FastAPI application root, CORS configuration, router mounting
│   ├── requirements.txt        # Backend dependencies
│   ├── api/                    # REST API route controllers
│   │   ├── __init__.py
│   │   ├── health.py           # Health check and environment probe endpoints
│   │   ├── incidents.py        # Data retrieval, CSV upload, and cleaning endpoints
│   │   ├── hotspots.py         # Spatial DBSCAN clustering endpoints
│   │   ├── priority.py         # Priority scoring and Max-Heap ranking endpoints
│   │   └── routing.py          # Road graph shortest path and traversal endpoints
│   ├── data_processing/        # Data handling and cleansing modules
│   │   ├── __init__.py
│   │   ├── data_loader.py      # CSV ingestion utilities
│   │   ├── data_cleaner.py     # Deduplication, sanitization, coordinate bounds check
│   │   └── validators.py       # Schema validation and severity checks
│   ├── spatial/                # Spatial data structures and clustering
│   │   ├── __init__.py
│   │   ├── dbscan_hotspots.py  # Radian Haversine DBSCAN implementation
│   │   ├── hotspot_summary.py  # Hotspot aggregation, centroids, and metadata
│   │   ├── kdtree.py           # KD-Tree / BallTree k-NN spatial queries
│   │   └── quadtree.py         # Custom 2D QuadTree spatial index
│   ├── priority/               # Multi-attribute scoring and ranking
│   │   ├── __init__.py
│   │   ├── area_hash.py        # O(1) hash table lookup for area metadata
│   │   ├── max_heap.py         # Binary Max-Heap priority queue implementation
│   │   └── priority_score.py   # Min-max normalization and weighted scoring formula
│   ├── routing/                # Graph algorithms and route computation
│   │   ├── __init__.py
│   │   ├── dijkstra.py         # Dijkstra's shortest path algorithm
│   │   ├── graph.py            # Adjacency list graph data structure
│   │   ├── path_utils.py       # Path reconstruction from predecessor maps
│   │   └── traversal.py        # Breadth-First Search and Depth-First Search
│   └── services/               # Modular service orchestration layer
│       ├── __init__.py
│       ├── hotspot_service.py  # Spatial clustering and summary orchestration
│       ├── incident_service.py # Ingestion, cleaning, and storage coordination
│       ├── priority_service.py # Priority calculation, heap sorting, and caching
│       └── routing_service.py  # Graph construction, shortest path, and traversals
├── data/                       # Dataset directory
│   ├── sample_incidents.csv    # Synthetic historical incident records
│   ├── roads.csv               # Synthetic road network edge list
│   └── uploads/                # Directory for user-uploaded CSV files
├── docs/                       # Comprehensive documentation
│   ├── ALGORITHMS.md           # Theoretical analysis, time/space complexity
│   ├── API_DOCUMENTATION.md    # Complete endpoint specs, schemas, curl examples
│   ├── ARCHITECTURE.md         # Three-tier architecture, system diagrams, data flow
│   ├── PROJECT_OVERVIEW.md     # Problem statement, scope, limitations
│   ├── TEAM_RESPONSIBILITIES.md# 4-member roles, integration workflow
│   ├── TESTING.md              # Test plan, execution instructions, coverage
│   ├── USER_GUIDE.md           # Page-by-page operational walkthrough
│   └── screenshots/            # UI screenshots and application visuals
│       └── .gitkeep
├── frontend/                   # React 18 single-page application
│   ├── index.html              # HTML entry point
│   ├── package.json            # Node.js dependencies and build scripts
│   ├── vite.config.js          # Vite build tool configuration
│   └── src/                    # React source code (components, pages, styles)
└── tests/                      # Pytest automated test suite
    ├── __init__.py
    ├── test_api.py             # Integration tests for FastAPI endpoints
    ├── test_data.py            # Data loading, validation, and cleaning tests
    ├── test_priority.py        # Priority scoring, MaxHeap, and AreaLookup tests
    ├── test_routing.py         # Graph construction, Dijkstra, BFS/DFS tests
    └── test_spatial.py         # DBSCAN, QuadTree, KD-Tree spatial tests
```

---

## 📡 REST API Overview

| HTTP Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | System health check and dataset readiness status |
| `GET` | `/api/incidents` | Retrieve all historical incident records |
| `POST` | `/api/incidents/upload` | Upload and validate a new incidents CSV file |
| `POST` | `/api/incidents/clean` | Clean raw incidents data and return cleaning metrics |
| `GET` | `/api/incidents/summary` | Return aggregated summary statistics (types, dates, severities) |
| `POST` | `/api/hotspots/detect` | Run DBSCAN clustering with custom `eps_km` and `min_samples` |
| `GET` | `/api/hotspots` | Retrieve latest detected hotspot clusters |
| `GET` | `/api/hotspots/{id}` | Retrieve detailed metrics for a specific hotspot cluster |
| `GET` | `/api/priority` | Retrieve priority-ranked hotspots from Max-Heap |
| `POST` | `/api/priority/calculate` | Recalculate priority scores with custom weights |
| `GET` | `/api/routing/nodes` | Retrieve road network topology (nodes, edges, weights) |
| `POST` | `/api/routing/shortest-path` | Compute shortest route between two nodes via Dijkstra |
| `POST` | `/api/routing/bfs` | Execute Breadth-First Search traversal from start node |
| `POST` | `/api/routing/dfs` | Execute Depth-First Search traversal from start node |

For detailed request/response schemas and curl examples, see [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md).

---

## 🧪 Running Automated Tests

All modules include unit and integration tests written in `pytest`. To run the full test suite from the project root:

```powershell
# Activate virtual environment
.venv\Scripts\activate

# Run all test modules with verbose output
pytest tests/ -v
```

To run individual test suites:
```powershell
pytest tests/test_data.py -v       # Test data processing & cleaning
pytest tests/test_spatial.py -v    # Test DBSCAN, QuadTree, KD-Tree
pytest tests/test_priority.py -v   # Test scoring, Max-Heap, Hash Table
pytest tests/test_routing.py -v    # Test Graph, Dijkstra, BFS, DFS
pytest tests/test_api.py -v        # Test FastAPI REST endpoints
```

---

## 👥 Four-Member Team Structure

LANTERN CORPS was engineered to demonstrate modularity and clear separation of concerns across a 4-member student team:

- **Member 1 (Backend & Integration)**: FastAPI core, data processing pipeline, API routing, service layer integration.
- **Member 2 (Spatial Analysis)**: DBSCAN clustering, QuadTree 2D space partitioner, KD-Tree $k$-NN index, cluster summarizer.
- **Member 3 (Priority System)**: Feature normalization, weighted priority score algorithm, Binary Max-Heap, Area hash table.
- **Member 4 (Frontend & Routing)**: React SPA, interactive Leaflet maps, Recharts visualizer, Road Graph, Dijkstra shortest path, BFS/DFS traversals.

For detailed division of responsibilities and file ownership, see [docs/TEAM_RESPONSIBILITIES.md](docs/TEAM_RESPONSIBILITIES.md).

---

## 📄 License & Academic Attribution

This project is released under the **MIT License**. Created as an engineering demonstration project combining Advanced Data Structures, Spatial Algorithms, Machine Learning, and Full-Stack Web Development.
