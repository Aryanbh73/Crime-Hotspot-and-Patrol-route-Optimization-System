"""Service for handling incident data retrieval, upload, cleaning, and aggregation."""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from backend.config import UPLOAD_DIR, SAMPLE_INCIDENTS_PATH, CLEANED_DATA_PATH
from backend.data_processing.data_loader import (
    load_incidents,
    load_uploaded_csv
)
from backend.data_processing.data_cleaner import (
    clean_incidents,
    get_cleaning_summary,
    save_cleaned_data
)
from backend.data_processing.validators import validate_incident_columns


def get_all_incidents() -> List[Dict[str, Any]]:
    """Load and return all current incident records as dictionaries.

    Returns:
        List of incident dictionary records.
    """
    df = load_incidents()
    # Replace NaN with None for clean JSON serialization
    clean_records = df.where(pd.notnull(df), None).to_dict(orient='records')
    return clean_records


def upload_and_validate(file_content: bytes, filename: str = "uploaded_incidents.csv") -> Dict[str, Any]:
    """Parse, validate, and store an uploaded incidents CSV.

    Args:
        file_content: Raw byte data from upload.
        filename: Destination filename under UPLOAD_DIR.

    Returns:
        Dictionary with validation results, total row count, and top row previews.

    Raises:
        ValueError: If required columns are missing or parsing fails.
    """
    df = load_uploaded_csv(file_content)

    is_valid, missing_cols = validate_incident_columns(df)
    if not is_valid:
        raise ValueError(
            f"Uploaded CSV is missing mandatory columns: {', '.join(missing_cols)}"
        )

    # Ensure upload directory exists
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    destination_path = UPLOAD_DIR / filename
    df.to_csv(destination_path, index=False)

    preview_records = df.head(5).where(pd.notnull(df.head(5)), None).to_dict(orient='records')

    return {
        'message': f"File successfully uploaded and validated as '{filename}'.",
        'saved_filename': filename,
        'total_rows': len(df),
        'preview': preview_records
    }


def clean_and_save(raw_csv_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load incidents, apply data cleaning pipeline, and save the result.

    Args:
        raw_csv_path: Optional path to raw CSV file. Defaults to SAMPLE_INCIDENTS_PATH.

    Returns:
        Dictionary containing cleaning summary metrics and destination path.
    """
    source_path = raw_csv_path or SAMPLE_INCIDENTS_PATH
    raw_df = pd.read_csv(source_path)

    cleaned_df = clean_incidents(raw_df)
    summary = get_cleaning_summary(raw_df, cleaned_df)
    saved_path = save_cleaned_data(cleaned_df, CLEANED_DATA_PATH)

    return {
        'message': "Data successfully cleaned and saved.",
        'cleaned_file_path': str(saved_path),
        'summary': summary
    }


def get_incident_summary() -> Dict[str, Any]:
    """Compute aggregate statistical distribution metrics across all incidents.

    Returns:
        Dictionary containing:
        - total_incidents: Total count of incident records
        - cleaned_count: Count of cleaned valid records
        - total_areas: Number of distinct geographical areas
        - avg_severity: Mean severity across all incidents
        - by_type: Dictionary mapping incident types to counts
        - by_area: Dictionary mapping areas to counts
        - by_month: Dictionary mapping YYYY-MM to counts
        - by_year: Dictionary mapping YYYY to counts
        - by_city: Dictionary mapping cities to counts
        - date_range: Earliest and latest incident dates
        - severity_distribution: Distribution map of severity levels (1-5)
    """
    df = load_incidents()
    if df.empty:
        return {
            'total_incidents': 0,
            'cleaned_count': 0,
            'total_areas': 0,
            'avg_severity': 0.0,
            'by_type': {},
            'by_area': {},
            'by_month': {},
            'by_year': {},
            'by_city': {},
            'date_range': {'start': None, 'end': None},
            'severity_distribution': {}
        }

    # Incident type counts
    by_type = df['incident_type'].value_counts().to_dict()

    # Area counts (actual Delhi NCR areas)
    by_area = df['area'].value_counts().to_dict()

    # City counts
    by_city = df['city'].value_counts().to_dict() if 'city' in df.columns else {}

    # Monthly and yearly trends
    by_month: Dict[str, int] = {}
    by_year: Dict[str, int] = {}
    if 'date' in df.columns:
        parsed_dates = pd.to_datetime(df['date'], errors='coerce')
        valid_dates = parsed_dates[parsed_dates.notna()]
        month_series = valid_dates.dt.strftime('%Y-%m').value_counts().sort_index()
        by_month = {str(k): int(v) for k, v in month_series.items()}
        year_series = valid_dates.dt.strftime('%Y').value_counts().sort_index()
        by_year = {str(k): int(v) for k, v in year_series.items()}

    # Date range
    min_date = str(df['date'].min()) if 'date' in df.columns and not df['date'].empty else None
    max_date = str(df['date'].max()) if 'date' in df.columns and not df['date'].empty else None

    # Severity distribution and average
    sev_counts = df['severity'].value_counts().to_dict()
    severity_distribution = {int(k): int(v) for k, v in sev_counts.items() if pd.notnull(k)}
    avg_severity = round(float(df['severity'].mean()), 2) if 'severity' in df.columns and not df['severity'].empty else 3.0

    return {
        'total_incidents': int(len(df)),
        'cleaned_count': int(len(df)),
        'total_areas': int(df['area'].nunique()) if 'area' in df.columns else len(by_area),
        'avg_severity': avg_severity,
        'by_type': {str(k): int(v) for k, v in by_type.items()},
        'by_area': {str(k): int(v) for k, v in by_area.items()},
        'by_month': by_month,
        'by_year': by_year,
        'by_city': {str(k): int(v) for k, v in by_city.items()},
        'date_range': {'start': min_date, 'end': max_date},
        'severity_distribution': severity_distribution
    }
