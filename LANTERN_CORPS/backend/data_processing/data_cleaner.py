"""Data cleaning module for incident datasets."""

from pathlib import Path
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np
from backend.config import CLEANED_DATA_PATH
from backend.data_processing.validators import (
    REQUIRED_INCIDENT_COLUMNS,
    validate_coordinates,
    validate_severity
)


def clean_incidents(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and standardize an incident DataFrame.

    Operations performed:
    - Drops completely empty rows
    - Replaces whitespace-only strings or string 'None'/'nan' with NaN
    - Drops rows missing required fields
    - Removes duplicate records (by incident_id)
    - Validates and parses coordinates
    - Validates and casts severity to integer (1-5)
    - Parses dates to ISO YYYY-MM-DD strings
    - Casts text columns to stripped strings

    Args:
        df: Raw input DataFrame.

    Returns:
        Cleaned and validated DataFrame.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=REQUIRED_INCIDENT_COLUMNS)

    cleaned = df.copy()

    # Ensure required columns exist, adding any missing as NaN
    for col in REQUIRED_INCIDENT_COLUMNS:
        if col not in cleaned.columns:
            cleaned[col] = np.nan

    # Normalize empty strings or string representation of nulls to np.nan
    for col in REQUIRED_INCIDENT_COLUMNS:
        cleaned[col] = cleaned[col].apply(
            lambda x: np.nan if pd.isna(x) or str(x).strip().lower() in {'', 'none', 'nan', 'null'} else x
        )

    # Drop missing essential fields
    cleaned = cleaned.dropna(subset=REQUIRED_INCIDENT_COLUMNS)

    # Remove duplicates based on incident_id, keeping the first
    cleaned = cleaned.drop_duplicates(subset=['incident_id'])

    # Strip whitespace if string columns
    for col in ['incident_id', 'area', 'incident_type']:
        cleaned[col] = cleaned[col].astype(str).str.strip()

    # Convert coordinates and filter valid range
    cleaned['latitude'] = pd.to_numeric(cleaned['latitude'], errors='coerce')
    cleaned['longitude'] = pd.to_numeric(cleaned['longitude'], errors='coerce')
    valid_coords = (
        cleaned['latitude'].notna() &
        cleaned['longitude'].notna() &
        (cleaned['latitude'] >= -90.0) &
        (cleaned['latitude'] <= 90.0) &
        (cleaned['longitude'] >= -180.0) &
        (cleaned['longitude'] <= 180.0)
    )
    cleaned = cleaned[valid_coords]

    # Convert severity and filter valid range (1-5)
    cleaned['severity'] = pd.to_numeric(cleaned['severity'], errors='coerce')
    valid_severity = (
        cleaned['severity'].notna() &
        (cleaned['severity'] >= 1) &
        (cleaned['severity'] <= 5)
    )
    cleaned = cleaned[valid_severity]
    cleaned['severity'] = cleaned['severity'].round().astype(int)

    # Parse dates to ISO 8601 strings (YYYY-MM-DD)
    parsed_dates = pd.to_datetime(cleaned['date'], errors='coerce')
    cleaned = cleaned[parsed_dates.notna()].copy()
    cleaned['date'] = parsed_dates[parsed_dates.notna()].dt.strftime('%Y-%m-%d')

    # Reset index
    cleaned = cleaned.reset_index(drop=True)
    return cleaned[REQUIRED_INCIDENT_COLUMNS]


def get_cleaning_summary(original_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> Dict[str, Any]:
    """Calculate counts and metrics of the cleaning process.

    Args:
        original_df: The uncleaned DataFrame prior to processing.
        cleaned_df: The cleaned DataFrame resulting from clean_incidents().

    Returns:
        Dictionary of cleaning summary statistics.
    """
    total_original = len(original_df) if original_df is not None else 0
    total_cleaned = len(cleaned_df) if cleaned_df is not None else 0

    if original_df is None or original_df.empty:
        return {
            'total_original': 0,
            'total_cleaned': 0,
            'removed_duplicates': 0,
            'invalid_coords': 0,
            'missing_values': 0,
            'invalid_severities': 0
        }

    # Duplicates in original
    dup_count = int(original_df.duplicated(subset=['incident_id']).sum()) if 'incident_id' in original_df.columns else 0

    # Missing essential fields
    existing_cols = [c for c in REQUIRED_INCIDENT_COLUMNS if c in original_df.columns]
    missing_count = int(original_df[existing_cols].isna().any(axis=1).sum())

    # Invalid coordinates
    invalid_coords_df = validate_coordinates(original_df)
    invalid_coords_count = len(invalid_coords_df)

    # Invalid severities
    invalid_sev_df = validate_severity(original_df)
    invalid_sev_count = len(invalid_sev_df)

    return {
        'total_original': total_original,
        'total_cleaned': total_cleaned,
        'removed_duplicates': dup_count,
        'invalid_coords': invalid_coords_count,
        'missing_values': missing_count,
        'invalid_severities': invalid_sev_count
    }


def save_cleaned_data(df: pd.DataFrame, path: Optional[Path] = None) -> Path:
    """Save cleaned incident DataFrame to CSV.

    Args:
        df: Cleaned incident DataFrame.
        path: Destination file path. Defaults to config.CLEANED_DATA_PATH.

    Returns:
        Path to the saved CSV file.
    """
    target_path = Path(path) if path is not None else Path(CLEANED_DATA_PATH)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target_path, index=False)
    return target_path
