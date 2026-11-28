# User Guide & Operational Manual: LANTERN CORPS

Welcome to the **LANTERN CORPS** User Guide. This manual walks you through each page of the web application, detailing user workflows, interactive controls, visualization tools, and operational tips.

---

## Navigation & Layout

The top navigation bar provides instant access to all core sections of the platform:
- **Home**: Project introduction and quick launch.
- **Dashboard**: High-level statistical indicators, incident charts, and geographical summary map.
- **Hotspot Detection**: DBSCAN clustering controls, cluster table, and geographical cluster overlays.
- **Priority Areas**: Multi-criteria weight configuration, dynamic priority scoring, and ranked Max-Heap queue.
- **Route Optimization**: Interactive road graph, Dijkstra shortest path solver, and BFS/DFS traversals.
- **Data Management**: File ingestion, CSV format validation, and data cleaning pipeline.
- **About**: Architectural documentation, algorithmic background, and team responsibilities.

---

## Page-by-Page Walkthrough

### 1. Home Page (`/`)
- **Purpose**: Welcomes users, summarizes system capabilities, and highlights the algorithmic pipeline.
- **Key Elements**:
  - Hero banner with badge highlights and project description.
  - Interactive call-to-action button: **"Launch Dashboard"** directing to the analytics cockpit.
  - Architectural overview cards illustrating the data flow from CSV ingestion to route optimization.
  - Ethical notice regarding historical data analysis and synthetic test data.

---

### 2. Dashboard (`/dashboard`)
- **Purpose**: Provides a bird's-eye view of historical incident metrics and geographical distributions. All metrics load automatically upon page load.
- **Key Elements**:
  - **KPI Cards**:
    - Total Incident Count.
    - Active Hotspot Clusters.
    - Highest Priority Severity Area.
    - Total Road Network Nodes.
  - **Interactive Leaflet Mini-Map**: Displays incident marker pins across the city grid with color-coded severity indicators.
  - **Analytical Visualizations**:
    - **Incident Types Breakdown**: Bar chart illustrating counts across crime categories (Theft, Assault, Burglary, etc.).
    - **Severity Distribution**: Radial or bar distribution of incident severities on a 1–5 scale.
- **Tip**: Click on any map marker to view a popup displaying the incident ID, area, type, date, and severity score.

---

### 3. Hotspot Detection (`/hotspots`)
- **Purpose**: Empowers analysts to execute Density-Based Spatial Clustering of Applications with Noise (DBSCAN) across incident coordinates.
- **Interactive Controls**:
  - **Radius ($\epsilon$) Slider / Input (km)**: Sets the neighborhood search radius (default: `1.0 km`). Lower values yield tighter, smaller clusters; higher values merge adjacent areas.
  - **Min Samples Slider / Input**: Minimum number of incidents required to form a dense cluster core (default: `3`).
  - **"Detect Hotspots" Button**: Sends a `POST /api/hotspots/detect` request to the backend.
- **Output Views**:
  - **Interactive Map**: Renders color-coded circular cluster zones centered on calculated centroids. Outlier noise points are highlighted in gray with cluster ID `-1`.
  - **Hotspot Summary Table**: Displays Cluster ID, Area Name, Incident Count, Centroid Coordinates, Average Severity, and Latest Incident Date.

---

### 4. Priority Areas (`/priority`)
- **Purpose**: Dynamically ranks detected hotspot clusters to guide security patrol resource allocation.
- **Interactive Controls**:
  - **Frequency Weight Slider ($w_f$)**: Relative importance of incident volume (default: `0.50`).
  - **Severity Weight Slider ($w_s$)**: Relative importance of incident impact/violence (default: `0.30`).
  - **Recency Weight Slider ($w_r$)**: Relative importance of how recently incidents occurred (default: `0.20`).
  - **Constraint Warning**: The weights must sum to `1.0` ($100\%$). An indicator flags if the sum deviates.
  - **"Calculate Priorities" Button**: Dispatches custom weights to the backend Max-Heap priority engine.
- **Output Views**:
  - **Ranked Priority Queue**: Displays the top-ranked areas extracted from the Binary Max-Heap in strictly descending order.
  - **Normalized Metrics Breakdown**: View exact sub-scores for Frequency, Severity, and Recency for each zone.

---

### 5. Route Optimization (`/routing`)
- **Purpose**: Calculates optimal patrol routes and evaluates street network reachability.
- **Interactive Controls**:
  - **Source Node Dropdown**: Select the patrol origin (e.g., Node `A`).
  - **Destination Node Dropdown**: Select the destination patrol point (e.g., Node `G`).
  - **"Find Shortest Path" Button**: Solves Dijkstra’s algorithm and renders the optimal route.
  - **"Run BFS" / "Run DFS" Buttons**: Executes traversal algorithms and displays the visited node sequence.
- **Output Views**:
  - **Route Visualizer**: Highlights the active path edges in bold color on the road network graph.
  - **Route Metrics**: Displays Total Distance/Cost, Number of Hops, and Step-by-Step Path Sequence (e.g., `A → B → D → G`).
  - **Unreachable Alert**: If the selected destination is in an isolated component (e.g., Node `Z`), a warning modal details that no connecting path exists.

---

### 6. Data Management (`/data`)
- **Purpose**: Manage raw incident datasets, upload new CSV files, and trigger automated sanitization.
- **Interactive Controls**:
  - **CSV File Upload Zone**: Drag-and-drop or browse for a custom `.csv` incident file.
  - **"Upload & Validate" Button**: Verifies that required headers exist (`incident_id`, `area`, `latitude`, `longitude`, `severity`, `incident_type`, `date`).
  - **"Clean Data" Button**: Executes the data cleaner, eliminating duplicates, out-of-bound coordinates, and invalid severities.
- **Output Views**:
  - **Data Ingestion Preview**: First 10 rows of uploaded data with validation badges.
  - **Cleaning Summary Metrics**: Card displaying count of removed duplicates, invalid coordinates dropped, and cleaned rows retained.
  - **Download Button**: Download the sanitized `cleaned_incidents.csv` file directly.

---

### 7. About Page (`/about`)
- **Purpose**: Detailed technical reference explaining the system architecture, mathematical formulations, data structures, algorithms, and student team responsibilities.

---

## 💡 Operational Tips & Best Practices

1. **Sequential Workflow**:
   For optimal demonstration, follow the pipeline in logical order:
   $$\text{Data Management (Verify/Clean)} \longrightarrow \text{Hotspots (Run DBSCAN)} \longrightarrow \text{Priority (Tune Weights)} \longrightarrow \text{Routing (Compute Path)}$$
2. **DBSCAN Tuning**:
   If too many incidents are labeled as noise (`cluster = -1`), slightly increase the search radius $\epsilon$ (e.g., from `1.0` to `1.5 km`) or decrease `min_samples` (e.g., from `4` to `2`).
3. **Weight Summation**:
   When adjusting priority sliders, keep the three weights summing to $1.0$. If they sum to greater or less than $1.0$, the backend normalizes them or returns a warning prompt.
4. **Isolated Nodes**:
   Select Node `Z` as a destination in the Routing page to demonstrate the system's graceful handling of disconnected subgraphs.

---

## 🔧 Troubleshooting & Common Issues

| Issue | Cause | Solution |
| :--- | :--- | :--- |
| **"Failed to fetch" on Frontend** | Backend server is not running or CORS is misconfigured. | Ensure `uvicorn main:app --reload --app-dir backend` is running in a terminal. Verify backend output displays `Uvicorn running on http://127.0.0.1:8000`. |
| **Map Tiles Not Loading** | No internet connection or blocked OpenStreetMap CDN. | Ensure workstation has active internet access to fetch public OpenStreetMap raster tiles. |
| **Upload Rejected: Missing Columns** | Uploaded CSV lacks required headers. | Ensure CSV includes: `incident_id`, `area`, `latitude`, `longitude`, `severity`, `incident_type`, `date` (case-sensitive). |
| **Port 8000 Already in Use** | Another process is occupying port 8000. | Terminate the occupying process or run uvicorn on port 8001: `uvicorn main:app --port 8001 --app-dir backend` and update `frontend/src/api/client.js`. |
| **Pytest Not Found** | Virtual environment is not activated. | Run `.venv\Scripts\activate` before invoking `pytest tests/ -v`. |
