# API Documentation: LANTERN CORPS

The LANTERN CORPS backend exposes a RESTful JSON API using FastAPI. All endpoints are prefixed with `/api`.

- **Base URL**: `http://127.0.0.1:8000/api`
- **Interactive Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc Documentation**: `http://127.0.0.1:8000/redoc`

---

## Table of Contents
1. [Health Check](#1-health-check)
   - `GET /api/health`
2. [Incidents API](#2-incidents-api)
   - `GET /api/incidents`
   - `POST /api/incidents/upload`
   - `POST /api/incidents/clean`
   - `GET /api/incidents/summary`
3. [Hotspots API](#3-hotspots-api)
   - `POST /api/hotspots/detect`
   - `GET /api/hotspots`
   - `GET /api/hotspots/{hotspot_id}`
4. [Priority API](#4-priority-api)
   - `GET /api/priority`
   - `POST /api/priority/calculate`
5. [Routing API](#5-routing-api)
   - `GET /api/routing/nodes`
   - `POST /api/routing/shortest-path`
   - `POST /api/routing/bfs`
   - `POST /api/routing/dfs`

---

## 1. Health Check

### `GET /api/health`
Checks backend service availability and confirms data storage readiness.

- **Method**: `GET`
- **URL**: `/api/health`
- **Request Parameters / Body**: None
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-03-20T10:30:00.000Z",
  "data_files": {
    "sample_incidents_exist": true,
    "roads_exist": true,
    "cleaned_data_exist": true
  }
}
```

---

## 2. Incidents API

### `GET /api/incidents`
Retrieves all historical incident records currently loaded in the system.

- **Method**: `GET`
- **URL**: `/api/incidents`
- **Request Parameters / Body**: None
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "total": 52,
  "incidents": [
    {
      "incident_id": "INC001",
      "area": "Downtown Central",
      "latitude": 28.6139,
      "longitude": 77.2090,
      "severity": 4,
      "incident_type": "Robbery",
      "date": "2024-01-15"
    },
    {
      "incident_id": "INC002",
      "area": "Tech Park",
      "latitude": 28.6250,
      "longitude": 77.2180,
      "severity": 2,
      "incident_type": "Theft",
      "date": "2024-01-18"
    }
  ]
}
```

---

### `POST /api/incidents/upload`
Uploads a new CSV file containing incident records, validates required column headers, and saves it to the `data/uploads/` directory.

- **Method**: `POST`
- **URL**: `/api/incidents/upload`
- **Content-Type**: `multipart/form-data`
- **Request Body**:
  - `file`: CSV file (form-data file field)
- **Required Columns in CSV**:
  - `incident_id`, `area`, `latitude`, `longitude`, `severity`, `incident_type`, `date`
- **Success Status Code**: `200 OK`
- **Success Response (JSON)**:
```json
{
  "filename": "city_records_2024.csv",
  "row_count": 65,
  "columns_valid": true,
  "missing_columns": [],
  "preview": [
    {
      "incident_id": "UPL001",
      "area": "North Ridge",
      "latitude": 28.6300,
      "longitude": 77.2200,
      "severity": 3,
      "incident_type": "Burglary",
      "date": "2024-02-01"
    }
  ]
}
```
- **Error Responses**:
  - `400 Bad Request`: When required CSV columns are missing or file is not a valid CSV.
  ```json
  {
    "detail": "Missing required columns: ['severity', 'latitude']"
  }
  ```

---

### `POST /api/incidents/clean`
Triggers the data cleaning pipeline: removes duplicates, drops rows with coordinates outside $[-90, 90]$ or $[-180, 180]$, validates severity $(1 \le \text{severity} \le 5)$, and writes output to `cleaned_incidents.csv`.

- **Method**: `POST`
- **URL**: `/api/incidents/clean`
- **Request Parameters / Body**: None
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "status": "success",
  "summary": {
    "total_original": 60,
    "total_cleaned": 52,
    "duplicates_removed": 3,
    "invalid_coordinates_removed": 2,
    "missing_values_dropped": 2,
    "invalid_severities_removed": 1
  },
  "cleaned_file": "data/cleaned_incidents.csv"
}
```

---

### `GET /api/incidents/summary`
Calculates aggregated analytical summaries across the active incident dataset.

- **Method**: `GET`
- **URL**: `/api/incidents/summary`
- **Request Parameters / Body**: None
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "total_incidents": 52,
  "date_range": {
    "start_date": "2023-01-05",
    "end_date": "2024-03-12"
  },
  "severity_distribution": {
    "1": 8,
    "2": 14,
    "3": 15,
    "4": 10,
    "5": 5
  },
  "incident_types": {
    "Theft": 18,
    "Assault": 12,
    "Burglary": 10,
    "Robbery": 7,
    "Vandalism": 5
  },
  "areas": {
    "Downtown Central": 20,
    "Market Sector": 15,
    "Industrial Zone": 10,
    "North Suburbs": 7
  }
}
```

---

## 3. Hotspots API

### `POST /api/hotspots/detect`
Executes DBSCAN density clustering on incidents using haversine spherical distance metrics.

- **Method**: `POST`
- **URL**: `/api/hotspots/detect`
- **Request Body (JSON)**:
```json
{
  "eps_km": 1.0,
  "min_samples": 3
}
```
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "total_clusters": 4,
  "noise_points": 6,
  "eps_km": 1.0,
  "min_samples": 3,
  "hotspots": [
    {
      "cluster_id": 0,
      "area": "Downtown Central",
      "incident_count": 18,
      "center_lat": 28.6142,
      "center_lon": 77.2095,
      "avg_severity": 3.72,
      "latest_date": "2024-03-10",
      "incident_types": {
        "Theft": 10,
        "Robbery": 5,
        "Assault": 3
      }
    },
    {
      "cluster_id": 1,
      "area": "Market Sector",
      "incident_count": 14,
      "center_lat": 28.6450,
      "center_lon": 77.2300,
      "avg_severity": 3.20,
      "latest_date": "2024-03-08",
      "incident_types": {
        "Theft": 8,
        "Vandalism": 4,
        "Burglary": 2
      }
    }
  ]
}
```

---

### `GET /api/hotspots`
Returns the cached list of previously detected hotspot clusters.

- **Method**: `GET`
- **URL**: `/api/hotspots`
- **Request Parameters / Body**: None
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**: Same structure as the `hotspots` array returned by `/api/hotspots/detect`.

---

### `GET /api/hotspots/{hotspot_id}`
Retrieves detailed metrics and associated incidents for a specific cluster ID.

- **Method**: `GET`
- **URL**: `/api/hotspots/0`
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "cluster_id": 0,
  "area": "Downtown Central",
  "incident_count": 18,
  "center_lat": 28.6142,
  "center_lon": 77.2095,
  "avg_severity": 3.72,
  "latest_date": "2024-03-10",
  "incidents": [
    {
      "incident_id": "INC001",
      "latitude": 28.6139,
      "longitude": 77.2090,
      "severity": 4,
      "incident_type": "Robbery"
    }
  ]
}
```
- **Error Response**:
  - `404 Not Found`:
  ```json
  {
    "detail": "Hotspot with ID 999 not found"
  }
  ```

---

## 4. Priority API

### `GET /api/priority`
Retrieves priority-ranked hotspots sorted by highest priority first, extracted from the custom Binary Max-Heap.

- **Method**: `GET`
- **URL**: `/api/priority`
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "weights_used": {
    "frequency": 0.50,
    "severity": 0.30,
    "recency": 0.20
  },
  "priorities": [
    {
      "rank": 1,
      "cluster_id": 0,
      "area": "Downtown Central",
      "priority_score": 88.45,
      "metrics": {
        "frequency_score": 100.0,
        "severity_score": 82.5,
        "recency_score": 75.0
      },
      "center_lat": 28.6142,
      "center_lon": 77.2095
    },
    {
      "rank": 2,
      "cluster_id": 1,
      "area": "Market Sector",
      "priority_score": 64.20,
      "metrics": {
        "frequency_score": 72.0,
        "severity_score": 60.0,
        "recency_score": 50.0
      },
      "center_lat": 28.6450,
      "center_lon": 77.2300
    }
  ]
}
```

---

### `POST /api/priority/calculate`
Re-calculates priority scores with custom user weights.

- **Method**: `POST`
- **URL**: `/api/priority/calculate`
- **Request Body (JSON)**:
```json
{
  "weights": {
    "frequency": 0.60,
    "severity": 0.25,
    "recency": 0.15
  }
}
```
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "status": "success",
  "weights_used": {
    "frequency": 0.60,
    "severity": 0.25,
    "recency": 0.15
  },
  "total_ranked": 4,
  "priorities": [
    {
      "rank": 1,
      "cluster_id": 0,
      "area": "Downtown Central",
      "priority_score": 91.20,
      "metrics": {
        "frequency_score": 100.0,
        "severity_score": 82.5,
        "recency_score": 75.0
      }
    }
  ]
}
```
- **Error Response**:
  - `400 Bad Request`: If weights do not sum close to 1.0 or are negative.
  ```json
  {
    "detail": "Weights must sum to approximately 1.0"
  }
  ```

---

## 5. Routing API

### `GET /api/routing/nodes`
Returns the topological nodes and edges composing the road network graph.

- **Method**: `GET`
- **URL**: `/api/routing/nodes`
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "node_count": 20,
  "edge_count": 32,
  "nodes": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "Z"],
  "edges": [
    {"source": "A", "destination": "B", "weight": 4.5},
    {"source": "B", "destination": "C", "weight": 2.1},
    {"source": "A", "destination": "C", "weight": 8.0}
  ]
}
```

---

### `POST /api/routing/shortest-path`
Calculates the optimal shortest patrol path between a start node and an end node using Dijkstra’s Algorithm.

- **Method**: `POST`
- **URL**: `/api/routing/shortest-path`
- **Request Body (JSON)**:
```json
{
  "start": "A",
  "end": "C"
}
```
- **Success Status Code**: `200 OK`
- **Success Response (JSON)**:
```json
{
  "success": true,
  "start": "A",
  "end": "C",
  "path": ["A", "B", "C"],
  "total_cost": 6.6,
  "hops": 2,
  "message": "Shortest route successfully computed"
}
```
- **Unreachable Node Response (JSON)**:
```json
{
  "success": false,
  "start": "A",
  "end": "Z",
  "path": [],
  "total_cost": null,
  "hops": 0,
  "message": "Destination node 'Z' is unreachable from start node 'A'"
}
```
- **Error Response**:
  - `404 Not Found`:
  ```json
  {
    "detail": "Start node 'UNKNOWN' does not exist in the road network"
  }
  ```

---

### `POST /api/routing/bfs`
Executes a Breadth-First Search traversal originating from the designated node.

- **Method**: `POST`
- **URL**: `/api/routing/bfs`
- **Request Body (JSON)**:
```json
{
  "start": "A"
}
```
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "start": "A",
  "algorithm": "Breadth-First Search",
  "traversal_order": ["A", "B", "C", "D", "E", "F"],
  "visited_count": 6
}
```

---

### `POST /api/routing/dfs`
Executes a Depth-First Search traversal originating from the designated node.

- **Method**: `POST`
- **URL**: `/api/routing/dfs`
- **Request Body (JSON)**:
```json
{
  "start": "A"
}
```
- **Success Status Code**: `200 OK`
- **Response Format (JSON)**:
```json
{
  "start": "A",
  "algorithm": "Depth-First Search",
  "traversal_order": ["A", "B", "D", "F", "C", "E"],
  "visited_count": 6
}
```
