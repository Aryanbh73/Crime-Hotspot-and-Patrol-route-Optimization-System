import React, { useState, useEffect, useMemo, useCallback, useRef } from 'react';
import {
  Flame,
  Sliders,
  Upload,
  AlertTriangle,
  Layers,
  MapPin,
  RefreshCw,
  Info,
  CheckCircle2
} from 'lucide-react';

import MapView from '../components/MapView';
import DataTable from '../components/DataTable';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';

import { detectHotspots, getHotspots } from '../services/hotspotService';
import { getIncidents, uploadIncidents } from '../services/incidentService';
import {
  formatNumber,
  formatCoordinate,
  getColorForCluster,
  getSeverityColor
} from '../utils/formatters';
import { DEFAULT_MAP_CENTER, NOISE_COLOR } from '../utils/constants';

export default function HotspotDetection() {
  const [epsKm, setEpsKm] = useState(1.0);
  const [minSamples, setMinSamples] = useState(3);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [successMsg, setSuccessMsg] = useState(null);

  const [hotspots, setHotspots] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [summaryStats, setSummaryStats] = useState({
    totalClusters: 0,
    noisePoints: 0,
    totalIncidents: 0
  });

  const fileInputRef = useRef(null);

  // Initial Data Fetch
  const loadInitialData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [incRes, hotRes] = await Promise.allSettled([
        getIncidents(),
        getHotspots()
      ]);

      let incList = [];
      if (incRes.status === 'fulfilled' && incRes.value) {
        incList = Array.isArray(incRes.value) ? incRes.value : (incRes.value.incidents || incRes.value.data || []);
        setIncidents(incList);
      }

      let hotList = [];
      if (hotRes.status === 'fulfilled' && hotRes.value) {
        hotList = Array.isArray(hotRes.value) ? hotRes.value : (hotRes.value.hotspots || hotRes.value.clusters || hotRes.value.data || []);
        setHotspots(hotList);
      }

      // Compute initial summary
      const noise = incList.filter(i => (i.cluster_id === -1 || i.cluster === -1)).length;
      setSummaryStats({
        totalClusters: hotList.length,
        noisePoints: noise,
        totalIncidents: incList.length
      });
    } catch (err) {
      setError(err.userMessage || err.message || 'Error initializing spatial clustering data');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  // Handle Detect Hotspots API call
  const handleDetectHotspots = async () => {
    setLoading(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const result = await detectHotspots(epsKm, minSamples);
      
      const hotList = Array.isArray(result) ? result : (result.hotspots || result.clusters || result.data || []);
      setHotspots(hotList);

      // If backend returned refreshed incidents with new cluster labels
      if (result.incidents && Array.isArray(result.incidents)) {
        setIncidents(result.incidents);
      } else {
        // Otherwise re-fetch incidents to get updated cluster assignments
        const refreshedInc = await getIncidents().catch(() => null);
        if (refreshedInc) {
          const list = Array.isArray(refreshedInc) ? refreshedInc : (refreshedInc.incidents || refreshedInc.data || []);
          setIncidents(list);
        }
      }

      const totalClusters = result.total_clusters ?? result.cluster_count ?? hotList.length;
      const noise = result.noise_points ?? result.noise_count ?? 0;
      const total = result.total_incidents ?? (incidents.length || 0);

      setSummaryStats({
        totalClusters: Number(totalClusters),
        noisePoints: Number(noise),
        totalIncidents: Number(total)
      });

      setSuccessMsg(`DBSCAN spatial clustering finished: ${totalClusters} clusters identified.`);
    } catch (err) {
      setError(err.userMessage || err.message || 'Failed to execute DBSCAN hotspot detection.');
    } finally {
      setLoading(false);
    }
  };

  // Handle Custom CSV File Upload
  const handleFileUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const uploadRes = await uploadIncidents(file);
      setSuccessMsg(uploadRes?.message || `File "${file.name}" uploaded successfully. Re-running clustering...`);
      await loadInitialData();
    } catch (err) {
      setError(err.userMessage || err.message || 'Failed to upload custom incident CSV');
    } finally {
      setLoading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  // Table Columns
  const columns = useMemo(() => [
    {
      key: 'area',
      label: 'Geographical Area / Cluster',
      sortable: true,
      render: (val, row, idx) => {
        const id = row.cluster_id ?? row.id ?? idx;
        const color = getColorForCluster(id);
        const areaName = val || row.area || `Hotspot #${id}`;
        return (
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ width: '10px', height: '10px', borderRadius: '50%', backgroundColor: color, flexShrink: 0 }} />
            <div>
              <div style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{areaName}</div>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'JetBrains Mono, monospace' }}>
                Cluster #{id}
              </span>
            </div>
          </div>
        );
      }
    },
    {
      key: 'incident_count',
      label: 'Total Incidents',
      sortable: true,
      mono: true,
      render: (val, row) => formatNumber(val ?? row.points_count ?? row.size ?? 0)
    },
    {
      key: 'center',
      label: 'Centroid (Lat, Lon)',
      sortable: false,
      mono: true,
      render: (_, row) => {
        const lat = row.center_lat ?? row.center_latitude ?? row.centroid_lat ?? row.latitude;
        const lng = row.center_lon ?? row.center_longitude ?? row.centroid_lon ?? row.longitude;
        if (lat === undefined || lng === undefined) return 'N/A';
        return `${formatCoordinate(lat)}, ${formatCoordinate(lng)}`;
      }
    },
    {
      key: 'avg_severity',
      label: 'Avg Severity',
      sortable: true,
      render: (val, row) => {
        const sev = Number(val ?? row.severity ?? 3.0);
        return (
          <span style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '6px',
            color: getSeverityColor(sev),
            fontWeight: 600,
            fontFamily: 'JetBrains Mono, monospace'
          }}>
            <span>★</span>
            <span>{sev.toFixed(2)}</span>
          </span>
        );
      }
    },
    {
      key: 'most_common_crime',
      label: 'Most Common Crime',
      sortable: true,
      render: (val, row) => {
        const crime = val || row.most_common_crime || (row.incident_types && row.incident_types[0]) || 'General Infraction';
        return (
          <span style={{
            padding: '3px 8px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'rgba(2, 132, 199, 0.08)',
            color: '#0284c7',
            fontSize: '0.75rem',
            fontWeight: 500
          }}>
            {crime}
          </span>
        );
      }
    },
    {
      key: 'density',
      label: 'Hotspot Density',
      sortable: true,
      mono: true,
      render: (val, row) => {
        const d = Number(val ?? row.density);
        if (!isNaN(d) && d > 0) {
          return `${formatNumber(d, 1)} pts/km²`;
        }
        const count = Number(row.incident_count ?? 1);
        const radius = Number(row.radius_km ?? epsKm);
        const estDensity = count / (Math.PI * Math.max(0.1, radius ** 2));
        return `${formatNumber(estDensity, 1)} pts/km²`;
      }
    },
    {
      key: 'priority_level',
      label: 'Classification',
      sortable: true,
      render: (val, row) => {
        const tier = val || row.priority_level || 'Medium';
        const color = tier === 'Critical' ? '#ef4444' : tier === 'High' ? '#f97316' : tier === 'Medium' ? '#eab308' : '#10b981';
        return (
          <span style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '5px',
            padding: '2px 8px',
            borderRadius: 'var(--radius-full)',
            backgroundColor: `${color}20`,
            border: `1px solid ${color}50`,
            color: color,
            fontSize: '0.72rem',
            fontWeight: 600
          }}>
            <span style={{ width: '6px', height: '6px', borderRadius: '50%', backgroundColor: color }} />
            {tier}
          </span>
        );
      }
    }
  ], [epsKm]);

  // Map Markers: Incidents + Cluster Centroids with Real Area Names
  const mapMarkers = useMemo(() => {
    const markers = [];

    // Plot incidents
    incidents.forEach((inc, idx) => {
      const lat = Number(inc.latitude ?? inc.lat);
      const lng = Number(inc.longitude ?? inc.lng);
      if (!isNaN(lat) && !isNaN(lng)) {
        const cId = inc.cluster_id ?? inc.cluster ?? -1;
        const isNoise = cId === -1;
        const color = isNoise ? NOISE_COLOR : getColorForCluster(cId);

        markers.push({
          id: `inc-${idx}`,
          lat,
          lng,
          color,
          radius: isNoise ? 3 : 5,
          fillOpacity: isNoise ? 0.4 : 0.75,
          title: isNoise ? 'Noise / Outlier Incident' : `${inc.area || 'Cluster ' + cId} Member`,
          popup: (
            <div>
              <div className="map-popup-row">
                <span className="map-popup-label">Locality:</span>
                <span className="map-popup-val">{inc.area || 'Delhi NCR'}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Type:</span>
                <span className="map-popup-val">{inc.incident_type || 'Unknown'}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Cluster:</span>
                <span className="map-popup-val">{isNoise ? 'Noise (-1)' : `Cluster #${cId}`}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Severity:</span>
                <span className="map-popup-val">{inc.severity || 1} / 5</span>
              </div>
            </div>
          )
        });
      }
    });

    // Plot Cluster Centers distinctly with Actual Geographical Names
    hotspots.forEach((h, idx) => {
      const lat = Number(h.center_lat ?? h.center_latitude ?? h.centroid_lat ?? h.latitude);
      const lng = Number(h.center_lon ?? h.center_longitude ?? h.centroid_lon ?? h.longitude);
      if (!isNaN(lat) && !isNaN(lng)) {
        const cId = h.cluster_id ?? h.id ?? idx;
        const clusterColor = getColorForCluster(cId);
        const areaName = h.area || `Hotspot #${cId}`;

        markers.push({
          id: `cluster-center-${idx}`,
          lat,
          lng,
          color: clusterColor,
          borderColor: '#ffffff',
          borderWeight: 3,
          radius: 11,
          fillOpacity: 1,
          title: `${areaName} (Cluster #${cId})`,
          popup: (
            <div>
              <div className="map-popup-header">
                <span>{areaName}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Cluster ID:</span>
                <span className="map-popup-val">#{cId}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Total Incidents:</span>
                <span className="map-popup-val">{formatNumber(h.incident_count ?? h.points_count ?? 0)}</span>
              </div>
              <div className="map-popup-row">
                <span className="map-popup-label">Avg Severity:</span>
                <span className="map-popup-val">{formatNumber(h.avg_severity ?? 3.0, 2)} / 5.0</span>
              </div>
              {h.most_common_crime && (
                <div className="map-popup-row">
                  <span className="map-popup-label">Primary Crime:</span>
                  <span className="map-popup-val">{h.most_common_crime}</span>
                </div>
              )}
              {h.density && (
                <div className="map-popup-row">
                  <span className="map-popup-label">Density:</span>
                  <span className="map-popup-val">{formatNumber(h.density, 1)} pts/km²</span>
                </div>
              )}
              {h.priority_level && (
                <div className="map-popup-row">
                  <span className="map-popup-label">Classification:</span>
                  <span className="map-popup-val" style={{ fontWeight: 600 }}>{h.priority_level}</span>
                </div>
              )}
            </div>
          )
        });
      }
    });

    return markers;
  }, [incidents, hotspots]);

  return (
    <div>
      {/* Page Header */}
      <div className="page-header">
        <h1>
          <Flame size={28} color="#f59e0b" />
          DBSCAN Hotspot Detection Engine
        </h1>
        <p>
          Configure spatial density parameters to isolate arbitrary-shaped crime clusters and separate persistent hotspots from random noise.
        </p>
      </div>

      {/* Algorithmic Note Alert */}
      <div className="notice-box notice-warning" style={{ marginTop: 0 }}>
        <AlertTriangle size={18} color="var(--color-warning)" style={{ flexShrink: 0 }} />
        <span>
          <strong>DBSCAN is not a prediction model.</strong> Density-Based Spatial Clustering of Applications with Noise (DBSCAN) identifies spatial concentrations purely within historical incident data. It establishes where density exceeded the minimum threshold during the recorded observation window.
        </span>
      </div>

      {error && <ErrorMessage message={error} onRetry={handleDetectHotspots} />}

      {successMsg && (
        <div style={{
          padding: '12px 16px',
          background: 'rgba(16, 185, 129, 0.1)',
          border: '1px solid rgba(16, 185, 129, 0.3)',
          borderRadius: 'var(--radius-md)',
          color: '#34d399',
          fontSize: '0.85rem',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          marginBottom: '20px'
        }}>
          <CheckCircle2 size={16} />
          <span>{successMsg}</span>
        </div>
      )}

      {/* Main Grid: Controls Sidebar & Map + Results */}
      <div className="split-layout split-layout-sidebar-main">
        {/* Controls Panel */}
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sliders size={18} color="var(--teal-400)" />
              <span>Clustering Parameters</span>
            </div>
          </div>

          {/* Epsilon Slider & Input */}
          <div className="form-group">
            <div className="form-label">
              <span>Epsilon Radius (ε)</span>
              <span style={{ color: 'var(--teal-400)', fontFamily: 'JetBrains Mono, monospace' }}>
                {epsKm.toFixed(1)} km
              </span>
            </div>
            <input
              type="range"
              min="0.1"
              max="5.0"
              step="0.1"
              value={epsKm}
              onChange={(e) => setEpsKm(parseFloat(e.target.value))}
            />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: 'var(--text-muted)' }}>
              <span>0.1 km</span>
              <span>Default: 1.0 km</span>
              <span>5.0 km</span>
            </div>
          </div>

          {/* Min Samples Slider & Input */}
          <div className="form-group">
            <div className="form-label">
              <span>Min Samples (pts)</span>
              <span style={{ color: 'var(--teal-400)', fontFamily: 'JetBrains Mono, monospace' }}>
                {minSamples}
              </span>
            </div>
            <input
              type="range"
              min="2"
              max="15"
              step="1"
              value={minSamples}
              onChange={(e) => setMinSamples(parseInt(e.target.value, 10))}
            />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: 'var(--text-muted)' }}>
              <span>2</span>
              <span>Default: 3</span>
              <span>15</span>
            </div>
          </div>

          {/* Execute Button */}
          <button
            onClick={handleDetectHotspots}
            disabled={loading}
            className="btn btn-teal"
            style={{ width: '100%', marginBottom: '16px' }}
          >
            {loading ? <RefreshCw size={16} className="spinner-icon" /> : <Flame size={16} />}
            Detect Hotspots
          </button>

          <hr style={{ borderColor: 'var(--border-subtle)', margin: '8px 0 16px 0' }} />

          {/* Custom File Upload */}
          <div className="form-group">
            <label className="form-label" style={{ marginBottom: '8px' }}>
              Upload Custom Incident CSV
            </label>
            <input
              type="file"
              ref={fileInputRef}
              accept=".csv"
              onChange={handleFileUpload}
              style={{ display: 'none' }}
              id="hotspot-csv-upload"
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={loading}
              className="btn btn-outline"
              style={{ width: '100%' }}
            >
              <Upload size={16} />
              Choose CSV File
            </button>
            <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '4px' }}>
              Required cols: latitude, longitude, severity
            </span>
          </div>

          {/* DBSCAN Quick Metric Summary */}
          <div style={{
            background: 'var(--bg-input)',
            borderRadius: 'var(--radius-md)',
            padding: '14px',
            border: '1px solid var(--border-subtle)',
            marginTop: 'auto'
          }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px', textTransform: 'uppercase' }}>
              Clustering Metric Summary
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '0.8rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: 'var(--text-muted)' }}>Total Clusters:</span>
                <span style={{ fontWeight: 600, color: 'var(--teal-400)', fontFamily: 'JetBrains Mono, monospace' }}>
                  {summaryStats.totalClusters}
                </span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: 'var(--text-muted)' }}>Noise Points:</span>
                <span style={{ fontWeight: 600, color: NOISE_COLOR, fontFamily: 'JetBrains Mono, monospace' }}>
                  {summaryStats.noisePoints}
                </span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: 'var(--text-muted)' }}>Total Analyzed:</span>
                <span style={{ fontWeight: 600, fontFamily: 'JetBrains Mono, monospace' }}>
                  {summaryStats.totalIncidents}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Map Panel */}
        <div className="panel-card" style={{ minHeight: '520px' }}>
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <MapPin size={18} color="var(--teal-400)" />
              <span>Spatial Cluster Distribution Map</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: NOISE_COLOR }} />
                Noise (-1)
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#ffffff', border: '2px solid #14b8a6' }} />
                Centroid
              </span>
            </div>
          </div>

          <MapView
            center={DEFAULT_MAP_CENTER}
            zoom={12}
            markers={mapMarkers}
            height="480px"
          />
        </div>
      </div>

      {/* Hotspot Summary Table */}
      <div style={{ marginTop: '24px' }}>
        <div className="page-header" style={{ marginBottom: '16px' }}>
          <h3>Detected Hotspot Clusters Breakdown</h3>
          <p>Aggregated centroid locations, incident density counts, and severity indices.</p>
        </div>

        {loading ? (
          <LoadingSpinner message="Evaluating density cores and calculating cluster metrics..." />
        ) : (
          <DataTable
            columns={columns}
            data={hotspots}
            emptyMessage="No hotspot clusters found for current parameters. Try increasing Epsilon (ε) or reducing Min Samples."
            pageSize={10}
          />
        )}
      </div>
    </div>
  );
}
