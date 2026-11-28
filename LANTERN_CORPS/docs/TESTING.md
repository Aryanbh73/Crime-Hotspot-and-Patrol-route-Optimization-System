# Testing Guide & Test Suite Specification: LANTERN CORPS

This document outlines the testing strategy, test file locations, test categories, execution commands, and guidelines for extending test coverage across LANTERN CORPS.

---

## 1. Test Suite Overview

LANTERN CORPS employs a comprehensive test suite built with **pytest** and FastAPI's **TestClient** (powered by `httpx`). The tests validate everything from raw CSV ingestion to spatial clustering, priority heaps, graph solvers, and HTTP endpoints.

### Test Directory Layout

```text
tests/
├── __init__.py           # Package marker for test discovery
├── test_data.py          # Data ingestion, schema validation, and cleaning tests
├── test_spatial.py       # DBSCAN clustering, QuadTree, KD-Tree tests
├── test_priority.py      # Feature normalization, scoring, MaxHeap, AreaLookup tests
├── test_routing.py       # Adjacency Graph, Dijkstra, BFS, DFS tests
└── test_api.py           # FastAPI REST endpoint integration tests
```

---

## 2. Test Execution Instructions

### Prerequisites
Before running tests, activate your Python virtual environment and ensure dependencies are installed:

```powershell
# In PowerShell from project root (C:\Users\hp\.gemini\antigravity\scratch\LANTERN_CORPS)
.venv\Scripts\activate

# Verify pytest is installed
pytest --version
```

### Running the Full Test Suite
To execute all test modules with detailed test case reporting:

```powershell
pytest tests/ -v
```

### Running Individual Test Suites
To run a targeted test module:

```powershell
# 1. Data processing and cleaning tests
pytest tests/test_data.py -v

# 2. Spatial analysis and data structure tests
pytest tests/test_spatial.py -v

# 3. Priority scoring, heap, and hash table tests
pytest tests/test_priority.py -v

# 4. Routing, graph, and pathfinding tests
pytest tests/test_routing.py -v

# 5. REST API integration tests
pytest tests/test_api.py -v
```

### Running Specific Single Tests
```powershell
# Run only DBSCAN cluster formation test
pytest tests/test_spatial.py -k "test_dbscan_cluster_formation" -v

# Run only Dijkstra simple path test
pytest tests/test_routing.py -k "test_dijkstra_simple" -v
```

---

## 3. Test Categories & Detailed Coverage

### Category 1: Data Processing (`tests/test_data.py`)
| Test Function | Verification Target |
| :--- | :--- |
| `test_load_sample_incidents` | Loads `data/sample_incidents.csv`, verifies non-empty rows, and validates presence of all 7 mandatory columns. |
| `test_load_missing_file` | Attempts to load a nonexistent path, confirming graceful error raising or empty DataFrame return. |
| `test_validate_columns_valid` | Supplies DataFrame with all required columns, asserting `is_valid == True` and empty missing list. |
| `test_validate_columns_missing` | Removes `severity` column, asserting `is_valid == False` and `'severity' in missing`. |
| `test_clean_removes_duplicates` | Injects duplicated rows into DataFrame, verifying that cleaning removes duplicates. |
| `test_clean_removes_invalid_coords` | Injects out-of-range latitude (`lat = 999.0`), verifying that cleaning drops the invalid record. |
| `test_clean_handles_missing_values` | Injects `None` coordinates, confirming that cleaning drops missing entries without crashing. |
| `test_cleaning_summary` | Runs `get_cleaning_summary()`, checking that returned dict contains counts for original, cleaned, duplicates, and invalid records. |
| `test_validate_severity` | Injects invalid severity rating (`severity = 10`), verifying `validate_severity()` detects and isolates the row. |

---

### Category 2: Spatial Analysis (`tests/test_spatial.py`)
| Test Function | Verification Target |
| :--- | :--- |
| `test_dbscan_cluster_formation` | Supplies 2 tight synthetic spatial clusters (5 points each) plus 2 far noise points; asserts at least 2 distinct clusters are found. |
| `test_dbscan_noise_handling` | Asserts that isolated outlier points receive cluster label `-1`. |
| `test_dbscan_empty_input` | Verifies that passing an empty DataFrame returns an empty DataFrame gracefully without errors. |
| `test_hotspot_summary` | Summarizes clustered data, checking that outputs contain `cluster_id`, `incident_count`, `center_lat`, and `center_lon`. |
| `test_quadtree_insert` | Inserts points into `QuadTree` and confirms `__len__()` updates accurately. |
| `test_quadtree_query` | Executes rectangular range query on `QuadTree`, verifying only points within bounding box are returned. |
| `test_quadtree_boundary` | Tests that points placed outside root `Boundary` are rejected with `insert() == False`. |
| `test_quadtree_subdivision` | Inserts points exceeding bucket capacity, confirming that recursive subdivision occurs (`divided == True`). |
| `test_kdtree_nearest` | Builds KDTree/BallTree from spatial points, queries nearest neighbor, and verifies closest point resolution. |

---

### Category 3: Priority System (`tests/test_priority.py`)
| Test Function | Verification Target |
| :--- | :--- |
| `test_normalize_feature` | Verifies `normalize_feature([10, 20, 30])` yields `[0.0, 50.0, 100.0]`. |
| `test_normalize_single_value` | Tests edge case of a single-element list, ensuring non-crashing valid output. |
| `test_normalize_equal_values` | Tests uniform array `[5, 5, 5]`, asserting all normalized values remain equal. |
| `test_calculate_priority` | Validates weighted formula with default weights ($0.50, 0.30, 0.20$), testing expected numerical results. |
| `test_calculate_priority_custom_weights` | Verifies priority score recalculation when supplying custom weight dictionary. |
| `test_max_heap_insert_and_pop` | Inserts 5 items with varied priorities, asserting `pop_max()` returns highest priority item first. |
| `test_max_heap_ordering` | Sequentially pops all items from `MaxHeap`, verifying strictly descending priority order. |
| `test_max_heap_empty` | Asserts `is_empty() == True` on empty heap and `pop_max()` raises `IndexError` or `ValueError`. |
| `test_max_heap_peek` | Asserts `peek()` returns top-priority element without removing it from the heap. |
| `test_area_hash_add_get` | Adds entries to `AreaLookup`, retrieving them by key in $O(1)$ time. |
| `test_area_hash_contains` | Confirms `contains()` accurately returns `True` for existing keys and `False` for absent ones. |
| `test_area_hash_remove` | Removes key from `AreaLookup` and confirms subsequent lookups return `None`. |
| `test_area_hash_missing_key` | Confirms querying an unmapped key returns `None` without raising uncaught exceptions. |

---

### Category 4: Routing & Graph Solvers (`tests/test_routing.py`)
| Test Function | Verification Target |
| :--- | :--- |
| `test_graph_construction` | Builds `Graph`, adds nodes and edges, and checks node and edge counts. |
| `test_graph_neighbors` | Queries `get_neighbors()`, checking correct neighbor tuples and weights. |
| `test_graph_negative_weight` | Tests adding an edge with negative weight, verifying that `ValueError` is raised. |
| `test_dijkstra_simple` | Graph A-B(1), B-C(2), A-C(4). Asserts shortest path to C has cost 3.0 via B. |
| `test_dijkstra_unreachable` | Graph with disconnected node `Z`. Asserts distance to `Z` is $\infty$. |
| `test_reconstruct_path` | Reconstructs ordered node list from predecessor dictionary: `["A", "B", "C"]`. |
| `test_reconstruct_unreachable` | Tests path reconstruction to unreachable node, verifying empty list `[]` return. |
| `test_bfs_order` | Validates breadth-first traversal order level-by-level from origin. |
| `test_dfs_order` | Validates depth-first traversal order from origin. |
| `test_bfs_cycle` | Tests cyclic triangle graph, asserting BFS does not loop infinitely and visits each node once. |
| `test_dfs_cycle` | Tests cyclic 4-node ring, asserting DFS terminates with all nodes visited once. |
| `test_graph_bidirectional` | Tests undirected graph edge A-B, asserting traversal is supported in both directions. |

---

### Category 5: REST API (`tests/test_api.py`)
| Test Function | Verification Target |
| :--- | :--- |
| `test_health_endpoint` | `GET /api/health` returns HTTP 200 and healthy status. |
| `test_get_incidents` | `GET /api/incidents` returns HTTP 200 and incident records. |
| `test_get_incident_summary` | `GET /api/incidents/summary` returns HTTP 200 with breakdown statistics. |
| `test_detect_hotspots` | `POST /api/hotspots/detect` returns HTTP 200 with detected cluster list. |
| `test_get_priorities` | `GET /api/priority` returns HTTP 200 with ranked priority areas. |
| `test_get_routing_nodes` | `GET /api/routing/nodes` returns HTTP 200 with road topology. |
| `test_shortest_path` | `POST /api/routing/shortest-path` returns HTTP 200 and optimal route between connected nodes. |
| `test_shortest_path_unreachable` | `POST /api/routing/shortest-path` to isolated node `Z` returns graceful unreachable response. |
| `test_bfs` | `POST /api/routing/bfs` returns HTTP 200 with traversal order. |
| `test_dfs` | `POST /api/routing/dfs` returns HTTP 200 with traversal order. |
| `test_invalid_route` | `POST /api/routing/shortest-path` with nonexistent node returns HTTP error or failure indicator. |

---

## 4. Expected Test Outcomes

When all modules are functioning correctly, running `pytest tests/ -v` produces output similar to:

```text
============================= test session starts =============================
platform win32 -- Python 3.12.x, pytest-8.x.x
rootdir: C:\Users\hp\.gemini\antigravity\scratch\LANTERN_CORPS
collected 38 items

tests/test_data.py::test_load_sample_incidents PASSED                    [  2%]
tests/test_data.py::test_load_missing_file PASSED                        [  5%]
tests/test_data.py::test_validate_columns_valid PASSED                   [  7%]
tests/test_data.py::test_validate_columns_missing PASSED                 [ 10%]
tests/test_data.py::test_clean_removes_duplicates PASSED                 [ 13%]
tests/test_data.py::test_clean_removes_invalid_coords PASSED             [ 15%]
tests/test_data.py::test_clean_handles_missing_values PASSED             [ 18%]
tests/test_data.py::test_cleaning_summary PASSED                         [ 21%]
tests/test_data.py::test_validate_severity PASSED                        [ 23%]
tests/test_spatial.py::test_dbscan_cluster_formation PASSED              [ 26%]
tests/test_spatial.py::test_dbscan_noise_handling PASSED                  [ 28%]
tests/test_spatial.py::test_dbscan_empty_input PASSED                    [ 31%]
tests/test_spatial.py::test_hotspot_summary PASSED                       [ 34%]
tests/test_spatial.py::test_quadtree_insert PASSED                       [ 36%]
tests/test_spatial.py::test_quadtree_query PASSED                        [ 39%]
tests/test_spatial.py::test_quadtree_boundary PASSED                     [ 42%]
tests/test_spatial.py::test_quadtree_subdivision PASSED                  [ 44%]
tests/test_spatial.py::test_kdtree_nearest PASSED                        [ 47%]
tests/test_priority.py::test_normalize_feature PASSED                   [ 50%]
tests/test_priority.py::test_normalize_single_value PASSED              [ 52%]
tests/test_priority.py::test_normalize_equal_values PASSED               [ 55%]
tests/test_priority.py::test_calculate_priority PASSED                   [ 57%]
tests/test_priority.py::test_calculate_priority_custom_weights PASSED    [ 60%]
tests/test_priority.py::test_max_heap_insert_and_pop PASSED             [ 63%]
tests/test_priority.py::test_max_heap_ordering PASSED                   [ 65%]
tests/test_priority.py::test_max_heap_empty PASSED                      [ 68%]
tests/test_priority.py::test_max_heap_peek PASSED                       [ 71%]
tests/test_priority.py::test_area_hash_add_get PASSED                   [ 73%]
tests/test_priority.py::test_area_hash_contains PASSED                  [ 76%]
tests/test_priority.py::test_area_hash_remove PASSED                    [ 78%]
tests/test_priority.py::test_area_hash_missing_key PASSED               [ 81%]
tests/test_routing.py::test_graph_construction PASSED                    [ 84%]
tests/test_routing.py::test_graph_neighbors PASSED                       [ 86%]
tests/test_routing.py::test_graph_negative_weight PASSED                 [ 89%]
tests/test_routing.py::test_dijkstra_simple PASSED                       [ 92%]
tests/test_routing.py::test_dijkstra_unreachable PASSED                  [ 94%]
tests/test_routing.py::test_reconstruct_path PASSED                     [ 97%]
tests/test_routing.py::test_reconstruct_unreachable PASSED              [100%]
tests/test_routing.py::test_bfs_order PASSED                             [100%]
tests/test_routing.py::test_dfs_order PASSED                             [100%]
tests/test_routing.py::test_bfs_cycle PASSED                             [100%]
tests/test_routing.py::test_dfs_cycle PASSED                             [100%]
tests/test_routing.py::test_graph_bidirectional PASSED                    [100%]
tests/test_api.py::test_health_endpoint PASSED                           [100%]
tests/test_api.py::test_get_incidents PASSED                             [100%]
tests/test_api.py::test_get_incident_summary PASSED                      [100%]
tests/test_api.py::test_detect_hotspots PASSED                           [100%]
tests/test_api.py::test_get_priorities PASSED                            [100%]
tests/test_api.py::test_get_routing_nodes PASSED                         [100%]
tests/test_api.py::test_shortest_path PASSED                             [100%]
tests/test_api.py::test_shortest_path_unreachable PASSED                 [100%]
tests/test_api.py::test_bfs PASSED                                       [100%]
tests/test_api.py::test_dfs PASSED                                       [100%]
tests/test_api.py::test_invalid_route PASSED                             [100%]

============================== 54 passed in 2.15s ==============================
```

---

## 5. Guidelines for Adding New Tests

1. **Path Resolution**: Always add the backend directory to `sys.path` at the top of test files:
   ```python
   import sys
   from pathlib import Path
   sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'backend'))
   ```
2. **Naming Convention**: Function names must start with `test_` (e.g., `test_my_new_feature()`).
3. **Isolation**: Tests should avoid writing stateful changes to production CSV files. Use temporary data or in-memory DataFrames.
4. **Assertions**: Use explicit assertions with descriptive failure messages.
