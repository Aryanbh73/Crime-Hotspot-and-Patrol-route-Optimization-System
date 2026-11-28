"""Service orchestrating spatial DBSCAN clustering and hotspot retrieval."""

from typing import List, Dict, Any, Optional
import pandas as pd
from backend.config import DEFAULT_DBSCAN_RADIUS_KM, DEFAULT_DBSCAN_MIN_SAMPLES
from backend.data_processing.data_loader import load_incidents
from backend.spatial.dbscan_hotspots import detect_hotspots
from backend.spatial.hotspot_summary import summarize_hotspots

# In-memory module-level cache for hotspot analysis results
_cached_hotspots: List[Dict[str, Any]] = []
_cached_noise_count: int = 0
_cached_clustered_df: Optional[pd.DataFrame] = None


def detect_and_summarize(
    eps_km: float = DEFAULT_DBSCAN_RADIUS_KM,
    min_samples: int = DEFAULT_DBSCAN_MIN_SAMPLES
) -> Dict[str, Any]:
    """Execute DBSCAN clustering over incident data and update hotspot cache.

    Args:
        eps_km: Radius neighborhood in kilometers.
        min_samples: Minimum number of incident samples required to form a cluster.

    Returns:
        Dictionary containing:
        - hotspots: List of hotspot summary dictionaries
        - total_clusters: Count of dense clusters detected
        - noise_points: Count of isolated incidents classified as noise
    """
    global _cached_hotspots, _cached_noise_count, _cached_clustered_df

    df = load_incidents()
    if df.empty:
        _cached_hotspots = []
        _cached_noise_count = 0
        _cached_clustered_df = pd.DataFrame()
        return {
            'hotspots': [],
            'total_clusters': 0,
            'noise_points': 0
        }

    clustered_df = detect_hotspots(df, radius_km=eps_km, min_samples=min_samples)
    _cached_clustered_df = clustered_df

    noise_count = int((clustered_df['cluster'] == -1).sum()) if 'cluster' in clustered_df.columns else 0
    summaries = summarize_hotspots(clustered_df)

    _cached_hotspots = summaries
    _cached_noise_count = noise_count

    return {
        'hotspots': summaries,
        'total_clusters': len(summaries),
        'noise_points': noise_count
    }


def get_hotspots() -> List[Dict[str, Any]]:
    """Retrieve all previously detected hotspots from cache, auto-computing if empty.

    Returns:
        List of hotspot summary dictionaries.
    """
    global _cached_hotspots
    if not _cached_hotspots:
        detect_and_summarize()
    return list(_cached_hotspots)


def get_hotspot_by_id(hotspot_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve details for a specific hotspot by its cluster ID.

    Args:
        hotspot_id: Integer cluster identifier.

    Returns:
        Hotspot summary dictionary if found, or None.
    """
    hotspots = get_hotspots()
    for h in hotspots:
        if h.get('cluster_id') == hotspot_id:
            return dict(h)
    return None
