"""
LANTERN CORPS — Crime Hotspot & Patrol Route Optimizer
Main Pipeline Orchestration Script
Translates Historical Incident Data -> AI/ML Hotspots -> Max-Heap Priority -> Dijkstra Patrol Routing.
"""

import sys
from pathlib import Path

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
from src.data_processing.data_loader import load_incidents, load_roads, load_road_nodes
from src.data_processing.data_cleaner import clean_incidents, get_cleaning_summary
from src.spatial.dbscan_hotspots import detect_hotspots, summarize_hotspots
from src.spatial.kdtree import build_kdtree, nearest_incidents
from src.spatial.quadtree import QuadTree, Boundary, Point
from src.priority.priority_score import normalize_feature, calculate_priority
from src.priority.max_heap import MaxHeap
from src.priority.area_hash import AreaLookup
from src.routing.graph import Graph
from src.routing.dijkstra import dijkstra
from src.routing.traversal import bfs, dfs
from src.routing.path_utils import reconstruct_path


def run_pipeline(csv_path: str = "data/sample_incidents.csv", roads_path: str = "data/roads.csv"):
    """Execute the full end-to-end LANTERN CORPS pipeline."""
    print("=" * 80)
    print("  LANTERN CORPS — Crime Hotspot & Patrol Route Optimizer")
    print("  End-to-End Algorithmic Pipeline Execution")
    print("=" * 80)

    # 1. DATA INGESTION
    print("\n[Stage 1] Loading raw incident records from:", csv_path)
    raw_df = load_incidents(csv_path)
    print(f"  --> Ingested {len(raw_df)} raw records.")

    # 2. DATA CLEANING & VALIDATION
    print("\n[Stage 2] Cleaning & Standardizing Data...")
    clean_df = clean_incidents(raw_df)
    summary = get_cleaning_summary(raw_df, clean_df)
    print(f"  --> Clean records retained: {len(clean_df)} / {len(raw_df)}")
    print(f"  --> Removed duplicates: {summary.get('removed_duplicates', 0)}")
    print(f"  --> Invalid coordinates dropped: {summary.get('invalid_coords', 0)}")
    print(f"  --> Missing required fields dropped: {summary.get('missing_values', 0)}")

    # 3. SPATIAL ANALYSIS (DBSCAN)
    print("\n[Stage 3] Spatial Hotspot Detection (DBSCAN with Haversine Metric)...")
    clustered_df = detect_hotspots(clean_df, radius_km=1.0, min_samples=3)
    hotspots = summarize_hotspots(clustered_df)
    noise_count = int((clustered_df['cluster'] == -1).sum()) if 'cluster' in clustered_df.columns else 0
    print(f"  --> Discovered {len(hotspots)} dense incident clusters.")
    print(f"  --> Classified {noise_count} sparse incident records as noise points.")

    for h in hotspots:
        print(f"      • Cluster #{h['cluster_id']}: {h['area']} | Incidents: {h['incident_count']} | Avg Sev: {h['avg_severity']} | Centroid: ({h['center_lat']}, {h['center_lon']})")

    # 4. SPATIAL DATA STRUCTURES DEMONSTRATION
    print("\n[Stage 4] Demonstrating Spatial Data Structures (KD-Tree & QuadTree)...")
    # KD-Tree Nearest Neighbor query
    query_lat, query_lon = 28.6139, 77.2090  # Delhi Central
    knn_df = nearest_incidents(clean_df, query_lat, query_lon, k=3)
    print(f"  --> KD-Tree 3-NN search near ({query_lat}, {query_lon}):")
    for _, row in knn_df.iterrows():
        print(f"      - ID: {row['incident_id']} | Type: {row['incident_type']} | Dist: {row.get('distance_km', 'N/A')} km")

    # QuadTree Range Query
    # Boundary enclosing Central Delhi box
    root_box = Boundary(cx=77.20, cy=28.60, half_width=0.30, half_height=0.30)
    qtree = QuadTree(root_box, capacity=4)
    for _, row in clean_df.iterrows():
        qtree.insert(Point(x=float(row['longitude']), y=float(row['latitude']), data={'id': row['incident_id']}))
    
    query_box = Boundary(cx=77.21, cy=28.61, half_width=0.05, half_height=0.05)
    points_in_box = qtree.query_range(query_box)
    print(f"  --> QuadTree range window query [{query_box}]: {len(points_in_box)} incidents found.")

    # 5. MULTI-CRITERIA PRIORITIZATION (Binary Max-Heap & Hash Table)
    print("\n[Stage 5] Priority Scoring & Max-Heap Ranking...")
    freqs = [float(h['incident_count']) for h in hotspots]
    sevs = [float(h['avg_severity']) for h in hotspots]
    recencies = []
    for h in hotspots:
        try:
            recencies.append(pd.to_datetime(h['latest_date']).timestamp())
        except Exception:
            recencies.append(0.0)

    norm_freqs = normalize_feature(freqs)
    norm_sevs = normalize_feature(sevs)
    norm_recs = normalize_feature(recencies)

    max_heap = MaxHeap()
    area_lookup = AreaLookup()

    for i, h in enumerate(hotspots):
        p_score = calculate_priority(
            frequency_score=norm_freqs[i],
            severity_score=norm_sevs[i],
            recency_score=norm_recs[i],
            weights={'frequency': 0.50, 'severity': 0.30, 'recency': 0.20}
        )
        record = {
            'cluster_id': h['cluster_id'],
            'area': h['area'],
            'incident_count': h['incident_count'],
            'avg_severity': h['avg_severity'],
            'priority_score': p_score
        }
        max_heap.insert(p_score, record)
        area_lookup.add(str(h['cluster_id']), record)
        area_lookup.add(h['area'], record)

    sorted_ranks = max_heap.get_all_sorted()
    print("  --> Priority Ranked Sectors (Max-Heap order):")
    for rank, (score, item) in enumerate(sorted_ranks, start=1):
        print(f"      #{rank} Priority: {score:<6.2f} | Cluster {item['cluster_id']}: {item['area']} ({item['incident_count']} incidents, avg sev {item['avg_severity']})")

    # Hash table direct lookup verification
    top_cluster_id = str(sorted_ranks[0][1]['cluster_id'])
    retrieved = area_lookup.get(top_cluster_id)
    print(f"  --> Hash Table O(1) retrieval for top hotspot '{top_cluster_id}': {retrieved['area']} (Score: {retrieved['priority_score']})")

    # 6. ROUTE OPTIMIZATION (Graph, Dijkstra & Traversals)
    print("\n[Stage 6] Road Graph Construction & Patrol Route Optimization...")
    roads_df = load_roads(roads_path)
    nodes_df = load_road_nodes()

    graph = Graph(directed=True)
    for _, r in nodes_df.iterrows():
        graph.add_node(str(r['node_id']), name=str(r.get('name', 'Sector')), latitude=float(r['latitude']), longitude=float(r['longitude']))
    for _, r in roads_df.iterrows():
        graph.add_edge(str(r['source']), str(r['destination']), float(r['weight']))

    print(f"  --> Road network graph built: {graph.node_count()} vertices, {graph.edge_count()} directed edges.")

    # Dijkstra shortest path between Node A (Origin) and Node T (Terminal Target)
    start_node = 'A'
    end_node = 'T'
    distances, previous = dijkstra(graph, start_node)
    path = reconstruct_path(previous, start_node, end_node)
    cost = distances.get(end_node, float('inf'))
    print(f"  --> Dijkstra Shortest Route from [{start_node}] to [{end_node}]:")
    print(f"      Path: {' -> '.join(path)}")
    print(f"      Total Route Cost / Distance: {cost} units")

    # BFS and DFS Traversals
    bfs_seq = bfs(graph, start_node)
    dfs_seq = dfs(graph, start_node)
    print(f"  --> BFS Traversal ({len(bfs_seq)} nodes reachable): {' -> '.join(bfs_seq[:8])}...")
    print(f"  --> DFS Traversal ({len(dfs_seq)} nodes reachable): {' -> '.join(dfs_seq[:8])}...")

    print("\n" + "=" * 80)
    print("  [SUCCESS] All pipeline modules completed successfully!")
    print("  To launch the interactive dashboards:")
    print("    • Streamlit + Folium Dashboard: streamlit run src/dashboard/app.py")
    print("    • Full-Stack React + FastAPI:   python run.py")
    print("=" * 80 + "\n")

    return clean_df, clustered_df, hotspots


if __name__ == "__main__":
    clean, clustered, hotspots = run_pipeline()
