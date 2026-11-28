"""Summarization of DBSCAN clustered incidents into hotspot profiles."""

import math
from typing import List, Dict, Any
import numpy as np
import pandas as pd


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate haversine distance in kilometers between two GPS points."""
    earth_radius_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2.0) ** 2 +
        math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return earth_radius_km * c


def summarize_hotspots(clustered_df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Aggregate clustered incident records into structured hotspot summaries.

    Groups records by cluster ID (ignoring noise cluster -1) and computes
    spatial centroids, average severity, latest date, incident type frequencies,
    most common crime, crime category distribution, density, radius, and primary area.

    Args:
        clustered_df: DataFrame containing incident columns and a 'cluster' column.

    Returns:
        List of dictionaries containing comprehensive hotspot statistics:
        - cluster_id (int)
        - incident_count (int)
        - center_lat (float)
        - center_lon (float)
        - avg_severity (float)
        - latest_date (str)
        - incident_types (list of str)
        - area (str)
        - city (str)
        - most_common_crime (str)
        - crime_category_distribution (dict)
        - density (float)
        - radius_km (float)
        - priority_level (str)
    """
    if clustered_df is None or clustered_df.empty or 'cluster' not in clustered_df.columns:
        return []

    # Exclude noise points (-1)
    valid_clusters = clustered_df[clustered_df['cluster'] >= 0]
    if valid_clusters.empty:
        return []

    summaries: List[Dict[str, Any]] = []

    for cluster_id, group in valid_clusters.groupby('cluster'):
        # Primary locality name by mode
        area_modes = group['area'].mode()
        primary_area = str(area_modes.iloc[0]) if not area_modes.empty else "Delhi NCR"

        # City / District
        city_name = "Delhi NCR"
        if 'city' in group.columns:
            city_modes = group['city'].mode()
            if not city_modes.empty and pd.notnull(city_modes.iloc[0]):
                city_name = str(city_modes.iloc[0])

        # Unique incident types and frequency distribution
        type_counts = group['incident_type'].dropna().value_counts().to_dict()
        types = sorted(type_counts.keys())
        most_common_crime = max(type_counts, key=type_counts.get) if type_counts else "Unknown"

        # Dates
        latest_date = str(group['date'].max()) if 'date' in group.columns else ""

        # Centroid
        center_lat = round(float(group['latitude'].mean()), 4)
        center_lon = round(float(group['longitude'].mean()), 4)

        # Average severity
        avg_sev = round(float(group['severity'].mean()), 2)
        count = int(len(group))

        # Radius and density calculation
        # Compute distances from centroid to all points in cluster
        lats = group['latitude'].values
        lons = group['longitude'].values
        dists = [haversine_distance(center_lat, center_lon, lt, ln) for lt, ln in zip(lats, lons)]
        radius_km = round(max(0.2, max(dists)), 2) if dists else 1.0

        # Cluster area in km² (pi * r^2)
        surface_area = math.pi * (radius_km ** 2)
        density = round(count / surface_area, 2) if surface_area > 0 else float(count)

        # Operational priority level classification
        if count >= 800 or (count >= 200 and avg_sev >= 3.1):
            priority_level = "Critical"
        elif count >= 300 or (count >= 100 and avg_sev >= 3.0):
            priority_level = "High"
        elif count >= 50 or avg_sev >= 3.0:
            priority_level = "Medium"
        else:
            priority_level = "Low"

        summary = {
            'cluster_id': int(cluster_id),
            'incident_count': count,
            'center_lat': center_lat,
            'center_lon': center_lon,
            'avg_severity': avg_sev,
            'latest_date': latest_date,
            'incident_types': types,
            'area': primary_area,
            'city': city_name,
            'most_common_crime': most_common_crime,
            'crime_category_distribution': type_counts,
            'density': density,
            'radius_km': radius_km,
            'priority_level': priority_level
        }
        summaries.append(summary)

    # Sort consistently by cluster_id
    summaries.sort(key=lambda x: x['cluster_id'])
    return summaries
