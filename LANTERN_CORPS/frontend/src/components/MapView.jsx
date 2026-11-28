import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, CircleMarker, Polyline, Popup, useMap } from 'react-leaflet';
import { Layers } from 'lucide-react';
import { DEFAULT_MAP_CENTER, DEFAULT_MAP_ZOOM } from '../utils/constants';

// Free tile layers requiring ZERO API keys and having NO watermarks
const BASEMAP_OPTIONS = {
  osm: {
    label: 'OpenStreetMap',
    url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19
  },
  streets: {
    label: 'World Streets',
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
    attribution: '&copy; <a href="https://www.esri.com/">Esri</a>, HERE, Garmin, USGS',
    maxZoom: 19
  },
  light: {
    label: 'Light Canvas',
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    attribution: '&copy; <a href="https://www.esri.com/">Esri</a> &mdash; Esri, DeLorme, NAVTEQ',
    maxZoom: 16
  },
  satellite: {
    label: 'Satellite',
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attribution: '&copy; <a href="https://www.esri.com/">Esri</a>, i-cubed, USDA, USGS, AEX, GeoEye',
    maxZoom: 18
  },
  dark: {
    label: 'Dark Canvas',
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    attribution: '&copy; <a href="https://www.esri.com/">Esri</a> &mdash; Esri, DeLorme, NAVTEQ',
    maxZoom: 16
  }
};

// Component to dynamically re-center, update zoom, or auto-fit route bounds
function ChangeView({ center, zoom, paths }) {
  const map = useMap();
  useEffect(() => {
    if (paths && paths.length > 0) {
      const activePath = paths.find(p => Array.isArray(p.points) && p.points.length >= 2) ||
                         paths.find(p => Array.isArray(p) && p.length >= 2);
      const points = activePath ? (activePath.points || activePath) : null;
      if (points && points.length >= 2) {
        try {
          const lats = points.map(pt => pt[0]).filter(v => v != null && !isNaN(v));
          const lngs = points.map(pt => pt[1]).filter(v => v != null && !isNaN(v));
          if (lats.length >= 2 && lngs.length >= 2) {
            const minLat = Math.min(...lats);
            const maxLat = Math.max(...lats);
            const minLng = Math.min(...lngs);
            const maxLng = Math.max(...lngs);
            map.fitBounds([[minLat, minLng], [maxLat, maxLng]], { padding: [45, 45], maxZoom: 15 });
            return;
          }
        } catch (e) {
          // Fall back to standard setView
        }
      }
    }
    if (center && Array.isArray(center) && center.length === 2 && !isNaN(center[0]) && !isNaN(center[1])) {
      map.setView(center, zoom || map.getZoom());
    }
  }, [center, zoom, paths, map]);
  return null;
}

export default function MapView({
  center = DEFAULT_MAP_CENTER,
  zoom = DEFAULT_MAP_ZOOM,
  markers = [],
  paths = [],
  className = '',
  height = '480px'
}) {
  const [basemapKey, setBasemapKey] = useState('osm');
  const activeBasemap = BASEMAP_OPTIONS[basemapKey] || BASEMAP_OPTIONS.osm;

  const safeCenter = (Array.isArray(center) && center.length === 2 && !isNaN(center[0]) && !isNaN(center[1]))
    ? center
    : DEFAULT_MAP_CENTER;

  return (
    <div className={`map-wrapper ${className}`} style={{ height, width: '100%', position: 'relative' }}>
      {/* Basemap Style Switcher Pill */}
      <div style={{
        position: 'absolute',
        top: '12px',
        right: '12px',
        zIndex: 1000,
        backgroundColor: 'rgba(255, 255, 255, 0.94)',
        backdropFilter: 'blur(8px)',
        border: '1px solid var(--border-subtle)',
        borderRadius: '8px',
        padding: '4px',
        display: 'flex',
        alignItems: 'center',
        gap: '4px',
        boxShadow: '0 4px 12px rgba(60, 48, 32, 0.1)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', padding: '0 6px', color: 'var(--text-muted)' }}>
          <Layers size={14} />
        </div>
        {Object.entries(BASEMAP_OPTIONS).map(([key, opt]) => (
          <button
            key={key}
            type="button"
            onClick={() => setBasemapKey(key)}
            style={{
              padding: '4px 10px',
              fontSize: '0.72rem',
              fontWeight: 600,
              borderRadius: '6px',
              border: 'none',
              cursor: 'pointer',
              transition: 'all 0.15s ease',
              backgroundColor: basemapKey === key ? 'var(--primary-600, #0284c7)' : 'transparent',
              color: basemapKey === key ? '#ffffff' : 'var(--text-secondary, #475569)'
            }}
          >
            {opt.label}
          </button>
        ))}
      </div>

      <MapContainer
        center={safeCenter}
        zoom={zoom}
        scrollWheelZoom={true}
        style={{ height: '100%', width: '100%' }}
      >
        <ChangeView center={safeCenter} zoom={zoom} paths={paths} />
        
        {/* Free, Keyless Basemap Layer */}
        <TileLayer
          key={basemapKey}
          attribution={activeBasemap.attribution}
          url={activeBasemap.url}
          maxZoom={activeBasemap.maxZoom}
        />

        {/* Polylines for patrol routes and road network edges */}
        {paths && paths.map((pathItem, idx) => {
          let positions = [];
          let color = '#38bdf8';
          let weight = 4;
          let dashArray = null;

          if (Array.isArray(pathItem)) {
            positions = pathItem;
          } else if (pathItem && Array.isArray(pathItem.points)) {
            positions = pathItem.points;
            color = pathItem.color || color;
            weight = pathItem.weight || weight;
            dashArray = pathItem.dashArray || null;
          }

          if (!positions || positions.length < 2) return null;

          return (
            <Polyline
              key={`path-${idx}`}
              positions={positions}
              pathOptions={{
                color: color,
                weight: weight,
                opacity: 0.85,
                dashArray: dashArray,
                lineJoin: 'round'
              }}
            />
          );
        })}

        {/* CircleMarkers for incidents, hotspot centers, and road graph nodes */}
        {markers && markers.map((m, idx) => {
          const lat = Number(m.lat ?? m.latitude);
          const lng = Number(m.lng ?? m.longitude ?? m.lon);

          if (isNaN(lat) || isNaN(lng)) return null;

          const color = m.color || '#3b82f6';
          const radius = m.radius || 6;
          const fillOpacity = m.fillOpacity !== undefined ? m.fillOpacity : 0.8;

          return (
            <CircleMarker
              key={m.id || `marker-${idx}`}
              center={[lat, lng]}
              radius={radius}
              pathOptions={{
                color: m.borderColor || color,
                weight: m.borderWeight || 1.5,
                fillColor: color,
                fillOpacity: fillOpacity
              }}
            >
              {(m.popup || m.title || m.label) && (
                <Popup>
                  <div className="map-popup-header">
                    <span>{m.title || m.label || `Point #${idx + 1}`}</span>
                  </div>
                  {typeof m.popup === 'function' ? (
                    m.popup()
                  ) : typeof m.popup === 'string' ? (
                    <div>{m.popup}</div>
                  ) : (
                    m.popup
                  )}
                </Popup>
              )}
            </CircleMarker>
          );
        })}
      </MapContainer>
    </div>
  );
}
