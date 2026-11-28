"""
LANTERN CORPS — Folium Map Rendering Utilities
Generates interactive Leaflet/Folium maps for incident clusters,
hotspot centroids, road network topologies, and Dijkstra patrol routes.
"""

from typing import List, Dict, Any, Optional, Tuple
import folium
from folium import plugins

# Default map center (Delhi NCR benchmark grid)
DEFAULT_CENTER = (28.6139, 77.2090)
DEFAULT_ZOOM = 12

CLUSTER_PALETTE = [
    '#ef4444',  # Red
    '#3b82f6',  # Blue
    '#10b981',  # Green
    '#f59e0b',  # Amber
    '#8b5cf6',  # Violet
    '#ec4899',  # Pink
    '#14b8a6',  # Teal
    '#f97316',  # Orange
    '#06b6d4',  # Cyan
    '#84cc16'   # Lime
]


def create_base_map(
    center: Tuple[float, float] = DEFAULT_CENTER,
    zoom: int = DEFAULT_ZOOM
) -> folium.Map:
    """Create an interactive Folium base map with keyless free tiles.

    Args:
        center: (latitude, longitude) center point.
        zoom: Initial zoom level.

    Returns:
        Configured folium.Map instance.
    """
    m = folium.Map(
        location=center,
        zoom_start=zoom,
        tiles=None,
        control_scale=True
    )
    # Default to Esri World Dark Gray Base (free, clean, zero watermark)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        attr="&copy; Esri &mdash; Esri, DeLorme, NAVTEQ",
        name="Dark Canvas",
        control=True
    ).add_to(m)

    # Also add standard OpenStreetMap layer
    folium.TileLayer(
        tiles="OpenStreetMap",
        attr="&copy; OpenStreetMap contributors",
        name="OpenStreetMap",
        control=True
    ).add_to(m)

    folium.LayerControl().add_to(m)
    return m


def render_cluster_map(
    clustered_df,
    hotspots: Optional[List[Dict[str, Any]]] = None,
    show_noise: bool = True
) -> folium.Map:
    """Render an interactive map displaying DBSCAN incident clusters and centroids.

    Args:
        clustered_df: DataFrame containing latitude, longitude, and cluster columns.
        hotspots: List of hotspot summary dictionaries.
        show_noise: Whether to render noise points (cluster -1).

    Returns:
        folium.Map populated with cluster markers and centroid circles.
    """
    if clustered_df is not None and not clustered_df.empty:
        center_lat = float(clustered_df['latitude'].mean())
        center_lon = float(clustered_df['longitude'].mean())
    else:
        center_lat, center_lon = DEFAULT_CENTER

    m = create_base_map(center=(center_lat, center_lon), zoom=12)

    # Add incidents
    if clustered_df is not None and not clustered_df.empty:
        for _, row in clustered_df.iterrows():
            cid = int(row.get('cluster', -1))
            lat = float(row['latitude'])
            lon = float(row['longitude'])
            inc_id = row.get('incident_id', 'INC')
            inc_type = row.get('incident_type', 'Unknown')
            sev = row.get('severity', 1)
            area = row.get('area', 'Unknown')

            if cid == -1:
                if show_noise:
                    folium.CircleMarker(
                        location=[lat, lon],
                        radius=4,
                        color='#64748b',
                        fill=True,
                        fill_color='#64748b',
                        fill_opacity=0.45,
                        popup=folium.Popup(
                            f"<b>Noise Point:</b> {inc_id}<br><b>Area:</b> {area}<br><b>Type:</b> {inc_type}<br><b>Severity:</b> {sev}",
                            max_width=250
                        )
                    ).add_to(m)
            else:
                color = CLUSTER_PALETTE[cid % len(CLUSTER_PALETTE)]
                folium.CircleMarker(
                    location=[lat, lon],
                    radius=5,
                    color=color,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.75,
                    popup=folium.Popup(
                        f"<b>Cluster #{cid}:</b> {area}<br><b>ID:</b> {inc_id}<br><b>Type:</b> {inc_type}<br><b>Severity:</b> {sev}",
                        max_width=250
                    )
                ).add_to(m)

    # Add Hotspot Centroids with large radar rings
    if hotspots:
        for h in hotspots:
            cid = h['cluster_id']
            c_lat = h['center_lat']
            c_lon = h['center_lon']
            area = h.get('area', f'Sector {cid}')
            count = h.get('incident_count', 0)
            avg_sev = h.get('avg_severity', 0.0)
            color = CLUSTER_PALETTE[cid % len(CLUSTER_PALETTE)]

            # Outer hotspot radius ring (0.8 km)
            folium.Circle(
                location=[c_lat, c_lon],
                radius=800,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.15,
                weight=2,
                popup=folium.Popup(
                    f"<b>HOTSPOT #{cid}: {area}</b><br>Incidents: {count}<br>Avg Severity: {avg_sev}<br>Lat/Lon: ({c_lat}, {c_lon})",
                    max_width=280
                )
            ).add_to(m)

            # Center target pin
            folium.Marker(
                location=[c_lat, c_lon],
                icon=folium.Icon(color='red' if cid == 0 else 'blue', icon='bullseye', prefix='fa'),
                tooltip=f"Hotspot Cluster {cid}: {area}"
            ).add_to(m)

    return m


def render_routing_map(
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
    shortest_path: Optional[List[str]] = None,
    source_node: Optional[str] = None,
    dest_node: Optional[str] = None
) -> folium.Map:
    """Render road network vertices, road segments, and highlighted Dijkstra path.

    Args:
        nodes: List of node dictionaries with id, name, latitude, longitude.
        edges: List of edge dictionaries with source, destination, weight.
        shortest_path: Ordered list of node IDs along shortest path.
        source_node: Origin node ID.
        dest_node: Destination node ID.

    Returns:
        folium.Map instance with road network and active route.
    """
    node_coords = {}
    valid_lats, valid_lons = [], []

    for n in nodes:
        nid = str(n.get('id') or n.get('node_id'))
        lat = n.get('latitude')
        lon = n.get('longitude')
        if lat is not None and lon is not None:
            node_coords[nid] = (float(lat), float(lon), n.get('name', f"Node {nid}"))
            valid_lats.append(float(lat))
            valid_lons.append(float(lon))

    center = (
        sum(valid_lats) / len(valid_lats) if valid_lats else DEFAULT_CENTER[0],
        sum(valid_lons) / len(valid_lons) if valid_lons else DEFAULT_CENTER[1]
    )
    m = create_base_map(center=center, zoom=12)

    # Render base road network edges
    for e in edges:
        u = str(e.get('source'))
        v = str(e.get('destination'))
        w = e.get('weight', 1.0)
        if u in node_coords and v in node_coords:
            u_pt = [node_coords[u][0], node_coords[u][1]]
            v_pt = [node_coords[v][0], node_coords[v][1]]
            folium.PolyLine(
                locations=[u_pt, v_pt],
                color="#475569",
                weight=2,
                opacity=0.6,
                tooltip=f"Road {u} <-> {v} (Cost: {w})"
            ).add_to(m)

    # Render Highlighted Shortest Path
    if shortest_path and len(shortest_path) > 1:
        path_points = []
        for nid in shortest_path:
            s_nid = str(nid)
            if s_nid in node_coords:
                path_points.append([node_coords[s_nid][0], node_coords[s_nid][1]])

        if len(path_points) > 1:
            # Route line with glowing teal
            folium.PolyLine(
                locations=path_points,
                color="#14b8a6",
                weight=6,
                opacity=0.95,
                tooltip="Optimal Patrol Route (Dijkstra)"
            ).add_to(m)

    # Render node markers
    path_set = set(str(p) for p in (shortest_path or []))
    for nid, (lat, lon, name) in node_coords.items():
        is_src = str(source_node) == nid
        is_dst = str(dest_node) == nid
        is_path = nid in path_set

        if is_src:
            color = '#10b981'
            radius = 10
            popup_badge = "ORIGIN DISPATCH"
        elif is_dst:
            color = '#ef4444'
            radius = 10
            popup_badge = "TARGET DESTINATION"
        elif is_path:
            color = '#14b8a6'
            radius = 7
            popup_badge = "WAYPOINT"
        else:
            color = '#3b82f6'
            radius = 5
            popup_badge = "ROAD JUNCTION"

        folium.CircleMarker(
            location=[lat, lon],
            radius=radius,
            color='#ffffff' if (is_src or is_dst) else color,
            weight=2 if (is_src or is_dst) else 1,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=folium.Popup(
                f"<b>Node [{nid}]: {name}</b><br>Role: {popup_badge}<br>Coords: ({lat:.4f}, {lon:.4f})",
                max_width=250
            ),
            tooltip=f"Node {nid}: {name}"
        ).add_to(m)

    return m


def render_spatial_query_map(
    clean_df,
    query_point: Tuple[float, float],
    nearest_df=None,
    query_box: Optional[Tuple[float, float, float, float]] = None,
    box_points=None
) -> folium.Map:
    """Render KD-Tree nearest neighbor and QuadTree bounding box search overlays.

    Args:
        clean_df: Cleaned incidents DataFrame.
        query_point: (latitude, longitude) center of nearest neighbor search.
        nearest_df: DataFrame of k nearest incidents.
        query_box: (min_lon, min_lat, max_lon, max_lat) bounding box.
        box_points: List of Point objects inside the box.

    Returns:
        folium.Map instance.
    """
    m = create_base_map(center=query_point, zoom=12)

    # Add all incident points
    if clean_df is not None:
        for _, row in clean_df.iterrows():
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=3,
                color="#64748b",
                fill=True,
                fill_color="#64748b",
                fill_opacity=0.35
            ).add_to(m)

    # Add KD-Tree query point
    folium.Marker(
        location=[query_point[0], query_point[1]],
        icon=folium.Icon(color='purple', icon='crosshairs', prefix='fa'),
        popup=f"<b>Query Center:</b> ({query_point[0]:.4f}, {query_point[1]:.4f})",
        tooltip="Spatial Search Center"
    ).add_to(m)

    # Highlight nearest neighbors
    if nearest_df is not None and not nearest_df.empty:
        for _, row in nearest_df.iterrows():
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=7,
                color="#10b981",
                fill=True,
                fill_color="#10b981",
                fill_opacity=0.85,
                popup=f"<b>k-NN Match:</b> {row['incident_id']}<br>Dist: {row.get('distance_km', 'N/A')} km"
            ).add_to(m)

            # Draw connecting line
            folium.PolyLine(
                locations=[
                    [query_point[0], query_point[1]],
                    [row['latitude'], row['longitude']]
                ],
                color="#10b981",
                weight=2,
                dash_array="5, 5"
            ).add_to(m)

    # Add QuadTree bounding box if provided
    if query_box:
        min_lon, min_lat, max_lon, max_lat = query_box
        folium.Rectangle(
            bounds=[[min_lat, min_lon], [max_lat, max_lon]],
            color="#f59e0b",
            weight=2,
            fill=True,
            fill_color="#f59e0b",
            fill_opacity=0.15,
            popup="QuadTree Window Query Bounding Box"
        ).add_to(m)

    # Highlight points inside box
    if box_points:
        for pt in box_points:
            folium.CircleMarker(
                location=[pt.y, pt.x],
                radius=6,
                color="#f59e0b",
                fill=True,
                fill_color="#f59e0b",
                fill_opacity=0.9,
                popup=f"<b>Inside QuadTree Box:</b> ({pt.y:.4f}, {pt.x:.4f})"
            ).add_to(m)

    return m
