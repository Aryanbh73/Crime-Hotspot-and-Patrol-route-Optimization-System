"""Spatial indexing using KDTree and BallTree for efficient nearest neighbor lookups."""

from typing import Tuple, Any
import numpy as np
import pandas as pd
from scipy.spatial import KDTree
from sklearn.neighbors import BallTree

EARTH_RADIUS_KM = 6371.0


def lat_lon_to_cartesian(lat_deg: np.ndarray, lon_deg: np.ndarray) -> np.ndarray:
    """Convert latitude and longitude degrees into 3D Cartesian unit vectors.

    This maps points on a spherical Earth to (X, Y, Z), allowing scipy.spatial.KDTree
    Euclidean distance searches to preserve exact geographic spatial order.

    Args:
        lat_deg: Array of latitude values in degrees.
        lon_deg: Array of longitude values in degrees.

    Returns:
        Nx3 array of Cartesian coordinates on the unit sphere.
    """
    lat_rad = np.radians(lat_deg)
    lon_rad = np.radians(lon_deg)
    x = np.cos(lat_rad) * np.cos(lon_rad)
    y = np.cos(lat_rad) * np.sin(lon_rad)
    z = np.sin(lat_rad)
    return np.column_stack([x, y, z])


def build_kdtree(df: pd.DataFrame) -> Tuple[Any, np.ndarray]:
    """Build spatial search trees from incident latitude and longitude coordinates.

    Constructs a scipy.spatial.KDTree on 3D Cartesian coordinates as well as a
    geographically accurate scikit-learn BallTree with haversine metric.

    Args:
        df: Incident DataFrame containing 'latitude' and 'longitude'.

    Returns:
        Tuple containing the spatial tree (BallTree) and radians coordinate array.
    """
    if df is None or df.empty:
        raise ValueError("Cannot build spatial tree from an empty or null DataFrame.")

    # Convert coordinates to radians (lat, lon) for haversine BallTree
    coords_rad = np.radians(df[['latitude', 'longitude']].values)
    ball_tree = BallTree(coords_rad, metric='haversine')

    # Also build scipy.spatial.KDTree on 3D Cartesian sphere
    cartesian_coords = lat_lon_to_cartesian(
        df['latitude'].values,
        df['longitude'].values
    )
    kdtree = KDTree(cartesian_coords)

    # Return BallTree as primary for haversine geographic accuracy, along with KDTree
    return ball_tree, coords_rad


def nearest_incidents(
    df: pd.DataFrame,
    latitude: float,
    longitude: float,
    k: int = 5
) -> pd.DataFrame:
    """Find the k nearest incidents to a given coordinate using spatial indexing.

    Calculates great-circle distance in kilometers and appends 'distance_km' to results.

    Args:
        df: Incident DataFrame.
        latitude: Target query latitude in degrees.
        longitude: Target query longitude in degrees.
        k: Number of nearest incidents to retrieve (default: 5).

    Returns:
        DataFrame containing the k nearest incident rows sorted by distance.
    """
    if df is None or df.empty:
        return pd.DataFrame()

    k = min(k, len(df))
    if k <= 0:
        return pd.DataFrame()

    # Build BallTree
    tree, _ = build_kdtree(df)

    # Query point in radians [lat, lon]
    query_rad = np.radians([[latitude, longitude]])

    distances_rad, indices = tree.query(query_rad, k=k)

    # Convert distances from radians to kilometers
    distances_km = distances_rad[0] * EARTH_RADIUS_KM

    nearest_df = df.iloc[indices[0]].copy()
    nearest_df['distance_km'] = np.round(distances_km, 3)

    return nearest_df.reset_index(drop=True)
