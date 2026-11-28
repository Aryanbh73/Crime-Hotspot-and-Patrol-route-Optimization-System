# Project Overview: LANTERN CORPS

## 1. Abstract

**LANTERN CORPS** (Crime Hotspot & Patrol Route Optimizer) is an integrated, full-stack geospatial decision-support application designed to ingest, process, analyze, and visualize historical incident data. By bringing together advanced Data Structures and Algorithms (DSA), spatial partitioning techniques, machine learning clustering, and full-stack web engineering, the system automates the transformation of raw incident logs into actionable operational insights. LANTERN CORPS identifies geographical incident clusters (hotspots) using Density-Based Spatial Clustering of Applications with Noise (DBSCAN), prioritizes resource allocations through a multi-factor scoring model managed by a custom Binary Max-Heap, and computes optimal transit routes across a modeled road network using Dijkstra's shortest path algorithm.

---

## 2. Problem Statement

Municipal public safety departments, campus security organizations, and community safety administrators routinely collect vast amounts of historical incident data. However, this data frequently suffers from critical operational bottlenecks:

1. **Unstructured & Dirty Records**: Raw CSV reports often contain duplicated entries, erroneous coordinates (e.g., latitude/longitude transposed or out of physical bounds), missing fields, and non-standard timestamps.
2. **Lack of Automated Spatial Aggregation**: Human analysts cannot manually discern high-density spatial patterns across thousands of geospatial records spread across complex street topologies. Simple bounding-box queries fail to capture irregular cluster shapes.
3. **Subjective Resource Allocation**: Without algorithmic prioritization, deciding which geographic sectors require immediate patrol deployment is prone to cognitive bias, ignoring the compounding effects of incident frequency, severity, and temporal recency.
4. **Suboptimal Routing**: Dispatching patrols or security personnel without graph-theoretic route optimization leads to delayed response times, increased fuel consumption, and inefficient network coverage.

There is a pronounced need for an automated, reproducible, data-driven system that bridges the gap between historical tabular data and spatial-route decision support.

---

## 3. Project Objectives

The LANTERN CORPS platform was constructed to fulfill six core technical objectives:

- **End-to-End Data Pipeline**: Construct an automated data validation and cleaning pipeline that parses raw CSV files, enforces coordinate and schema constraints, removes noise and duplicates, and exports high-integrity incident datasets.
- **Geospatial Hotspot Extraction**: Implement and fine-tune density-based spatial clustering (DBSCAN) using spherical haversine distance metrics to reliably discover arbitrary-shaped geographical incident clusters without requiring an a priori cluster count.
- **Hierarchical Spatial Indexing**: Implement and benchmark 2D spatial partitioning data structures—specifically a **QuadTree** and a **KD-Tree**—to achieve logarithmic ($O(\log n)$) complexity for spatial bounding queries and $k$-nearest neighbor calculations.
- **Algorithmic Priority Ranking**: Develop a multi-attribute decision matrix combining normalized Frequency, Severity, and Recency scores, and integrate a custom **Binary Max-Heap** to guarantee instant $O(1)$ top-priority area retrieval and $O(\log n)$ updates.
- **Graph-Based Patrol Optimization**: Model road infrastructures as weighted directed/undirected graphs and apply **Dijkstra’s Algorithm**, **Breadth-First Search (BFS)**, and **Depth-First Search (DFS)** to determine optimal dispatch routes and verify network reachability.
- **Interactive Geospatial Web Interface**: Build an intuitive, responsive React single-page application integrating interactive Leaflet maps, dynamic analytical charts, and real-time hyperparameter configuration sliders.

---

## 4. Project Scope

### Included in Scope
- **Data Ingestion & Cleaning**: Ingestion of CSV records containing incident IDs, area names, geographic coordinates, severity levels (1–5), incident categories, and dates. Automated error detection, coordinate boundary verification, and metric reporting.
- **Spatial Analysis & Clustering**: Haversine-based DBSCAN clustering, centroid calculations, cluster radius estimation, incident density aggregation, QuadTree point insertion and range queries, and KD-Tree nearest neighbor queries.
- **Priority Scoring**: Min-max feature normalization, customizable weights ($w_{\text{freq}} + w_{\text{sev}} + w_{\text{rec}} = 1.0$), priority score calculation, max-heap ranking, and hash table caching.
- **Routing Engine**: Weighted graph construction from tabular road records, Dijkstra shortest path finding with full predecessor path reconstruction, disconnected component isolation, and traversal order exploration (BFS/DFS).
- **Web Application & REST API**: Modular FastAPI RESTful backend, comprehensive CORS middleware, Pydantic schemas, and a responsive React frontend featuring Leaflet map rendering and Recharts visual analytics.
- **Automated Testing Suite**: Full Pytest coverage across all modules, including data, spatial, priority, routing, and HTTP API endpoints.

### Excluded from Scope
- **Live GPS Tracking / Vehicle Telemetry**: Real-time GPS stream ingestion from active patrol vehicles is outside the project scope.
- **Machine Learning Predictive Modeling**: The platform analyzes *historical* patterns; it does not train predictive time-series models (e.g., LSTM, ARIMA) to forecast future crime occurrences.
- **Turn-by-Turn GPS Navigation**: The system computes graph node paths across a modeled street network; it does not provide voice-guided turn-by-turn navigation or real-time traffic updates.
- **Multi-Agency User Access Control (RBAC)**: Authentication and role-based permissions are omitted in favor of an open academic engineering prototype.

---

## 5. System Limitations & Ethical Considerations

To ensure responsible academic use and engineering honesty, the following limitations must be noted:

1. **Historical Analysis, Not Predictive Policing**:
   > [!WARNING]
   > LANTERN CORPS is exclusively a historical retrospective analysis tool. It must **not** be construed as a predictive policing system. Identifying an area as a historical hotspot does not imply that an area or its residents are inherently prone to future criminal activity.

2. **Synthetic Data Dependency**:
   All default sample records (`data/sample_incidents.csv` and `data/roads.csv`) are purely synthetic, generated algorithmically to simulate realistic clustering, noise, and network topologies for testing and grading purposes.

3. **Illustrative Road Network**:
   The road network utilized in the routing module represents an illustrative node-edge topology (Nodes A through T, plus isolated node Z). It does not represent an entire metropolitan OpenStreetMap street network down to individual alleyways.

4. **Coordinate Simplification**:
   While DBSCAN applies the haversine formula on spherical radian coordinates to account for Earth's curvature, the QuadTree operates on 2D Euclidean projected planes suitable for local metropolitan bounding boxes.
