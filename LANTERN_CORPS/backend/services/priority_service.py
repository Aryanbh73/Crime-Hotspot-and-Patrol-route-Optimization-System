"""Service calculating multi-criteria priority rankings using MaxHeap and AreaLookup."""

from typing import List, Dict, Any, Optional
import pandas as pd
from backend.config import PRIORITY_WEIGHTS
from backend.priority.priority_score import (
    normalize_feature,
    normalize_severity,
    normalize_frequency,
    normalize_recency,
    calculate_priority,
    classify_priority_level
)
from backend.priority.max_heap import MaxHeap
from backend.priority.area_hash import AreaLookup
from backend.services.hotspot_service import get_hotspots

# In-memory storage for ranked priorities and O(1) hash lookup
_cached_ranked: List[Dict[str, Any]] = []
_area_lookup: AreaLookup = AreaLookup()
_last_weights: Dict[str, float] = dict(PRIORITY_WEIGHTS)


def calculate_priorities(weights: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """Calculate multi-criteria priority scores for all detected hotspots.

    Normalizes frequency, severity (domain 1-5), and recency components,
    computes overall priority via weighted sum, ranks results with a MaxHeap,
    and stores records in an AreaLookup hash table for O(1) random access.

    Args:
        weights: Optional dictionary overriding default weights for
                 'frequency', 'severity', and 'recency'.

    Returns:
        Dictionary containing:
        - ranked_hotspots: List of prioritized hotspot dictionaries with rank.
        - weights_used: Active weights applied during calculation.
    """
    global _cached_ranked, _area_lookup, _last_weights

    active_weights = dict(PRIORITY_WEIGHTS)
    if weights:
        active_weights.update({k: float(v) for k, v in weights.items() if v is not None})
    _last_weights = active_weights

    hotspots = get_hotspots()
    if not hotspots:
        _cached_ranked = []
        _area_lookup = AreaLookup()
        return {
            'ranked_hotspots': [],
            'weights_used': active_weights
        }

    # Extract raw feature arrays
    raw_frequencies = [float(h.get('incident_count', 0)) for h in hotspots]
    raw_severities = [float(h.get('avg_severity', 1.0)) for h in hotspots]
    raw_dates = [str(h.get('latest_date', '')) for h in hotspots]

    # Meaningful normalization to 0-100 range:
    # 1. Frequency: Proportional to peak incident hotspot
    freq_scores = normalize_frequency(raw_frequencies)
    # 2. Severity: Domain scaled across 1.0 - 5.0 (avg 3.05 -> ~51.25, never 0.0)
    sev_scores = normalize_severity(raw_severities)
    # 3. Recency: Scaled based on incident date timestamps
    rec_scores = normalize_recency(raw_dates)

    # Instantiate MaxHeap for priority ranking
    max_heap = MaxHeap()
    area_lookup = AreaLookup()

    for idx, h in enumerate(hotspots):
        p_score = calculate_priority(
            frequency_score=freq_scores[idx],
            severity_score=sev_scores[idx],
            recency_score=rec_scores[idx],
            weights=active_weights
        )

        priority_tier = classify_priority_level(p_score)

        item = {
            'cluster_id': h.get('cluster_id', idx),
            'area': h.get('area', f"Hotspot #{idx}"),
            'city': h.get('city', 'Delhi NCR'),
            'incident_count': h.get('incident_count', 0),
            'center_lat': h.get('center_lat', 28.6139),
            'center_lon': h.get('center_lon', 77.2090),
            'avg_severity': h.get('avg_severity', 3.0),
            'latest_date': h.get('latest_date', ''),
            'most_common_crime': h.get('most_common_crime', 'Theft'),
            'incident_types': h.get('incident_types', []),
            'density': h.get('density', 0.0),
            'radius_km': h.get('radius_km', 1.0),
            'frequency_score': freq_scores[idx],
            'severity_score': sev_scores[idx],
            'recency_score': rec_scores[idx],
            'priority_score': p_score,
            'priority_level': priority_tier
        }
        max_heap.insert(p_score, item)

    # Retrieve all sorted items from the max-heap (highest priority first)
    sorted_tuples = max_heap.get_all_sorted()
    ranked_list: List[Dict[str, Any]] = []

    for rank, (score, item) in enumerate(sorted_tuples, start=1):
        item_copy = dict(item)
        item_copy['rank'] = rank
        ranked_list.append(item_copy)

        # Store in hash table by cluster_id and area name for O(1) query
        area_lookup.add(str(item_copy['cluster_id']), item_copy)
        area_lookup.add(item_copy['area'], item_copy)

    _cached_ranked = ranked_list
    _area_lookup = area_lookup

    return {
        'ranked_hotspots': ranked_list,
        'weights_used': active_weights
    }


def get_ranked_priorities() -> List[Dict[str, Any]]:
    """Return current ranked priorities, calculating with default weights if needed.

    Returns:
        List of ranked hotspot dictionaries.
    """
    global _cached_ranked
    if not _cached_ranked:
        calculate_priorities()
    return list(_cached_ranked)


def get_area_lookup() -> AreaLookup:
    """Return the underlying AreaLookup hash table instance.

    Returns:
        AreaLookup instance.
    """
    global _area_lookup, _cached_ranked
    if not _cached_ranked:
        calculate_priorities()
    return _area_lookup
