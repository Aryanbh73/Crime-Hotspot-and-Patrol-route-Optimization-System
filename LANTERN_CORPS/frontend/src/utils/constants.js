// Constants for LANTERN CORPS Frontend

export const API_BASE_URL = 'http://127.0.0.1:8000/api';

// Center on Delhi NCR (default benchmark region for Indian urban spatial data)
export const DEFAULT_MAP_CENTER = [28.6139, 77.2090];
export const DEFAULT_MAP_ZOOM = 12;

// Distinct, high-contrast palette for cluster visual identification
export const CLUSTER_COLORS = [
  '#ef4444', // Red (Cluster 0)
  '#3b82f6', // Blue (Cluster 1)
  '#10b981', // Green (Cluster 2)
  '#f59e0b', // Amber (Cluster 3)
  '#8b5cf6', // Violet (Cluster 4)
  '#ec4899', // Pink (Cluster 5)
  '#14b8a6', // Teal (Cluster 6)
  '#06b6d4', // Cyan (Cluster 7)
  '#f97316', // Orange (Cluster 8)
  '#84cc16', // Lime (Cluster 9)
  '#a855f7', // Purple (Cluster 10)
  '#6366f1', // Indigo (Cluster 11)
  '#e11d48', // Rose (Cluster 12)
  '#0ea5e9'  // Sky (Cluster 13)
];

// Color for noise points in DBSCAN (-1)
export const NOISE_COLOR = '#64748b';

export const SEVERITY_LABELS = {
  1: { label: 'Minor / Low Impact', color: '#10b981' },
  2: { label: 'Moderate Infraction', color: '#06b6d4' },
  3: { label: 'Substantial Property Offense', color: '#f59e0b' },
  4: { label: 'Severe Threat / Aggression', color: '#f97316' },
  5: { label: 'Critical / Violent Emergency', color: '#ef4444' }
};

export const NAV_ITEMS = [
  { path: '/', label: 'Home', icon: 'Home' },
  { path: '/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' },
  { path: '/hotspots', label: 'Hotspot Detection', icon: 'Flame' },
  { path: '/priority', label: 'Priority Areas', icon: 'BarChart3' },
  { path: '/routing', label: 'Route Optimization', icon: 'Route' },
  { path: '/data', label: 'Data Management', icon: 'Database' },
  { path: '/about', label: 'About Project', icon: 'Info' }
];

export const REQUIRED_CSV_COLUMNS = [
  { name: 'incident_id', type: 'string / integer', required: true, description: 'Unique identifier for the crime incident' },
  { name: 'latitude', type: 'float', required: true, description: 'WGS84 latitude coordinate' },
  { name: 'longitude', type: 'float', required: true, description: 'WGS84 longitude coordinate' },
  { name: 'timestamp', type: 'ISO-8601 string / datetime', required: true, description: 'Incident occurrence timestamp' },
  { name: 'incident_type', type: 'string', required: true, description: 'Category e.g., Robbery, Assault, Theft' },
  { name: 'severity', type: 'integer (1-5)', required: true, description: 'Assessed impact level from 1 to 5' }
];
