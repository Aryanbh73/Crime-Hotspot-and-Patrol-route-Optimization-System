"""Priority scoring mathematics and normalization utilities."""

import math
from typing import List, Dict, Optional, Any
import pandas as pd
from backend.config import PRIORITY_WEIGHTS


def normalize_feature(values: List[float]) -> List[float]:
    """Min-max normalize a list of numerical feature values to the 0-100 range.

    Handles edge cases including empty inputs, single element lists,
    and lists where all elements are identical.

    Args:
        values: List of raw numerical feature values.

    Returns:
        List of normalized float scores bounded within [0.0, 100.0].
    """
    if not values:
        return []

    # Clean non-finite or None values
    clean_vals = [0.0 if v is None or math.isnan(float(v)) else float(v) for v in values]
    min_val = min(clean_vals)
    max_val = max(clean_vals)

    # If all values are identical or only one value exists, assign neutral 100.0
    if max_val == min_val:
        return [100.0 for _ in clean_vals]

    range_span = max_val - min_val
    return [round(((v - min_val) / range_span) * 100.0, 2) for v in clean_vals]


def normalize_severity(severities: List[float]) -> List[float]:
    """Normalize severity ratings from the 1.0 - 5.0 scale to 0.0 - 100.0.

    Ensures that real-world severity ratings (e.g. 3.05 on a 1-5 scale)
    are meaningfully mapped (3.05 -> ~51.25) and never artificially zeroed
    simply because a cluster has the lowest severity within a narrow group.

    Args:
        severities: List of average crime severities on the 1.0 to 5.0 scale.

    Returns:
        List of normalized severity scores in range [0.0, 100.0].
    """
    if not severities:
        return []

    scores: List[float] = []
    for s in severities:
        if s is None or math.isnan(float(s)):
            scores.append(0.0)
            continue
        val = float(s)
        # Domain normalization: 1.0 (minimal infraction) -> 0.0, 5.0 (violent/critical) -> 100.0
        # If val < 1.0, clamp to 0.0; if val > 5.0, clamp to 100.0
        normalized = ((val - 1.0) / 4.0) * 100.0
        normalized = max(0.0, min(100.0, normalized))
        scores.append(round(normalized, 2))
    return scores


def normalize_frequency(frequencies: List[float]) -> List[float]:
    """Normalize incident counts to 0.0 - 100.0 relative to the maximum observed count.

    Areas with the highest crime counts receive 100.0, while other areas
    receive scores proportionally, avoiding punishing lower-count clusters with 0.0.

    Args:
        frequencies: List of incident count numbers.

    Returns:
        List of normalized frequency scores in range [0.0, 100.0].
    """
    if not frequencies:
        return []

    clean_freqs = [0.0 if f is None or math.isnan(float(f)) else float(f) for f in frequencies]
    max_f = max(clean_freqs)
    if max_f <= 0:
        return [0.0 for _ in clean_freqs]

    return [round((f / max_f) * 100.0, 2) for f in clean_freqs]


def normalize_recency(dates: List[Any], min_date_str: Optional[str] = None, max_date_str: Optional[str] = None) -> List[float]:
    """Normalize recency dates to 0.0 - 100.0 based on occurrence timestamps.

    More recent occurrences produce higher scores, giving higher response priority
    to active ongoing crime trends.

    Args:
        dates: List of ISO date strings or datetimes.
        min_date_str: Optional lower bound date string.
        max_date_str: Optional upper bound date string.

    Returns:
        List of normalized recency scores in range [0.0, 100.0].
    """
    if not dates:
        return []

    timestamps: List[float] = []
    for d in dates:
        try:
            ts = pd.to_datetime(d).timestamp()
            timestamps.append(ts)
        except Exception:
            timestamps.append(0.0)

    min_ts = pd.to_datetime(min_date_str).timestamp() if min_date_str else min(timestamps)
    max_ts = pd.to_datetime(max_date_str).timestamp() if max_date_str else max(timestamps)

    if max_ts == min_ts:
        return [100.0 for _ in timestamps]

    span = max_ts - min_ts
    return [round(max(0.0, min(100.0, ((ts - min_ts) / span) * 100.0)), 2) for ts in timestamps]


def classify_priority_level(score: float) -> str:
    """Classify a 0-100 priority score into operational tiers.

    Tiers:
    - Critical: >= 70.0
    - High:     >= 50.0
    - Medium:   >= 30.0
    - Low:      <  30.0

    Args:
        score: Numerical priority score.

    Returns:
        String priority label ('Critical', 'High', 'Medium', 'Low').
    """
    s = float(score) if score is not None and not math.isnan(float(score)) else 0.0
    if s >= 70.0:
        return "Critical"
    if s >= 50.0:
        return "High"
    if s >= 30.0:
        return "Medium"
    return "Low"


def calculate_priority(
    frequency_score: float,
    severity_score: float,
    recency_score: float,
    weights: Optional[Dict[str, float]] = None
) -> float:
    """Compute overall priority score using a weighted linear combination.

    Applies the formula:
    Priority = (w_freq * freq) + (w_sev * sev) + (w_rec * rec)

    Default weights:
    - frequency: 40% (0.40)
    - severity: 40% (0.40)
    - recency: 20% (0.20)

    If custom weights are provided, their values are normalized so that their
    sum equals 1.0.

    Args:
        frequency_score: Normalized frequency component (0-100).
        severity_score: Normalized severity component (0-100).
        recency_score: Normalized recency component (0-100).
        weights: Optional dictionary specifying weights for 'frequency',
                 'severity', and 'recency'.

    Returns:
        Aggregated priority score as a float rounded to 2 decimal places (0.0 to 100.0).
    """
    active_weights = dict(PRIORITY_WEIGHTS)
    if weights is not None:
        active_weights.update(weights)

    w_freq = float(active_weights.get('frequency', 0.40))
    w_sev = float(active_weights.get('severity', 0.40))
    w_rec = float(active_weights.get('recency', 0.20))

    total_weight = w_freq + w_sev + w_rec
    if total_weight > 0:
        w_freq /= total_weight
        w_sev /= total_weight
        w_rec /= total_weight
    else:
        w_freq, w_sev, w_rec = 0.40, 0.40, 0.20

    # Ensure inputs are valid floats
    f_sc = float(frequency_score) if frequency_score is not None and not math.isnan(float(frequency_score)) else 0.0
    s_sc = float(severity_score) if severity_score is not None and not math.isnan(float(severity_score)) else 0.0
    r_sc = float(recency_score) if recency_score is not None and not math.isnan(float(recency_score)) else 0.0

    score = (w_freq * f_sc) + (w_sev * s_sc) + (w_rec * r_sc)
    return round(max(0.0, min(100.0, score)), 2)
