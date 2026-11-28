"""Tests for spatial indexing, DBSCAN clustering, and QuadTree."""

import pytest
import pandas as pd
from backend.spatial.dbscan_hotspots import detect_hotspots
from backend.spatial.kdtree import build_kdtree, nearest_incidents
from backend.spatial.quadtree import Point, Boundary, QuadTree
from backend.spatial.hotspot_summary import summarize_hotspots
from backend.data_processing.data_loader import load_incidents


def test_dbscan_hotspots():
    """Verify DBSCAN groups incidents into clusters and flags noise."""
    df = load_incidents()
    clustered = detect_hotspots(df, radius_km=1.0, min_samples=3)

    assert 'cluster' in clustered.columns
    clusters = clustered['cluster'].unique()
    # At least 4-5 clusters should be discovered
    valid_clusters = [c for c in clusters if c >= 0]
    assert len(valid_clusters) >= 4
    # Noise points should be present
    assert -1 in clusters


def test_hotspot_summary():
    """Verify hotspot summarization computes centroids and aggregations."""
    df = load_incidents()
    clustered = detect_hotspots(df, radius_km=1.0, min_samples=3)
    summaries = summarize_hotspots(clustered)

    assert len(summaries) >= 4
    for s in summaries:
        assert s['cluster_id'] >= 0
        assert s['incident_count'] >= 3
        assert 28.0 <= s['center_lat'] <= 29.0
        assert 77.0 <= s['center_lon'] <= 78.0
        assert 1.0 <= s['avg_severity'] <= 5.0
        assert len(s['incident_types']) > 0


def test_kdtree_nearest_incidents():
    """Verify nearest neighbor search returns closest incidents with distance_km."""
    df = load_incidents()
    nearest = nearest_incidents(df, latitude=28.525, longitude=77.125, k=5)

    assert len(nearest) == 5
    assert 'distance_km' in nearest.columns
    # Ensure sorted by ascending distance
    distances = nearest['distance_km'].tolist()
    assert distances == sorted(distances)


def test_quadtree_operations():
    """Verify QuadTree insertion, subdivision, and range queries."""
    boundary = Boundary(cx=0.0, cy=0.0, half_width=10.0, half_height=10.0)
    qt = QuadTree(boundary=boundary, capacity=2)

    p1 = Point(1.0, 1.0, {'id': 'P1'})
    p2 = Point(2.0, 2.0, {'id': 'P2'})
    p3 = Point(3.0, 3.0, {'id': 'P3'})
    p4 = Point(-5.0, -5.0, {'id': 'P4'})
    p_outside = Point(100.0, 100.0, {'id': 'Outside'})

    assert qt.insert(p1) is True
    assert qt.insert(p2) is True
    assert qt.insert(p3) is True  # Triggers subdivision
    assert qt.insert(p4) is True
    assert qt.insert(p_outside) is False

    assert len(qt) == 4

    # Query range containing P1, P2, P3
    query_box = Boundary(cx=2.0, cy=2.0, half_width=2.5, half_height=2.5)
    results = qt.query(query_box)
    result_ids = [p.data['id'] for p in results]

    assert 'P1' in result_ids
    assert 'P2' in result_ids
    assert 'P3' in result_ids
    assert 'P4' not in result_ids


import unittest

class TestSpatialModule(unittest.TestCase):
    """Unittest test suite runner for member 2 spatial algorithms."""
    def test_dbscan_hotspots(self):
        test_dbscan_hotspots()

    def test_hotspot_summary(self):
        test_hotspot_summary()

    def test_kdtree_nearest_incidents(self):
        test_kdtree_nearest_incidents()

    def test_quadtree_operations(self):
        test_quadtree_operations()


if __name__ == '__main__':
    unittest.main()
