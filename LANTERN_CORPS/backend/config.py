"""Configuration settings for the LANTERN CORPS backend."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if available
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / os.getenv('DATA_DIR', 'data')
SAMPLE_INCIDENTS_PATH = DATA_DIR / 'sample_incidents.csv'
ROADS_PATH = DATA_DIR / 'roads.csv'
ROAD_NODES_PATH = DATA_DIR / 'road_nodes.csv'
CLEANED_DATA_PATH = DATA_DIR / 'cleaned_incidents.csv'
UPLOAD_DIR = DATA_DIR / 'uploads'

FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:5173')
BACKEND_HOST = os.getenv('BACKEND_HOST', '127.0.0.1')
BACKEND_PORT = int(os.getenv('BACKEND_PORT', '8000'))

DEFAULT_DBSCAN_RADIUS_KM = 1.0
DEFAULT_DBSCAN_MIN_SAMPLES = 3

PRIORITY_WEIGHTS = {
    'frequency': 0.40,
    'severity': 0.40,
    'recency': 0.20
}
