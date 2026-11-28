import React, { useState } from 'react';
import { ArrowRight, Navigation, CheckCircle2, Clock, MapPin, Gauge, ChevronDown, ChevronUp, Compass } from 'lucide-react';
import { formatNumber } from '../utils/formatters';

export default function RouteSummary({
  path = [],
  totalCost,
  durationMin,
  message,
  nodeMap,
  steps = [],
  orderedStops = [],
  legs = [],
  engine = "OSRM",
  routeTitle = "Optimal Patrol Route Solution"
}) {
  const [showSteps, setShowSteps] = useState(false);
  const hasPath = Array.isArray(path) && path.length > 0;
  const hasOrderedStops = Array.isArray(orderedStops) && orderedStops.length > 0;

  const getNodeInfo = (node) => {
    const id = typeof node === 'object' ? String(node.id ?? node.node_id ?? node.name) : String(node);
    if (nodeMap && nodeMap.has(id)) {
      return nodeMap.get(id);
    }
    return { id, name: typeof node === 'object' ? (node.name || `Stop ${id}`) : `Node ${id}` };
  };

  const getNodeLabel = (node) => {
    if (typeof node === 'object' && node.name) return node.name;
    const info = getNodeInfo(node);
    return info && info.name ? `${info.id}: ${info.name}` : `Node ${node}`;
  };

  const costVal = typeof totalCost === 'number' ? totalCost : (totalCost ? parseFloat(totalCost) : null);
  // Estimate patrol response time based on durationMin or 45 km/h urban patrol speed
  const estMinutes = durationMin != null
    ? Math.max(1, Math.round(Number(durationMin)))
    : (costVal != null ? Math.max(1, Math.round((costVal / 42) * 60)) : null);

  const waypointsCount = hasOrderedStops ? orderedStops.length : (hasPath ? path.length : 0);

  return (
    <div className="route-summary-card">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '8px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary-600)', fontWeight: 600 }}>
          <Navigation size={18} />
          <span>{routeTitle}</span>
          {engine && (
            <span style={{
              fontSize: '0.7rem',
              padding: '2px 8px',
              borderRadius: 'var(--radius-full)',
              background: 'var(--primary-100)',
              color: 'var(--primary-700)',
              border: '1px solid var(--primary-200)'
            }}>
              {engine}
            </span>
          )}
        </div>
        {costVal != null && (
          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '8px',
            background: 'var(--primary-100)',
            border: '1px solid var(--primary-200)',
            borderRadius: 'var(--radius-full)',
            padding: '5px 14px',
            color: 'var(--primary-700)',
            fontFamily: 'JetBrains Mono, monospace',
            fontWeight: 600,
            fontSize: '0.85rem'
          }}>
            <span>Road Distance:</span>
            <span>{formatNumber(costVal, 1)} km</span>
          </div>
        )}
      </div>

      {/* Metrics Row */}
      {(hasPath || hasOrderedStops) && costVal != null && (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
          gap: '12px',
          marginBottom: '16px'
        }}>
          <div style={{
            background: 'var(--bg-input)',
            padding: '10px 14px',
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            gap: '10px'
          }}>
            <Gauge size={20} color="var(--primary-600)" />
            <div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Actual Road Distance</div>
              <div style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-primary)' }}>{formatNumber(costVal, 1)} km</div>
            </div>
          </div>

          <div style={{
            background: 'var(--bg-input)',
            padding: '10px 14px',
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            gap: '10px'
          }}>
            <Clock size={20} color="var(--primary-500)" />
            <div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Est. Travel Time</div>
              <div style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-primary)' }}>~{estMinutes} mins</div>
            </div>
          </div>

          <div style={{
            background: 'var(--bg-input)',
            padding: '10px 14px',
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--border-subtle)',
            display: 'flex',
            alignItems: 'center',
            gap: '10px'
          }}>
            <MapPin size={20} color="#16a34a" />
            <div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Patrol Stops / Waypoints</div>
              <div style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-primary)' }}>{waypointsCount} Locations</div>
            </div>
          </div>
        </div>
      )}

      {message && (
        <div style={{
          fontSize: '0.8125rem',
          color: 'var(--text-secondary)',
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          marginBottom: '14px'
        }}>
          <CheckCircle2 size={15} color="var(--teal-400)" />
          <span>{message}</span>
        </div>
      )}

      {/* Ordered Stops Sequence (for Patrol Route) */}
      {hasOrderedStops && (
        <div style={{ marginBottom: '14px' }}>
          <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', color: 'var(--text-muted)', letterSpacing: '0.05em', marginBottom: '8px' }}>
            Optimized Hotspot Visit Order
          </div>
          <div className="route-steps-container">
            {orderedStops.map((stop, index) => (
              <React.Fragment key={index}>
                <span
                  className="route-node-pill"
                  title={`Stop #${index + 1}: ${stop.name}`}
                  style={{
                    padding: '5px 12px',
                    borderColor: index === 0 ? '#16a34a' : index === orderedStops.length - 1 ? '#dc2626' : 'var(--primary-500)'
                  }}
                >
                  <span style={{
                    display: 'inline-block',
                    width: '6px',
                    height: '6px',
                    borderRadius: '50%',
                    backgroundColor: index === 0 ? '#16a34a' : index === orderedStops.length - 1 ? '#dc2626' : 'var(--primary-500)',
                    marginRight: '6px'
                  }} />
                  #{index + 1} {stop.name}
                  {stop.priority_level && (
                    <span style={{ marginLeft: '6px', fontSize: '0.68rem', opacity: 0.8 }}>({stop.priority_level})</span>
                  )}
                </span>
                {index < orderedStops.length - 1 && (
                  <ArrowRight size={14} className="route-arrow" />
                )}
              </React.Fragment>
            ))}
          </div>
        </div>
      )}

      {/* Traversal Sequence for Graph / Dijkstra */}
      {!hasOrderedStops && hasPath && (
        <div style={{ marginBottom: '14px' }}>
          <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', color: 'var(--text-muted)', letterSpacing: '0.05em', marginBottom: '8px' }}>
            Waypoint Traversal Sequence
          </div>
          <div className="route-steps-container">
            {path.map((node, index) => (
              <React.Fragment key={index}>
                <span
                  className="route-node-pill"
                  title={`Waypoint #${index + 1}`}
                  style={{
                    padding: '5px 12px',
                    borderColor: index === 0 ? '#16a34a' : index === path.length - 1 ? '#dc2626' : 'var(--primary-500)'
                  }}
                >
                  <span style={{
                    display: 'inline-block',
                    width: '6px',
                    height: '6px',
                    borderRadius: '50%',
                    backgroundColor: index === 0 ? '#16a34a' : index === path.length - 1 ? '#dc2626' : 'var(--primary-500)',
                    marginRight: '6px'
                  }} />
                  {getNodeLabel(node)}
                </span>
                {index < path.length - 1 && (
                  <ArrowRight size={14} className="route-arrow" />
                )}
              </React.Fragment>
            ))}
          </div>
        </div>
      )}

      {/* Turn-by-Turn Steps Accordion */}
      {steps && steps.length > 0 && (
        <div style={{ marginTop: '12px', borderTop: '1px solid var(--border-subtle)', paddingTop: '12px' }}>
          <button
            onClick={() => setShowSteps(prev => !prev)}
            className="btn btn-outline btn-sm"
            style={{ width: '100%', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
          >
            <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Compass size={14} />
              Turn-by-Turn Road Instructions ({steps.length} segments)
            </span>
            {showSteps ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>

          {showSteps && (
            <div style={{
              maxHeight: '220px',
              overflowY: 'auto',
              marginTop: '10px',
              display: 'flex',
              flexDirection: 'column',
              gap: '6px',
              background: 'var(--bg-input)',
              padding: '10px',
              borderRadius: 'var(--radius-md)',
              border: '1px solid var(--border-subtle)'
            }}>
              {steps.map((st, sIdx) => (
                <div key={sIdx} style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  fontSize: '0.78rem',
                  padding: '4px 6px',
                  borderBottom: sIdx < steps.length - 1 ? '1px solid rgba(255,255,255,0.05)' : 'none'
                }}>
                  <span style={{ color: 'var(--text-secondary)' }}>
                    <strong style={{ color: 'var(--teal-400)', marginRight: '6px' }}>{sIdx + 1}.</strong>
                    {st.instruction}
                  </span>
                  <span style={{ color: 'var(--text-muted)', fontFamily: 'JetBrains Mono, monospace', flexShrink: 0, marginLeft: '10px' }}>
                    {st.distance_km} km
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Patrol Legs Accordion */}
      {legs && legs.length > 0 && (
        <div style={{ marginTop: '10px' }}>
          <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', color: 'var(--text-muted)', letterSpacing: '0.05em', marginBottom: '8px' }}>
            Patrol Corridor Legs
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {legs.map((leg, lIdx) => (
              <div key={lIdx} style={{
                background: 'var(--bg-input)',
                padding: '8px 12px',
                borderRadius: 'var(--radius-md)',
                border: '1px solid var(--border-subtle)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                fontSize: '0.8rem'
              }}>
                <span style={{ color: 'var(--text-secondary)' }}>
                  <strong>Leg {lIdx + 1}:</strong> {leg.from} → {leg.to}
                </span>
                <span style={{ color: 'var(--teal-400)', fontFamily: 'JetBrains Mono, monospace', fontWeight: 600 }}>
                  {leg.distance_km} km (~{leg.duration_min} min)
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
