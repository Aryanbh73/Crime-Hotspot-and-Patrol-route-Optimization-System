"""Tests for priority scoring, MaxHeap, and AreaLookup."""

import pytest
from backend.priority.priority_score import (
    normalize_feature,
    normalize_severity,
    normalize_frequency,
    normalize_recency,
    classify_priority_level,
    calculate_priority
)
from backend.priority.max_heap import MaxHeap
from backend.priority.area_hash import AreaLookup


def test_normalize_feature():
    """Verify feature normalization correctly scales to 0-100 range."""
    assert normalize_feature([]) == []
    assert normalize_feature([5.0]) == [100.0]
    assert normalize_feature([10.0, 10.0, 10.0]) == [100.0, 100.0, 100.0]

    norm = normalize_feature([0.0, 50.0, 100.0])
    assert norm == [0.0, 50.0, 100.0]


def test_normalize_severity():
    """Verify severity normalization on 1-5 domain never zeroed artificially."""
    assert normalize_severity([]) == []
    # 1.0 is minimal baseline (0.0), 5.0 is critical (100.0), 3.0 is mid (50.0)
    sevs = [1.0, 3.0, 5.0]
    norm = normalize_severity(sevs)
    assert norm == [0.0, 50.0, 100.0]

    # Real-world NCR cluster severity around 3.05 -> ~51.25, NOT 0.000
    norm_ncr = normalize_severity([3.05])
    assert norm_ncr[0] == 51.25


def test_normalize_frequency():
    """Verify frequency normalization scales relative to peak count."""
    assert normalize_frequency([]) == []
    assert normalize_frequency([0.0]) == [0.0]
    counts = [500.0, 1000.0, 2000.0]
    norm = normalize_frequency(counts)
    assert norm == [25.0, 50.0, 100.0]


def test_classify_priority_level():
    """Verify priority level categorization into operational tiers."""
    assert classify_priority_level(85.0) == "Critical"
    assert classify_priority_level(70.0) == "Critical"
    assert classify_priority_level(60.0) == "High"
    assert classify_priority_level(50.0) == "High"
    assert classify_priority_level(40.0) == "Medium"
    assert classify_priority_level(30.0) == "Medium"
    assert classify_priority_level(20.0) == "Low"


def test_calculate_priority():
    """Verify weighted linear formula computation."""
    score = calculate_priority(
        frequency_score=100.0,
        severity_score=50.0,
        recency_score=0.0,
        weights={'frequency': 0.5, 'severity': 0.3, 'recency': 0.2}
    )
    # (0.5 * 100) + (0.3 * 50) + (0.2 * 0) = 50 + 15 + 0 = 65.0
    assert score == 65.0


def test_max_heap():
    """Verify MaxHeap maintains descending priority ordering."""
    heap = MaxHeap()
    assert heap.is_empty() is True
    assert heap.size() == 0

    heap.insert(30.0, {'name': 'low'})
    heap.insert(90.0, {'name': 'high'})
    heap.insert(60.0, {'name': 'mid'})

    assert heap.size() == 3
    assert heap.is_empty() is False

    peek_p, peek_item = heap.peek()
    assert peek_p == 90.0
    assert peek_item['name'] == 'high'

    sorted_list = heap.get_all_sorted()
    priorities = [p for p, _ in sorted_list]
    assert priorities == [90.0, 60.0, 30.0]

    pop_p, pop_item = heap.pop_max()
    assert pop_p == 90.0
    assert heap.size() == 2


def test_area_lookup():
    """Verify AreaLookup hash table operations."""
    lookup = AreaLookup()
    lookup.add('sector_1', {'patrols': 4})
    assert lookup.contains('sector_1') is True
    assert lookup.contains('nonexistent') is False

    details = lookup.get('sector_1')
    assert details['patrols'] == 4

    assert lookup.size() == 1
    assert lookup.remove('sector_1') is True
    assert lookup.contains('sector_1') is False
    assert lookup.size() == 0


import unittest

class TestPriorityModule(unittest.TestCase):
    """Unittest test suite runner for member 3 priority engine."""
    def test_normalize_feature(self):
        test_normalize_feature()

    def test_normalize_severity(self):
        test_normalize_severity()

    def test_normalize_frequency(self):
        test_normalize_frequency()

    def test_classify_priority_level(self):
        test_classify_priority_level()

    def test_calculate_priority(self):
        test_calculate_priority()

    def test_max_heap(self):
        test_max_heap()

    def test_area_lookup(self):
        test_area_lookup()


if __name__ == '__main__':
    unittest.main()
