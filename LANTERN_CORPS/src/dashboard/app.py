"""
LANTERN CORPS — Crime Hotspot & Patrol Route Optimizer
Streamlit Web Dashboard with Interactive Folium Maps & Full Algorithmic Demonstration
"""

import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd
import numpy as np
from streamlit_folium import st_folium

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
from src.dashboard.map_view import render_cluster_map, render_routing_map, render_spatial_query_map

# Configure Streamlit page layout
st.set_page_config(
    page_title="LANTERN CORPS — Crime Hotspot & Patrol Route Optimizer",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished interface
st.markdown("""
<style>
    .main-header {
        font-family: 'Inter', -apple-system, sans-serif;
        font-weight: 800;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #38bdf8, #2dd4bf);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        margin-bottom: 0.2rem;
    }
    .metric-card {
        background-color: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }
    .disclaimer-box {
        background-color: #172554;
        border-left: 4px solid #3b82f6;
        padding: 12px 16px;
        border-radius: 4px;
        margin-bottom: 20px;
        font-size: 0.88rem;
    }
</style>
""", unsafe_allow_html=True)


# Cache dataset loading and cleaning
@st.cache_data
def get_base_data():
    raw = load_incidents("data/sample_incidents.csv")
    cleaned = clean_incidents(raw)
    return raw, cleaned


@st.cache_data
def get_road_data():
    roads = load_roads("data/roads.csv")
    nodes = load_road_nodes("data/road_nodes.csv")
    return roads, nodes


raw_df, clean_df = get_base_data()
roads_df, nodes_df = get_road_data()

# Sidebar Navigation
st.sidebar.markdown("## 🛡️ LANTERN CORPS")
st.sidebar.caption("Geospatial Hotspots & Route Optimizer")

page = st.sidebar.radio(
    "Navigation Module",
    [
        "1. Overview & Data Pipeline",
        "2. Hotspot Detection (DBSCAN)",
        "3. Spatial Queries (KD & Quad)",
        "4. Priority Areas (Max-Heap)",
        "5. Patrol Routing (Dijkstra)",
        "6. Viva & Complexity Guide"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Course Prototype Notice**\n\n"
    "LANTERN CORPS is a historical-data decision support prototype. "
    "Scores and clusters reflect historical concentrations under illustrative algorithms."
)

# ==============================================================================
# PAGE 1: OVERVIEW & DATA PIPELINE
# ==============================================================================
if page == "1. Overview & Data Pipeline":
    st.markdown('<div class="main-header">Operational Command Center</div>', unsafe_allow_html=True)
    st.caption("Historical incident record ingestion, validation, and preprocessing pipeline.")

    st.markdown("""
    <div class="disclaimer-box">
        <strong>Academic Notice:</strong> This prototype analyzes historical data to explore spatial concentrations
        and demonstrate data structures (KD-Tree, QuadTree, Max-Heap, Hash Table, Graph). It does not predict future crimes.
    </div>
    """, unsafe_allow_html=True)

    # Top KPI Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Raw Incident Records", len(raw_df))
    with c2:
        st.metric("Clean Valid Records", len(clean_df), delta=f"{len(clean_df)-len(raw_df)} dropped")
    with c3:
        st.metric("Unique Incident Types", clean_df['incident_type'].nunique())
    with c4:
        st.metric("Road Graph Vertices", len(nodes_df))

    st.markdown("### 📋 Incident Dataset Preview")
    tab1, tab2, tab3 = st.tabs(["Cleaned Records", "Raw Records", "CSV File Upload"])

    with tab1:
        st.dataframe(clean_df, use_container_width=True)
        csv_bytes = clean_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "⬇️ Download Cleaned CSV",
            data=csv_bytes,
            file_name="cleaned_incidents.csv",
            mime="text/csv"
        )

    with tab2:
        st.dataframe(raw_df, use_container_width=True)

    with tab3:
        uploaded_file = st.file_uploader("Upload custom incidents CSV", type=["csv"])
        if uploaded_file is not None:
            try:
                custom_df = pd.read_csv(uploaded_file)
                st.success(f"Uploaded CSV parsed: {len(custom_df)} rows")
                cleaned_custom = clean_incidents(custom_df)
                summary_custom = get_cleaning_summary(custom_df, cleaned_custom)
                st.write("**Cleaning Summary:**", summary_custom)
                st.dataframe(cleaned_custom.head(10), use_container_width=True)
            except Exception as e:
                st.error(f"Error processing CSV: {e}")

    # Dataset Analytics Charts
    st.markdown("### 📊 Distribution Analytics")
    colA, colB = st.columns(2)
    with colA:
        st.write("**Incidents by Type**")
        type_counts = clean_df['incident_type'].value_counts()
        st.bar_chart(type_counts)
    with colB:
        st.write("**Severity Level Distribution (1-5 Scale)**")
        sev_counts = clean_df['severity'].value_counts().sort_index()
        st.bar_chart(sev_counts)


# ==============================================================================
# PAGE 2: HOTSPOT DETECTION (DBSCAN)
# ==============================================================================
elif page == "2. Hotspot Detection (DBSCAN)":
    st.markdown('<div class="main-header">DBSCAN Hotspot Detection</div>', unsafe_allow_html=True)
    st.caption("Density-Based Spatial Clustering of Applications with Noise using Haversine spherical metric.")

    col_ctrl, col_map = st.columns([1, 2.5])

    with col_ctrl:
        st.markdown("#### Hyperparameters")
        radius_km = st.slider("Neighborhood Radius (eps km)", min_value=0.2, max_value=3.0, value=1.0, step=0.1)
        min_samples = st.slider("Min Samples to form Cluster", min_value=2, max_value=10, value=3, step=1)
        show_noise = st.checkbox("Show Noise Points (-1)", value=True)

        clustered_df = detect_hotspots(clean_df, radius_km=radius_km, min_samples=min_samples)
        hotspots = summarize_hotspots(clustered_df)
        noise_count = int((clustered_df['cluster'] == -1).sum()) if 'cluster' in clustered_df.columns else 0

        st.metric("Detected Hotspots", len(hotspots))
        st.metric("Noise Points (Filtered)", noise_count)

        st.markdown("---")
        st.markdown("**Clusters Discovered:**")
        for h in hotspots:
            st.markdown(f"• **Cluster {h['cluster_id']}**: {h['area']} ({h['incident_count']} incidents)")

    with col_map:
        st.markdown("#### Interactive Spatial Hotspot Map")
        m = render_cluster_map(clustered_df, hotspots, show_noise=show_noise)
        st_folium(m, width=900, height=520)

    st.markdown("### 📑 Hotspot Summary Table")
    if hotspots:
        summary_table = pd.DataFrame(hotspots)
        st.dataframe(summary_table, use_container_width=True)
    else:
        st.warning("No clusters formed under these parameters. Try increasing the radius or decreasing min_samples.")


# ==============================================================================
# PAGE 3: SPATIAL DATA STRUCTURES (KD-TREE & QUADTREE)
# ==============================================================================
elif page == "3. Spatial Queries (KD & Quad)":
    st.markdown('<div class="main-header">Spatial Data Structures Demonstration</div>', unsafe_allow_html=True)
    st.caption("KD-Tree k-NN spatial queries and QuadTree 2D recursive space-partitioning window queries.")

    tab_kd, tab_quad = st.tabs(["KD-Tree (k-Nearest Neighbors)", "QuadTree (2D Range Query)"])

    with tab_kd:
        st.markdown("### 🌲 KD-Tree / BallTree Proximity Queries")
        st.write(r"Efficient $O(\log n)$ nearest-neighbor retrieval on spherical Earth coordinates.")

        c1, c2 = st.columns([1, 2])
        with c1:
            q_lat = st.number_input("Query Latitude", value=28.6139, format="%.4f")
            q_lon = st.number_input("Query Longitude", value=77.2090, format="%.4f")
            k_val = st.slider("k Nearest Incidents", min_value=1, max_value=10, value=5)

            knn_res = nearest_incidents(clean_df, q_lat, q_lon, k=k_val)
            st.write(f"**Found {len(knn_res)} closest incidents:**")
            st.dataframe(knn_res[['incident_id', 'incident_type', 'severity', 'distance_km']], use_container_width=True)

        with c2:
            m_kd = render_spatial_query_map(clean_df, (q_lat, q_lon), nearest_df=knn_res)
            st_folium(m_kd, width=750, height=480)

    with tab_quad:
        st.markdown("### 🔲 QuadTree 2D Space Partitioning & Range Window Search")
        st.write("Recursively partitions 2D space into 4 quadrants (NW, NE, SW, SE) to answer rectangular bounding box window queries.")

        c1, c2 = st.columns([1, 2])
        with c1:
            box_cx = st.slider("Center Longitude (X)", min_value=77.10, max_value=77.30, value=77.21, step=0.01)
            box_cy = st.slider("Center Latitude (Y)", min_value=28.50, max_value=28.70, value=28.61, step=0.01)
            box_hw = st.slider("Half Width (deg lon)", min_value=0.01, max_value=0.10, value=0.05, step=0.01)
            box_hh = st.slider("Half Height (deg lat)", min_value=0.01, max_value=0.10, value=0.05, step=0.01)

            # Build QuadTree
            root_boundary = Boundary(cx=77.20, cy=28.60, half_width=0.40, half_height=0.40)
            qtree = QuadTree(root_boundary, capacity=4)
            for _, row in clean_df.iterrows():
                qtree.insert(Point(x=float(row['longitude']), y=float(row['latitude']), data={'id': row['incident_id']}))

            query_boundary = Boundary(cx=box_cx, cy=box_cy, half_width=box_hw, half_height=box_hh)
            matched_points = qtree.query_range(query_boundary)

            st.metric("Total Points in QuadTree", len(qtree))
            st.metric("Points Inside Bounding Box", len(matched_points))

        with c2:
            bbox_coords = (box_cx - box_hw, box_cy - box_hh, box_cx + box_hw, box_cy + box_hh)
            m_quad = render_spatial_query_map(
                clean_df,
                (box_cy, box_cx),
                query_box=bbox_coords,
                box_points=matched_points
            )
            st_folium(m_quad, width=750, height=480)


# ==============================================================================
# PAGE 4: PRIORITY AREAS (MAX-HEAP & HASH TABLE)
# ==============================================================================
elif page == "4. Priority Areas (Max-Heap)":
    st.markdown('<div class="main-header">Priority Scoring & Max-Heap Ranking</div>', unsafe_allow_html=True)
    st.caption("Multi-criteria scoring model with Binary Max-Heap priority queue and O(1) Hash Table lookup.")

    clustered_df = detect_hotspots(clean_df, radius_km=1.0, min_samples=3)
    hotspots = summarize_hotspots(clustered_df)

    if not hotspots:
        st.warning("No hotspots found to rank. Run DBSCAN with different parameters.")
    else:
        st.markdown("### ⚖️ Multi-Criteria Scoring Formula")
        st.latex(r"\text{Priority} = w_{\text{freq}} \times \text{Frequency} + w_{\text{sev}} \times \text{Severity} + w_{\text{rec}} \times \text{Recency}")

        c1, c2, c3 = st.columns(3)
        with c1:
            w_freq = st.slider("Frequency Weight", 0.0, 1.0, 0.50, 0.05)
        with c2:
            w_sev = st.slider("Severity Weight", 0.0, 1.0, 0.30, 0.05)
        with c3:
            w_rec = st.slider("Recency Weight", 0.0, 1.0, 0.20, 0.05)

        # Normalize features
        freqs = [float(h['incident_count']) for h in hotspots]
        sevs = [float(h['avg_severity']) for h in hotspots]
        recs = [pd.to_datetime(h['latest_date']).timestamp() for h in hotspots]

        norm_f = normalize_feature(freqs)
        norm_s = normalize_feature(sevs)
        norm_r = normalize_feature(recs)

        max_heap = MaxHeap()
        area_lookup = AreaLookup()

        for i, h in enumerate(hotspots):
            score = calculate_priority(
                frequency_score=norm_f[i],
                severity_score=norm_s[i],
                recency_score=norm_r[i],
                weights={'frequency': w_freq, 'severity': w_sev, 'recency': w_rec}
            )
            item = {
                'cluster_id': h['cluster_id'],
                'area': h['area'],
                'incident_count': h['incident_count'],
                'avg_severity': h['avg_severity'],
                'latest_date': h['latest_date'],
                'frequency_score': norm_f[i],
                'severity_score': norm_s[i],
                'recency_score': norm_r[i],
                'priority_score': score
            }
            max_heap.insert(score, item)
            area_lookup.add(str(h['cluster_id']), item)
            area_lookup.add(h['area'], item)

        sorted_items = max_heap.get_all_sorted()

        st.markdown("### 🏆 Max-Heap Priority Rankings")
        rank_records = []
        for rank, (score, it) in enumerate(sorted_items, start=1):
            rank_records.append({
                "Rank": rank,
                "Priority Score": score,
                "Cluster ID": it['cluster_id'],
                "Area / Sector": it['area'],
                "Incident Count": it['incident_count'],
                "Avg Severity": it['avg_severity'],
                "Latest Incident": it['latest_date'],
                "Norm Freq": it['frequency_score'],
                "Norm Sev": it['severity_score'],
                "Norm Rec": it['recency_score']
            })

        st.dataframe(pd.DataFrame(rank_records), use_container_width=True)

        st.markdown("---")
        st.markdown("### ⚡ Hash Table O(1) Instant Record Lookup")
        query_key = st.selectbox("Select Area or Cluster ID to retrieve from Hash Table:", [str(h['cluster_id']) for h in hotspots] + [h['area'] for h in hotspots])
        record = area_lookup.get(query_key)
        if record:
            st.json(record)


# ==============================================================================
# PAGE 5: ROUTE OPTIMIZATION (DIJKSTRA, BFS & DFS)
# ==============================================================================
elif page == "5. Patrol Routing (Dijkstra)":
    st.markdown('<div class="main-header">Patrol Route Optimization & Graph Traversals</div>', unsafe_allow_html=True)
    st.caption("Dijkstra's shortest path algorithm and topological graph traversals across road network.")

    # Build Graph
    graph = Graph(directed=True)
    for _, r in nodes_df.iterrows():
        graph.add_node(str(r['node_id']), name=str(r.get('name', 'Sector')), latitude=float(r['latitude']), longitude=float(r['longitude']))
    for _, r in roads_df.iterrows():
        graph.add_edge(str(r['source']), str(r['destination']), float(r['weight']))

    all_nodes = sorted(graph.get_nodes())

    col_ctrl, col_map = st.columns([1, 2.5])

    with col_ctrl:
        st.markdown("#### Route Parameters")
        start_node = st.selectbox("Origin Dispatch Node", all_nodes, index=0)
        end_node = st.selectbox("Destination Target Node", all_nodes, index=len(all_nodes)-3)

        run_dijkstra = st.button("🚀 Calculate Optimal Route (Dijkstra)", type="primary")

        distances, previous = dijkstra(graph, start_node)
        path = reconstruct_path(previous, start_node, end_node)
        cost = distances.get(end_node, float('inf'))

        if cost < float('inf'):
            st.success(f"**Shortest Path Found!**\n\nTotal Route Cost: **{cost}** units")
            st.write(f"**Path Sequence ({len(path)} hops):**")
            st.write(" ➔ ".join(path))
        else:
            st.error(f"Node '{end_node}' is unreachable from node '{start_node}'.")

        st.markdown("---")
        st.markdown("#### Graph Traversals")
        c_bfs, c_dfs = st.columns(2)
        with c_bfs:
            if st.button("Run BFS"):
                bfs_order = bfs(graph, start_node)
                st.write(f"**BFS Order ({len(bfs_order)} nodes):**")
                st.write(" ➔ ".join(bfs_order[:8]) + "...")
        with c_dfs:
            if st.button("Run DFS"):
                dfs_order = dfs(graph, start_node)
                st.write(f"**DFS Order ({len(dfs_order)} nodes):**")
                st.write(" ➔ ".join(dfs_order[:8]) + "...")

    with col_map:
        st.markdown("#### Road Network & Route Map")
        nodes_list = []
        for nid in all_nodes:
            attrs = graph.get_node_attributes(nid)
            nodes_list.append({
                'id': nid,
                'name': attrs.get('name', f"Sector {nid}"),
                'latitude': attrs.get('latitude'),
                'longitude': attrs.get('longitude')
            })

        edges_list = [{'source': s, 'destination': d, 'weight': w} for s, d, w in graph.get_edges()]
        m_route = render_routing_map(
            nodes=nodes_list,
            edges=edges_list,
            shortest_path=path if cost < float('inf') else None,
            source_node=start_node,
            dest_node=end_node
        )
        st_folium(m_route, width=900, height=520)


# ==============================================================================
# PAGE 6: VIVA & COMPLEXITY GUIDE
# ==============================================================================
elif page == "6. Viva & Complexity Guide":
    st.markdown('<div class="main-header">Complexity Analysis & Viva Guide</div>', unsafe_allow_html=True)
    st.caption("Complete theoretical reference, algorithmic runtimes, and viva voce talking points.")

    viva_data = [
        {"Algorithm / Structure": "Hash Table (AreaLookup)", "Time Complexity": "O(1) avg / O(n) worst", "Space": "O(n)", "Role in LANTERN CORPS": "Instant retrieval of area profiles & hotspot records by ID."},
        {"Algorithm / Structure": "Binary Max-Heap", "Time Complexity": "O(log n) insert / O(log n) pop / O(1) peek", "Space": "O(n)", "Role in LANTERN CORPS": "Maintains highest-priority candidate sectors at root for dispatch."},
        {"Algorithm / Structure": "Dijkstra with Min-Heap", "Time Complexity": "O((V + E) log V)", "Space": "O(V)", "Role in LANTERN CORPS": "Computes lowest-cost road patrol route between dispatch and target."},
        {"Algorithm / Structure": "Breadth-First Search (BFS)", "Time Complexity": "O(V + E)", "Space": "O(V)", "Role in LANTERN CORPS": "Level-by-level network exploration and connectivity verification."},
        {"Algorithm / Structure": "Depth-First Search (DFS)", "Time Complexity": "O(V + E)", "Space": "O(V)", "Role in LANTERN CORPS": "Topological depth-first branch exploration and cycle checks."},
        {"Algorithm / Structure": "KD-Tree (BallTree)", "Time Complexity": "O(log n) avg search / O(n log n) build", "Space": "O(n)", "Role in LANTERN CORPS": "k-Nearest Neighbor proximity queries with spherical Haversine metric."},
        {"Algorithm / Structure": "QuadTree", "Time Complexity": "O(log n) avg search / O(n log n) build", "Space": "O(n)", "Role in LANTERN CORPS": "2D recursive quadrant space-partitioning for rectangular window queries."},
        {"Algorithm / Structure": "DBSCAN Clustering", "Time Complexity": "O(n log n) with spatial index / O(n²) worst", "Space": "O(n)", "Role in LANTERN CORPS": "Density-based discovery of spatial clusters while filtering sparse noise."}
    ]
    st.table(pd.DataFrame(viva_data))

    st.markdown("### 🎓 Key Viva Questions & Answers")
    with st.expander("Q1: Why use DBSCAN instead of K-Means for crime hotspots?"):
        st.write("""
        **Answer:**
        1. **Arbitrary shapes:** Crime hotspots follow irregular urban topography (streets, parks), which DBSCAN handles naturally, whereas K-Means assumes spherical/convex clusters.
        2. **Noise resilience:** DBSCAN explicitly isolates outlier/noise incidents (label -1), whereas K-Means forces every outlier into a cluster.
        3. **No fixed K:** We don't need to specify the number of clusters in advance; DBSCAN discovers clusters organically based on density (`eps` and `min_samples`).
        """)

    with st.expander("Q2: Why use a Max-Heap for hotspot prioritization?"):
        st.write(r"""
        **Answer:**
        A Binary Max-Heap guarantees $O(1)$ constant-time access to the highest-priority zone and $O(\log n)$ extraction. When resource reallocation is dynamic, inserting updated hotspot priorities takes $O(\log n)$ rather than $O(n \log n)$ full re-sorting.
        """)

    with st.expander("Q3: How does Dijkstra differ from BFS on road networks?"):
        st.write("""
        **Answer:**
        BFS finds the path with the minimum *number of edges* (hops), which is only optimal if every road segment has identical length. Dijkstra accounts for *weighted edges* (actual road distances, traffic delays, or travel times) to guarantee the true minimum-cost path.
        """)
