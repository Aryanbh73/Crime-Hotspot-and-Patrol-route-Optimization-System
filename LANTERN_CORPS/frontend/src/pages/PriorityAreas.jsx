import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  BarChart3,
  Sliders,
  RotateCcw,
  AlertTriangle,
  Info,
  CheckCircle2,
  TrendingUp,
  MapPin,
  Sparkles,
  Navigation
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell
} from 'recharts';

import MapView from '../components/MapView';
import DataTable from '../components/DataTable';
import PriorityBadge from '../components/PriorityBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';

import { getPriorities, calculatePriorities } from '../services/priorityService';
import {
  formatNumber,
  formatCoordinate,
  getPriorityColor
} from '../utils/formatters';
import { DEFAULT_MAP_CENTER } from '../utils/constants';

export default function PriorityAreas() {
  const navigate = useNavigate();
  const [freqWeight, setFreqWeight] = useState(0.4);
  const [sevWeight, setSevWeight] = useState(0.4);
  const [recWeight, setRecWeight] = useState(0.2);

  const [priorities, setPriorities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [successMsg, setSuccessMsg] = useState(null);

  // Compute weight sum for validation
  const sumWeights = useMemo(() => {
    return parseFloat((freqWeight + sevWeight + recWeight).toFixed(3));
  }, [freqWeight, sevWeight, recWeight]);

  const isValidSum = Math.abs(sumWeights - 1.0) < 0.005;

  // Initial load
  const loadPriorities = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getPriorities();
      const list = Array.isArray(data)
        ? data
        : (data.ranked_hotspots || data.priorities || data.data || []);
      setPriorities(list);
    } catch (err) {
      setError(err.userMessage || err.message || 'Error fetching priority allocations');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadPriorities();
  }, [loadPriorities]);

  // Recalculate Priorities API call
  const handleCalculate = async () => {
    if (!isValidSum) return;
    setLoading(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const result = await calculatePriorities({
        frequency_weight: freqWeight,
        severity_weight: sevWeight,
        recency_weight: recWeight
      });
      const list = Array.isArray(result)
        ? result
        : (result.ranked_hotspots || result.priorities || result.data || []);
      setPriorities(list);
      setSuccessMsg('Priority rankings recalculated successfully using Max Heap scheduling.');
    } catch (err) {
      setError(err.userMessage || err.message || 'Failed to recalculate priority allocations');
    } finally {
      setLoading(false);
    }
  };

  // Reset Weights to defaults
  const handleResetDefaults = () => {
    setFreqWeight(0.4);
    setSevWeight(0.4);
    setRecWeight(0.2);
  };

  // Auto-normalize weights so they equal exactly 1.0
  const handleNormalize = () => {
    const total = freqWeight + sevWeight + recWeight;
    if (total === 0) {
      handleResetDefaults();
      return;
    }
    const f = parseFloat((freqWeight / total).toFixed(2));
    const s = parseFloat((sevWeight / total).toFixed(2));
    const r = parseFloat((1.0 - f - s).toFixed(2));
    setFreqWeight(f);
    setSevWeight(s);
    setRecWeight(r);
  };

  // Table Columns with Actual Geographical Area Names and Routing Action
  const columns = useMemo(() => [
    {
      key: 'rank',
      label: 'Rank',
      sortable: true,
      width: '70px',
      render: (val, row, idx) => {
        const rank = val ?? row.priority_rank ?? idx + 1;
        return (
          <span style={{
            fontFamily: 'JetBrains Mono, monospace',
            fontWeight: 700,
            fontSize: '0.9rem',
            color: rank <= 3 ? '#ef4444' : rank <= 6 ? '#f59e0b' : 'var(--text-primary)'
          }}>
            #{rank}
          </span>
        );
      }
    },
    {
      key: 'area',
      label: 'Actual Geographical Area',
      sortable: true,
      render: (val, row, idx) => {
        const areaName = val || row.area || `Hotspot #${row.cluster_id ?? idx + 1}`;
        const cId = row.cluster_id ?? idx;
        return (
          <div>
            <div style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.875rem' }}>
              {areaName}
            </div>
            <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'JetBrains Mono, monospace' }}>
              Cluster #{cId}
            </span>
          </div>
        );
      }
    },
    {
      key: 'incident_count',
      label: 'Total Incidents',
      sortable: true,
      mono: true,
      render: (val, row) => formatNumber(val ?? row.count ?? row.points_count ?? 0)
    },
    {
      key: 'avg_severity',
      label: 'Avg Severity',
      sortable: true,
      mono: true,
      render: (val, row) => (
        <span style={{ color: Number(val ?? 3) >= 3.5 ? '#f97316' : '#0284c7', fontWeight: 600 }}>
          {Number(val ?? row.severity ?? 3.0).toFixed(2)}
        </span>
      )
    },
    {
      key: 'frequency_score',
      label: 'Frequency Score (Wf)',
      sortable: true,
      mono: true,
      render: (val) => val !== undefined ? Number(val).toFixed(2) : '0.00'
    },
    {
      key: 'severity_score',
      label: 'Severity Score (Ws)',
      sortable: true,
      mono: true,
      render: (val) => val !== undefined ? Number(val).toFixed(2) : '0.00'
    },
    {
      key: 'recency_score',
      label: 'Recency Score (Wr)',
      sortable: true,
      mono: true,
      render: (val) => val !== undefined ? Number(val).toFixed(2) : '0.00'
    },
    {
      key: 'priority_score',
      label: 'Final Priority Score',
      sortable: true,
      render: (val, row) => {
        const score = Number(val ?? row.score ?? 0);
        return (
          <span style={{
            fontFamily: 'JetBrains Mono, monospace',
            fontWeight: 700,
            fontSize: '0.9rem',
            color: getPriorityColor(score)
          }}>
            {score.toFixed(2)} / 100
          </span>
        );
      }
    },
    {
      key: 'badge',
      label: 'Priority Tier',
      sortable: false,
      render: (_, row, idx) => {
        const score = Number(row.priority_score ?? row.score ?? 0);
        const rank = row.rank ?? row.priority_rank ?? idx + 1;
        return <PriorityBadge score={score} rank={rank} />;
      }
    },
    {
      key: 'action',
      label: 'Dispatch Route',
      sortable: false,
      render: (_, row) => (
        <button
          onClick={() => navigate('/routing', { state: { targetHotspot: row } })}
          className="btn btn-outline btn-sm"
          style={{ padding: '3px 8px', fontSize: '0.72rem', display: 'flex', alignItems: 'center', gap: '4px' }}
          title={`Plan road patrol route to ${row.area || 'this hotspot'}`}
        >
          <Navigation size={12} color="var(--teal-400)" />
          Route Patrol
        </button>
      )
    }
  ], [navigate]);

  // Map Markers: Hotspots colored by Priority with Actual Area Names
  const mapMarkers = useMemo(() => {
    return priorities.map((p, idx) => {
      const lat = Number(p.center_lat ?? p.center_latitude ?? p.latitude ?? p.lat);
      const lng = Number(p.center_lon ?? p.center_longitude ?? p.longitude ?? p.lng ?? p.lon);
      if (isNaN(lat) || isNaN(lng)) return null;

      const score = Number(p.priority_score ?? p.score ?? 0);
      const rank = p.rank ?? p.priority_rank ?? idx + 1;
      const color = getPriorityColor(score);
      const areaName = p.area || `Hotspot #${p.cluster_id ?? idx + 1}`;

      return {
        id: `priority-spot-${idx}`,
        lat,
        lng,
        color,
        radius: Math.max(8, Math.min(16, 9 + Math.round((score / 100) * 8))),
        borderColor: '#ffffff',
        borderWeight: 2,
        fillOpacity: 0.9,
        title: `Priority #${rank}: ${areaName}`,
        popup: (
          <div>
            <div className="map-popup-header">
              <span>#{rank} {areaName}</span>
            </div>
            <div className="map-popup-row">
              <span className="map-popup-label">Priority Score:</span>
              <span className="map-popup-val" style={{ color, fontWeight: 700 }}>{score.toFixed(2)} / 100</span>
            </div>
            <div className="map-popup-row">
              <span className="map-popup-label">Priority Tier:</span>
              <span className="map-popup-val" style={{ color, fontWeight: 600 }}>{p.priority_level || 'High'}</span>
            </div>
            <div className="map-popup-row">
              <span className="map-popup-label">Total Incidents:</span>
              <span className="map-popup-val">{formatNumber(p.incident_count ?? 'N/A')}</span>
            </div>
            <div className="map-popup-row">
              <span className="map-popup-label">Avg Severity:</span>
              <span className="map-popup-val">{Number(p.avg_severity ?? 3).toFixed(2)} / 5.0</span>
            </div>
            {p.most_common_crime && (
              <div className="map-popup-row">
                <span className="map-popup-label">Primary Crime:</span>
                <span className="map-popup-val">{p.most_common_crime}</span>
              </div>
            )}
            <div style={{ marginTop: '8px' }}>
              <button
                onClick={() => navigate('/routing', { state: { targetHotspot: p } })}
                className="btn btn-teal btn-sm"
                style={{ width: '100%', fontSize: '0.72rem', padding: '4px 8px' }}
              >
                Plan Patrol Route to Here
              </button>
            </div>
          </div>
        )
      };
    }).filter(Boolean);
  }, [priorities, navigate]);

  // Chart Data: Priority scores with Actual Geographical Area Names
  const chartData = useMemo(() => {
    return priorities.slice(0, 8).map((p, idx) => {
      const score = Number(p.priority_score ?? p.score ?? 0);
      const rank = p.rank ?? p.priority_rank ?? idx + 1;
      const areaName = p.area || `Hotspot #${p.cluster_id ?? idx + 1}`;
      return {
        name: `#${rank} ${areaName.replace('Delhi - ', '')}`,
        fullName: `#${rank} ${areaName}`,
        score: parseFloat(score.toFixed(2)),
        fill: getPriorityColor(score),
        tier: p.priority_level || 'Standard',
        incidents: p.incident_count
      };
    });
  }, [priorities]);

  return (
    <div>
      {/* Page Header */}
      <div className="page-header">
        <h1>
          <BarChart3 size={28} color="var(--primary-400)" />
          Priority Areas & Resource Allocation
        </h1>
        <p>
          Rank high-risk clusters via a multi-criterion weighted formula and Max-Heap priority queue to schedule emergency response deployment.
        </p>
      </div>

      {error && <ErrorMessage message={error} onRetry={loadPriorities} />}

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

      {/* Top Configuration & Formula Grid */}
      <div className="split-layout split-layout-sidebar-main">
        {/* Weight Configuration Panel */}
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sliders size={18} color="var(--teal-400)" />
              <span>Weight Calibration</span>
            </div>
            <button
              onClick={handleResetDefaults}
              className="btn btn-outline btn-sm"
              title="Reset weights to default values"
            >
              <RotateCcw size={12} />
              Reset
            </button>
          </div>

          {/* Frequency Weight Slider */}
          <div className="form-group">
            <div className="form-label">
              <span>Incident Frequency Weight (w_f)</span>
              <span style={{ color: 'var(--teal-400)', fontFamily: 'JetBrains Mono, monospace' }}>
                {freqWeight.toFixed(2)}
              </span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={freqWeight}
              onChange={(e) => setFreqWeight(parseFloat(e.target.value))}
            />
          </div>

          {/* Severity Weight Slider */}
          <div className="form-group">
            <div className="form-label">
              <span>Severity Index Weight (w_s)</span>
              <span style={{ color: 'var(--primary-400)', fontFamily: 'JetBrains Mono, monospace' }}>
                {sevWeight.toFixed(2)}
              </span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={sevWeight}
              onChange={(e) => setSevWeight(parseFloat(e.target.value))}
            />
          </div>

          {/* Recency Weight Slider */}
          <div className="form-group">
            <div className="form-label">
              <span>Temporal Recency Weight (w_r)</span>
              <span style={{ color: '#f59e0b', fontFamily: 'JetBrains Mono, monospace' }}>
                {recWeight.toFixed(2)}
              </span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={recWeight}
              onChange={(e) => setRecWeight(parseFloat(e.target.value))}
            />
          </div>

          {/* Weight Sum Validation Display */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '10px 14px',
            background: isValidSum ? 'rgba(16, 185, 129, 0.08)' : 'rgba(239, 68, 68, 0.1)',
            border: `1px solid ${isValidSum ? 'rgba(16, 185, 129, 0.3)' : 'rgba(239, 68, 68, 0.3)'}`,
            borderRadius: 'var(--radius-md)',
            marginBottom: '16px'
          }}>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              Weight Sum (Must equal 1.0):
            </span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{
                fontFamily: 'JetBrains Mono, monospace',
                fontWeight: 700,
                fontSize: '0.9rem',
                color: isValidSum ? '#34d399' : '#f87171'
              }}>
                {sumWeights.toFixed(2)}
              </span>
              {!isValidSum && (
                <button
                  onClick={handleNormalize}
                  className="btn btn-sm btn-outline"
                  style={{ fontSize: '0.7rem', padding: '2px 6px' }}
                >
                  Normalize
                </button>
              )}
            </div>
          </div>

          {/* Action Button */}
          <button
            onClick={handleCalculate}
            disabled={!isValidSum || loading}
            className="btn btn-primary"
            style={{ width: '100%' }}
          >
            <TrendingUp size={16} />
            Calculate Priorities
          </button>
        </div>

        {/* Formula Explanation Card */}
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sparkles size={18} color="var(--primary-400)" />
              <span>Priority Scoring Mathematical Model</span>
            </div>
          </div>

          <div style={{
            background: 'var(--bg-input)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '16px',
            fontFamily: 'JetBrains Mono, monospace',
            fontSize: '0.875rem',
            color: 'var(--teal-400)',
            marginBottom: '14px',
            lineHeight: 1.5
          }}>
            Priority_Score = (w_f × Freq_Score) + (w_s × Sev_Score) + (w_r × Rec_Score)
          </div>

          <p style={{ fontSize: '0.825rem', color: 'var(--text-secondary)', lineHeight: 1.6, margin: '0 0 12px 0' }}>
            Where each component is normalized between 0.0 and 1.0:
          </p>

          <ul style={{ paddingLeft: '20px', fontSize: '0.8125rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
            <li>
              <strong>Freq_Score (Frequency):</strong> Normalized ratio of incidents in the cluster relative to the maximum observed cluster size.
            </li>
            <li>
              <strong>Sev_Score (Severity):</strong> Mean severity rating (scale 1 to 5) divided by maximum scale 5.0.
            </li>
            <li>
              <strong>Rec_Score (Recency):</strong> Exponential time decay factor giving higher weights to incidents occurring in recent weeks.
            </li>
            <li>
              <strong>Max Heap Queue:</strong> Hotspots are inserted into a binary max heap. The top critical zones can be popped in <code style={{ color: 'var(--primary-400)' }}>O(log k)</code> time.
            </li>
          </ul>

          <div className="notice-box notice-teal" style={{ margin: '14px 0 0 0' }}>
            <Info size={16} color="var(--teal-400)" style={{ flexShrink: 0 }} />
            <span>
              Weights are fully configurable depending on tactical doctrine. If violent emergencies take precedence, increase the Severity weight (w_s).
            </span>
          </div>
        </div>
      </div>

      {/* Map & Chart Split Row */}
      <div className="split-layout split-layout-half" style={{ marginTop: '24px' }}>
        {/* Priority Map */}
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <MapPin size={18} color="var(--teal-400)" />
              <span>Priority Zonal Map</span>
            </div>
            <div style={{ display: 'flex', gap: '8px', fontSize: '0.7rem' }}>
              <span style={{ color: '#ef4444' }}>● Critical</span>
              <span style={{ color: '#f97316' }}>● High</span>
              <span style={{ color: '#eab308' }}>● Medium</span>
              <span style={{ color: '#10b981' }}>● Low</span>
            </div>
          </div>

          <MapView
            center={DEFAULT_MAP_CENTER}
            zoom={12}
            markers={mapMarkers}
            height="380px"
          />
        </div>

        {/* Priority Score Bar Chart */}
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <BarChart3 size={18} color="var(--primary-400)" />
              <span>Top Ranked Priority Scores</span>
            </div>
          </div>

          <div style={{ height: '380px', width: '100%', paddingTop: '10px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 10, right: 10, left: -10, bottom: 40 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2dbcf" vertical={false} />
                <XAxis dataKey="name" stroke="#64748b" fontSize={10} angle={-25} textAnchor="end" interval={0} />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} />
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div style={{
                          backgroundColor: '#ffffff',
                          border: '1px solid #e2dbcf',
                          borderRadius: '8px',
                          padding: '10px 14px',
                          fontSize: '0.8rem',
                          color: '#1e293b',
                          boxShadow: '0 4px 12px rgba(60, 48, 32, 0.08)'
                        }}>
                          <div style={{ fontWeight: 700, color: data.fill, marginBottom: '4px' }}>
                            {data.fullName || data.name}
                          </div>
                          <div>Priority Score: <strong>{data.score} / 100</strong></div>
                          <div>Classification: <strong style={{ color: data.fill }}>{data.tier}</strong></div>
                          {data.incidents && <div>Incidents: <strong>{formatNumber(data.incidents)}</strong></div>}
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar dataKey="score" radius={[4, 4, 0, 0]}>
                  {chartData.map((entry, index) => (
                    <Cell key={`p-cell-${index}`} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Priority Table */}
      <div style={{ marginTop: '24px' }}>
        <div className="page-header" style={{ marginBottom: '16px' }}>
          <h3>Ranked Priority Area Schedule</h3>
          <p>Sorted hierarchy of high-priority operational zones extracted from the Max-Heap structure.</p>
        </div>

        {loading ? (
          <LoadingSpinner message="Calculating weighted priority scores across cluster cores..." />
        ) : (
          <DataTable
            columns={columns}
            data={priorities}
            emptyMessage="No priority areas computed yet. Click 'Calculate Priorities' to run the evaluation."
            pageSize={10}
          />
        )}
      </div>
    </div>
  );
}
