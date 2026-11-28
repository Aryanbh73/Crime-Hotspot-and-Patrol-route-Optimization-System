"""Validators for incident data and schema compliance."""

from typing import Tuple, List
import pandas as pd
import numpy as np


REQUIRED_INCIDENT_COLUMNS: List[str] = [
    'incident_id',
    'area',
    'latitude',
    'longitude',
    'severity',
    'incident_type',
    'date'
]


def validate_incident_columns(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """Check if all required columns exist in the DataFrame.

    Args:
        df: Input incident DataFrame.

    Returns:
        Tuple containing a boolean flag indicating validity,
        and a list of missing column names.
    """
    if df is None or df.empty and len(df.columns) == 0:
        return False, list(REQUIRED_INCIDENT_COLUMNS)

    missing_cols = [col for col in REQUIRED_INCIDENT_COLUMNS if col not in df.columns]
    return (len(missing_cols) == 0, missing_cols)


def validate_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Return rows with invalid coordinates.

    Latitude must be between -90 and 90.
    Longitude must be between -180 and 180.
    Non-numeric or null values are considered invalid.

    Args:
        df: Input DataFrame containing 'latitude' and 'longitude'.

    Returns:
        DataFrame containing invalid rows.
    """
    if 'latitude' not in df.columns or 'longitude' not in df.columns:
        return df.copy()

    lat = pd.to_numeric(df['latitude'], errors='coerce')
    lon = pd.to_numeric(df['longitude'], errors='coerce')

    invalid_mask = (
        lat.isna() |
        lon.isna() |
        (lat < -90.0) |
        (lat > 90.0) |
        (lon < -180.0) |
        (lon > 180.0)
    )
    return df[invalid_mask].copy()


def validate_severity(df: pd.DataFrame) -> pd.DataFrame:
    """Return rows with invalid severity values.

    Severity must be an integer between 1 and 5 (inclusive).

    Args:
        df: Input DataFrame containing 'severity'.

    Returns:
        DataFrame containing invalid rows.
    """
    if 'severity' not in df.columns:
        return df.copy()

    sev = pd.to_numeric(df['severity'], errors='coerce')
    invalid_mask = (
        sev.isna() |
        (sev < 1) |
        (sev > 5) |
        (sev != sev.round())
    )
    return df[invalid_mask].copy()
