"""DBSCAN-based geospatial clustering for incident hotspot detection."""

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN


def detect_hotspots(
    df: pd.DataFrame,
    radius_km: float = 1.0,
    min_samples: int = 3
) -> pd.DataFrame:
    """Detect incident hotspots using DBSCAN with haversine distance.

    Coordinates (latitude, longitude) are converted to radians for accurate
    spherical distance calculations. The epsilon parameter is scaled using Earth's
    mean radius (~6,371 km).

    Args:
        df: Incident DataFrame containing 'latitude' and 'longitude' columns.
        radius_km: Cluster neighborhood radius in kilometers (default: 1.0).
        min_samples: Minimum number of incident points required to form a core cluster.

    Returns:
        Copy of the input DataFrame with an added 'cluster' column.
        Clustered points have non-negative integers (0, 1, ...), while noise is -1.
    """
    if df is None or df.empty:
        result = pd.DataFrame(columns=list(df.columns) + ['cluster'] if df is not None else ['cluster'])
        return result

    result_df = df.copy()

    if len(result_df) < min_samples:
        result_df['cluster'] = -1
        return result_df

    # Extract coordinates in radians: lat, lon order is standard for haversine metric
    coords_rad = np.radians(result_df[['latitude', 'longitude']].values)

    # Earth radius in kilometers
    earth_radius_km = 6371.0
    eps = radius_km / earth_radius_km

    # Run DBSCAN
    db = DBSCAN(
        eps=eps,
        min_samples=min_samples,
        metric='haversine',
        algorithm='ball_tree'
    )
    result_df['cluster'] = db.fit_predict(coords_rad)

    return result_df
