"""Data loader utilities for incident and road network files."""

import io
from pathlib import Path
from typing import Optional, Union
import pandas as pd
from backend.config import SAMPLE_INCIDENTS_PATH, ROADS_PATH, ROAD_NODES_PATH, CLEANED_DATA_PATH


def load_incidents(path: Optional[Union[str, Path]] = None) -> pd.DataFrame:
    """Load incidents from a CSV file.

    If path is omitted, attempts to load CLEANED_DATA_PATH if present,
    otherwise loads SAMPLE_INCIDENTS_PATH.

    Args:
        path: Optional file path to CSV.

    Returns:
        Pandas DataFrame containing incident data.

    Raises:
        FileNotFoundError: If the specified or default file does not exist.
    """
    if path is not None:
        target_path = Path(path)
    elif CLEANED_DATA_PATH.exists():
        target_path = CLEANED_DATA_PATH
    else:
        target_path = SAMPLE_INCIDENTS_PATH

    if not target_path.exists():
        raise FileNotFoundError(f"Incident data file not found at: {target_path}")

    return pd.read_csv(target_path)


def load_uploaded_csv(file_content: bytes) -> pd.DataFrame:
    """Parse raw bytes from an uploaded CSV into a DataFrame.

    Args:
        file_content: Raw byte payload from uploaded file.

    Returns:
        Pandas DataFrame parsed from CSV content.

    Raises:
        ValueError: If file content cannot be parsed as CSV.
    """
    try:
        buffer = io.BytesIO(file_content)
        df = pd.read_csv(buffer)
        return df
    except Exception as exc:
        raise ValueError(f"Failed to parse CSV file content: {exc}") from exc


def load_roads(path: Optional[Union[str, Path]] = None) -> pd.DataFrame:
    """Load road network data from a CSV file.

    Args:
        path: Optional file path to roads CSV. Defaults to ROADS_PATH.

    Returns:
        Pandas DataFrame containing source, destination, and weight columns.

    Raises:
        FileNotFoundError: If the roads file does not exist.
    """
    target_path = Path(path) if path is not None else ROADS_PATH
    if not target_path.exists():
        raise FileNotFoundError(f"Road network file not found at: {target_path}")

    return pd.read_csv(target_path)


def load_road_nodes(path: Optional[Union[str, Path]] = None) -> pd.DataFrame:
    """Load road node positions and metadata from a CSV file.

    Args:
        path: Optional file path to road nodes CSV. Defaults to ROAD_NODES_PATH.

    Returns:
        Pandas DataFrame containing node_id, name, latitude, longitude columns.
    """
    target_path = Path(path) if path is not None else ROAD_NODES_PATH
    if not target_path.exists():
        return pd.DataFrame(columns=['node_id', 'name', 'latitude', 'longitude'])

    return pd.read_csv(target_path)

