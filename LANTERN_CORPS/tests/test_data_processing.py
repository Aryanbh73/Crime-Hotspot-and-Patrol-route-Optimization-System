"""Tests for data loading, validation, and cleaning."""

import pytest
import pandas as pd
from backend.data_processing.data_loader import load_incidents, load_roads, load_uploaded_csv
from backend.data_processing.validators import (
    validate_incident_columns,
    validate_coordinates,
    validate_severity
)
from backend.data_processing.data_cleaner import clean_incidents, get_cleaning_summary


def test_load_sample_incidents():
    """Verify loading sample incidents returns valid DataFrame with expected columns."""
    df = load_incidents()
    assert not df.empty
    assert len(df) >= 50
    valid, missing = validate_incident_columns(df)
    assert valid, f"Missing columns: {missing}"


def test_load_roads():
    """Verify loading roads returns connected network."""
    df = load_roads()
    assert not df.empty
    assert 'source' in df.columns
    assert 'destination' in df.columns
    assert 'weight' in df.columns
    assert (df['weight'] > 0).all()


def test_validators():
    """Verify coordinate and severity validators detect invalid data."""
    test_df = pd.DataFrame({
        'incident_id': ['1', '2', '3'],
        'area': ['A', 'B', 'C'],
        'latitude': [28.5, 95.0, 28.6],  # 95 is invalid
        'longitude': [77.1, 77.2, 200.0],  # 200 is invalid
        'severity': [3, 6, 0],  # 6 and 0 are invalid
        'incident_type': ['Theft', 'Robbery', 'Assault'],
        'date': ['2023-01-01', '2023-01-02', '2023-01-03']
    })

    invalid_coords = validate_coordinates(test_df)
    assert len(invalid_coords) == 2

    invalid_sev = validate_severity(test_df)
    assert len(invalid_sev) == 2


def test_clean_incidents():
    """Verify cleaning drops invalid rows, removes duplicates, and standardizes formats."""
    messy_df = pd.DataFrame({
        'incident_id': ['1', '1', '2', '3', '4'],
        'area': [' A ', 'A', 'B', None, 'D'],
        'latitude': [28.5, 28.5, 100.0, 28.6, 28.7],
        'longitude': [77.1, 77.1, 77.2, 77.3, 77.4],
        'severity': [3, 3, 4, 2, 7],
        'incident_type': ['Theft', 'Theft', 'Assault', 'Fraud', 'Vandalism'],
        'date': ['2023-01-01', '2023-01-01', '2023-01-02', '2023-01-03', 'invalid-date']
    })

    cleaned = clean_incidents(messy_df)
    summary = get_cleaning_summary(messy_df, cleaned)

    assert len(cleaned) == 1  # Only row 1 is fully valid
    assert summary['removed_duplicates'] == 1
    assert summary['invalid_coords'] >= 1
    assert summary['invalid_severities'] >= 1


import unittest

class TestDataProcessingModule(unittest.TestCase):
    """Unittest test suite runner for data loading, validation, and cleaning."""
    def test_load_sample_incidents(self):
        test_load_sample_incidents()

    def test_load_roads(self):
        test_load_roads()

    def test_validators(self):
        test_validators()

    def test_clean_incidents(self):
        test_clean_incidents()


if __name__ == '__main__':
    unittest.main()
