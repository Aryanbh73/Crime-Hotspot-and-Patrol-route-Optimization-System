import sys
from pathlib import Path
import pandas as pd
import pytest

# Add backend directory to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'backend'))

from data_processing.data_loader import load_incidents, load_roads
from data_processing.data_cleaner import clean_incidents, get_cleaning_summary
from data_processing.validators import (
    validate_incident_columns,
    validate_coordinates,
    validate_severity
)
from config import SAMPLE_INCIDENTS_PATH


def test_load_sample_incidents():
    """Test loading sample incidents CSV."""
    df = load_incidents()
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
    expected_cols = {'incident_id', 'area', 'latitude', 'longitude', 'severity', 'incident_type', 'date'}
    assert expected_cols.issubset(set(df.columns))


def test_load_missing_file():
    """Test loading nonexistent file expects error or empty dataframe."""
    missing_path = Path("nonexistent_directory_12345/missing.csv")
    try:
        df = load_incidents(path=missing_path)
        # If it doesn't raise, it should return an empty DataFrame
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0
    except (FileNotFoundError, OSError, ValueError):
        # Raising an error is also valid behavior
        assert True


def test_validate_columns_valid():
    """Test column validation passes when all required columns are present."""
    data = {
        'incident_id': ['INC001'],
        'area': ['Sector A'],
        'latitude': [28.6139],
        'longitude': [77.2090],
        'severity': [3],
        'incident_type': ['Theft'],
        'date': ['2024-01-15']
    }
    df = pd.DataFrame(data)
    is_valid, missing = validate_incident_columns(df)
    assert is_valid is True
    assert len(missing) == 0


def test_validate_columns_missing():
    """Test column validation fails when required column 'severity' is missing."""
    data = {
        'incident_id': ['INC001'],
        'area': ['Sector A'],
        'latitude': [28.6139],
        'longitude': [77.2090],
        'incident_type': ['Theft'],
        'date': ['2024-01-15']
    }
    df = pd.DataFrame(data)
    is_valid, missing = validate_incident_columns(df)
    assert is_valid is False
    assert 'severity' in missing


def test_clean_removes_duplicates():
    """Test that cleaning removes duplicate rows."""
    row = {
        'incident_id': 'INC001',
        'area': 'Downtown',
        'latitude': 28.6139,
        'longitude': 77.2090,
        'severity': 3,
        'incident_type': 'Theft',
        'date': '2024-01-15'
    }
    df = pd.DataFrame([row, row])  # Exact duplicate
    assert len(df) == 2
    cleaned_df = clean_incidents(df)
    assert len(cleaned_df) == 1


def test_clean_removes_invalid_coords():
    """Test that cleaning removes rows with invalid latitude (> 90 or < -90)."""
    data = [
        {
            'incident_id': 'INC001',
            'area': 'Downtown',
            'latitude': 28.6139,
            'longitude': 77.2090,
            'severity': 3,
            'incident_type': 'Theft',
            'date': '2024-01-15'
        },
        {
            'incident_id': 'INC002',
            'area': 'Outskirts',
            'latitude': 999.0,  # Invalid latitude
            'longitude': 77.2090,
            'severity': 2,
            'incident_type': 'Assault',
            'date': '2024-01-16'
        }
    ]
    df = pd.DataFrame(data)
    cleaned_df = clean_incidents(df)
    assert len(cleaned_df) == 1
    assert cleaned_df.iloc[0]['incident_id'] == 'INC001'


def test_clean_handles_missing_values():
    """Test that cleaning handles rows with missing/None coordinates."""
    data = [
        {
            'incident_id': 'INC001',
            'area': 'Downtown',
            'latitude': 28.6139,
            'longitude': 77.2090,
            'severity': 3,
            'incident_type': 'Theft',
            'date': '2024-01-15'
        },
        {
            'incident_id': 'INC002',
            'area': 'Downtown',
            'latitude': None,  # Missing latitude
            'longitude': 77.2090,
            'severity': 4,
            'incident_type': 'Robbery',
            'date': '2024-01-16'
        }
    ]
    df = pd.DataFrame(data)
    cleaned_df = clean_incidents(df)
    assert len(cleaned_df) == 1
    assert cleaned_df.iloc[0]['incident_id'] == 'INC001'


def test_cleaning_summary():
    """Test cleaning summary returns expected metric keys."""
    data = [
        {
            'incident_id': 'INC001',
            'area': 'Downtown',
            'latitude': 28.6139,
            'longitude': 77.2090,
            'severity': 3,
            'incident_type': 'Theft',
            'date': '2024-01-15'
        },
        {
            'incident_id': 'INC001',
            'area': 'Downtown',
            'latitude': 28.6139,
            'longitude': 77.2090,
            'severity': 3,
            'incident_type': 'Theft',
            'date': '2024-01-15'
        },
        {
            'incident_id': 'INC003',
            'area': 'Uptown',
            'latitude': 999.0,
            'longitude': 77.2090,
            'severity': 2,
            'incident_type': 'Burglary',
            'date': '2024-01-17'
        }
    ]
    original_df = pd.DataFrame(data)
    cleaned_df = clean_incidents(original_df)
    summary = get_cleaning_summary(original_df, cleaned_df)
    assert isinstance(summary, dict)
    # Check that summary contains informative keys
    assert any(k in summary for k in ['total_original', 'original_count', 'raw_count', 'initial_count', 'total_rows'])
    assert any(k in summary for k in ['total_cleaned', 'cleaned_count', 'final_count', 'remaining_rows'])


def test_validate_severity():
    """Test validation catches invalid severity ratings (e.g., severity = 10 when valid is 1-5)."""
    data = [
        {
            'incident_id': 'INC001',
            'area': 'Downtown',
            'latitude': 28.6139,
            'longitude': 77.2090,
            'severity': 10,  # Invalid: outside 1-5
            'incident_type': 'Theft',
            'date': '2024-01-15'
        },
        {
            'incident_id': 'INC002',
            'area': 'Uptown',
            'latitude': 28.6200,
            'longitude': 77.2100,
            'severity': 3,  # Valid
            'incident_type': 'Assault',
            'date': '2024-01-16'
        }
    ]
    df = pd.DataFrame(data)
    invalid_rows = validate_severity(df)
    assert isinstance(invalid_rows, pd.DataFrame)
    assert len(invalid_rows) == 1
    assert invalid_rows.iloc[0]['incident_id'] == 'INC001'


import unittest

class TestDataModule(unittest.TestCase):
    """Unittest test suite runner for member 1 data pipeline."""
    def test_load_sample_incidents(self):
        test_load_sample_incidents()

    def test_load_missing_file(self):
        test_load_missing_file()

    def test_validate_columns_valid(self):
        test_validate_columns_valid()

    def test_validate_columns_missing(self):
        test_validate_columns_missing()

    def test_clean_removes_duplicates(self):
        test_clean_removes_duplicates()

    def test_clean_removes_invalid_coords(self):
        test_clean_removes_invalid_coords()

    def test_clean_handles_missing_values(self):
        test_clean_handles_missing_values()

    def test_cleaning_summary(self):
        test_cleaning_summary()

    def test_validate_severity(self):
        test_validate_severity()


if __name__ == '__main__':
    unittest.main()
