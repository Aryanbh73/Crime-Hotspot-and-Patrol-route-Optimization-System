import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { useLocation } from 'react-router-dom';
import {
  Route,
  Navigation,
  Compass,
  AlertTriangle,
  RefreshCw,
  GitFork,
  CornerDownRight,
  CheckCircle2,
  MapPin,
  Car,
  Shield,
  Layers,
  ArrowRight,
  Plus,
  Trash2,
  RotateCcw,
  Share2
} from 'lucide-react';

import MapView from '../components/MapView';
import RouteSummary from '../components/RouteSummary';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';

import {
  getNodes,
  findShortestPath,
  getBfsTraversal,
  getDfsTraversal,
  getRoadRoute,
  getPatrolRoute,
  getRoutingLocations
} from '../services/routingService';
import { formatNumber, formatCoordinate, getPriorityColor } from '../utils/formatters';
import { DEFAULT_MAP_CENTER } from '../utils/constants';

export default function RouteOptimization() {
  const location = useLocation();

  // Mode: 'road' (OSRM Shortest Road Route) | 'patrol' (Multi-stop Patrol Route) | 'graph' (Graph Dijkstra/BFS/DFS)
  const [routeMode, setRouteMode] = useState('road');

  // Unified routing locations (Priority Hotspots + Police Stations)
  const [locations, setLocations] = useState([]);

  // Mode A: Shortest Road Route state
  const [startLocId, setStartLocId] = useState('');
  const [destLocId, setDestLocId] = useState('');
  const [roadRouteData, setRoadRouteData] = useState(null);

  // Mode B: Multi-stop Patrol Route state
  const [patrolStartId, setPatrolStartId] = useState('');
  const [selectedPatrolStops, setSelectedPatrolStops] = useState([]);
  const [roundtrip, setRoundtrip] = useState(true);
  const [patrolRouteData, setPatrolRouteData] = useState(null);

  // Mode C: Illustrative Graph state
  const [nodesList, setNodesList] = useState([]);
  const [edgesList, setEdgesList] = useState([]);
  const [networkInfo, setNetworkInfo] = useState({ nodeCount: 0, edgeCount: 0 });
  const [sourceNode, setSourceNode] = useState('A');
  const [destNode, setDestNode] = useState('T');
  const [shortestPathData, setShortestPathData] = useState(null);
  const [bfsData, setBfsData] = useState(null);
  const [dfsData, setDfsData] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [networkError, setNetworkError] = useState(null);

  // Load routing locations and graph network
  const loadInitialData = useCallback(async () => {
    setLoading(true);
    setNetworkError(null);
    try {
      const [locsRes, nodesRes] = await Promise.allSettled([
        getRoutingLocations(),
        getNodes()
      ]);

      let locList = [];
      if (locsRes.status === 'fulfilled' && locsRes.value) {
        locList = Array.isArray(locsRes.value) ? locsRes.value : [];
        setLocations(locList);

        if (locList.length >= 2) {
          // Default start: Delhi Central HQ or first station
          const defaultStart = locList.find(l => l.id === 'node_A' || l.name.includes('Central')) || locList[0];
          // Default dest: top priority hotspot
          const defaultDest = locList.find(l => l.type === 'hotspot') || locList[1];

          setStartLocId(defaultStart.id);
          setDestLocId(defaultDest.id);

          setPatrolStartId(defaultStart.id);
          // Preselect top 3 priority hotspots for patrol
          const topHotspots = locList.filter(l => l.type === 'hotspot').slice(0, 3);
          setSelectedPatrolStops(topHotspots.map(h => h.id));
        }
      }

      if (nodesRes.status === 'fulfilled' && nodesRes.value) {
        const data = nodesRes.value;
        const nodes = Array.isArray(data.nodes) ? data.nodes : [];
        const edges = Array.isArray(data.edges) ? data.edges : [];
        setNodesList(nodes);
        setEdgesList(edges);
        setNetworkInfo({
          nodeCount: data.total_nodes ?? nodes.length,
          edgeCount: data.total_edges ?? edges.length
        });
      }

      // Check if navigated from PriorityAreas with a pre-selected target hotspot
      if (location.state?.targetHotspot) {
        const target = location.state.targetHotspot;
        const matchingLoc = locList.find(l =>
          l.id === `hotspot_${target.cluster_id}` ||
          l.name.includes(target.area) ||
          (l.latitude === target.center_lat && l.longitude === target.center_lon)
        );
        if (matchingLoc) {
          setDestLocId(matchingLoc.id);
          setRouteMode('road');
        }
      }
    } catch (err) {
      setNetworkError(err.userMessage || err.message || 'Error initializing routing locations');
    } finally {
      setLoading(false);
    }
  }, [location.state]);

  useEffect(() => {
    loadInitialData();
  }, [loadInitialData]);

  // Quick lookup maps
  const locationMap = useMemo(() => {
    const map = new Map();
    locations.forEach(loc => map.set(loc.id, loc));
    return map;
  }, [locations]);

  const nodeMap = useMemo(() => {
    const map = new Map();
    nodesList.forEach((n) => {
      const id = String(n.id ?? n.node_id);
      const lat = Number(n.latitude ?? n.lat);
      const lng = Number(n.longitude ?? n.lng ?? n.lon);
      map.set(id, { ...n, lat, lng });
    });
    return map;
  }, [nodesList]);

  // Mode A: Calculate Road-Following Route (OSRM)
  const handleCalculateRoadRoute = async () => {
    const startLoc = locationMap.get(startLocId);
    const destLoc = locationMap.get(destLocId);

    if (!startLoc || !destLoc) {
      setError('Please select both a valid origin and destination.');
      return;
    }

    if (startLoc.id === destLoc.id) {
      setError('Origin and destination cannot be identical.');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const res = await getRoadRoute({
        start_lat: startLoc.latitude,
        start_lon: startLoc.longitude,
        end_lat: destLoc.latitude,
        end_lon: destLoc.longitude,
        start_name: startLoc.name,
        end_name: destLoc.name
      });

      if (res && res.success) {
        setRoadRouteData(res);
      } else {
        throw new Error(res?.error || 'Route calculation failed.');
      }
    } catch (err) {
      setError(err.userMessage || err.message || 'Unable to compute road route between selected coordinates.');
    } finally {
      setLoading(false);
    }
  };

  // Mode B: Calculate Multi-stop Patrol Route (OSRM Trip TSP)
  const handleCalculatePatrolRoute = async () => {
    const startLoc = locationMap.get(patrolStartId);
    if (!startLoc) {
      setError('Please select a starting patrol base.');
      return;
    }

    if (selectedPatrolStops.length === 0) {
      setError('Please select at least one priority hotspot to patrol.');
      return;
    }

    // Build ordered stops list starting with base
    const stopsPayload = [
      {
        id: startLoc.id,
        name: startLoc.name,
        lat: startLoc.latitude,
        lon: startLoc.longitude,
        priority_level: startLoc.priority_level || 'Station'
      }
    ];

    selectedPatrolStops.forEach(id => {
      if (id !== startLoc.id) {
        const loc = locationMap.get(id);
        if (loc) {
          stopsPayload.push({
            id: loc.id,
            name: loc.name,
            lat: loc.latitude,
            lon: loc.longitude,
            incident_count: loc.incident_count,
            avg_severity: loc.avg_severity,
            priority_level: loc.priority_level
          });
        }
      }
    });

    if (stopsPayload.length < 2) {
      setError('Please select at least one destination hotspot different from the start base.');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const res = await getPatrolRoute({
        stops: stopsPayload,
        roundtrip: roundtrip
      });

      if (res && res.success) {
        setPatrolRouteData(res);
      } else {
        throw new Error(res?.error || 'Patrol route optimization failed.');
      }
    } catch (err) {
      setError(err.userMessage || err.message || 'Failed to optimize multi-stop patrol route.');
    } finally {
      setLoading(false);
    }
  };

  // Toggle Hotspot in Patrol Stops selection
  const togglePatrolStop = (hotspotId) => {
    setSelectedPatrolStops(prev => {
      if (prev.includes(hotspotId)) {
        return prev.filter(id => id !== hotspotId);
      } else {
        return [...prev, hotspotId];
      }
    });
  };

  // Select All Priority Hotspots for Patrol
  const handleSelectAllHotspots = () => {
    const allHotspots = locations.filter(l => l.type === 'hotspot').map(l => l.id);
    setSelectedPatrolStops(allHotspots);
  };

  // Mode C: Graph Dijkstra & Traversals
  const handleFindGraphShortestPath = async () => {
    if (!sourceNode || !destNode) return;
    setLoading(true);
    setError(null);
    setBfsData(null);
    setDfsData(null);

    try {
      const res = await findShortestPath(sourceNode, destNode);
      const path = res.path || res.route || res.nodes || [];
      const cost = res.total_cost ?? res.cost ?? res.distance ?? res.weight;
      const message = res.message || (path.length > 0 ? `Optimal path found between Node ${sourceNode} and Node ${destNode}` : 'No path exists between nodes');

      setShortestPathData({ path, totalCost: cost, message });
    } catch (err) {
      setError(err.userMessage || err.message || `No valid route found connecting ${sourceNode} to ${destNode}.`);
    } finally {
      setLoading(false);
    }
  };

  const handleRunBFS = async () => {
    if (!sourceNode) return;
    setLoading(true);
    setError(null);
    try {
      const res = await getBfsTraversal(sourceNode);
      const traversal = res.traversal || res.order || res.path || [];
      setBfsData({ start: sourceNode, order: traversal, visitedCount: traversal.length });
    } catch (err) {
      setError(err.userMessage || err.message || `BFS traversal failed for node ${sourceNode}`);
    } finally {
      setLoading(false);
    }
  };

  const handleRunDFS = async () => {
    if (!sourceNode) return;
    setLoading(true);
    setError(null);
    try {
      const res = await getDfsTraversal(sourceNode);
      const traversal = res.traversal || res.order || res.path || [];
      setDfsData({ start: sourceNode, order: traversal, visitedCount: traversal.length });
    } catch (err) {
      setError(err.userMessage || err.message || `DFS traversal failed for node ${sourceNode}`);
    } finally {
      setLoading(false);
    }
  };

  // Active Map Polylines (Road Route, Patrol Route, or Graph)
  const mapPaths = useMemo(() => {
    const paths = [];

    if (routeMode === 'road' && roadRouteData?.geometry && roadRouteData.geometry.length > 1) {
      paths.push({
        points: roadRouteData.geometry,
        color: '#0284c7', // Radiant light blue road polyline
        weight: 5
      });
    } else if (routeMode === 'patrol' && patrolRouteData?.geometry && patrolRouteData.geometry.length > 1) {
      paths.push({
        points: patrolRouteData.geometry,
        color: '#0ea5e9', // Blue road polyline for patrol tour
        weight: 5
      });
    } else if (routeMode === 'graph') {
      // Render underlying graph edges
      edgesList.forEach((edge) => {
        const uId = String(edge.source ?? edge.from ?? edge.u);
        const vId = String(edge.target ?? edge.to ?? edge.v);
        const uNode = nodeMap.get(uId);
        const vNode = nodeMap.get(vId);
        if (uNode && vNode && !isNaN(uNode.lat) && !isNaN(vNode.lat)) {
          paths.push({
            points: [[uNode.lat, uNode.lng], [vNode.lat, vNode.lng]],
            color: '#94a3b8',
            weight: 2
          });
        }
      });
      // Graph shortest path
      if (shortestPathData?.path && shortestPathData.path.length > 1) {
        const pathCoords = [];
        shortestPathData.path.forEach((nodeId) => {
          const n = nodeMap.get(String(nodeId));
          if (n && !isNaN(n.lat) && !isNaN(n.lng)) {
            pathCoords.push([n.lat, n.lng]);
          }
        });
        if (pathCoords.length > 1) {
          paths.push({
            points: pathCoords,
            color: '#0284c7',
            weight: 5
          });
        }
      }
    }

    return paths;
  }, [routeMode, roadRouteData, patrolRouteData, edgesList, nodeMap, shortestPathData]);

  // Active Map Markers
  const mapMarkers = useMemo(() => {
    const markers = [];

    if (routeMode === 'road') {
      const startLoc = locationMap.get(startLocId);
      const destLoc = locationMap.get(destLocId);

      // Plot all priority hotspots with subtle markers
      locations.forEach(loc => {
        const isStart = startLoc?.id === loc.id;
        const isDest = destLoc?.id === loc.id;
        if (!isStart && !isDest) {
          markers.push({
            id: `loc-${loc.id}`,
            lat: loc.latitude,
            lng: loc.longitude,
            color: loc.type === 'hotspot' ? getPriorityColor(loc.priority_score) : '#64748b',
            radius: 6,
            fillOpacity: 0.6,
            title: loc.name,
            popup: (
              <div>
                <div className="map-popup-header"><span>{loc.name}</span></div>
                {loc.incident_count && <div className="map-popup-row"><span className="map-popup-label">Incidents:</span><span className="map-popup-val">{loc.incident_count}</span></div>}
                {loc.priority_level && <div className="map-popup-row"><span className="map-popup-label">Tier:</span><span className="map-popup-val">{loc.priority_level}</span></div>}
              </div>
            )
          });
        }
      });

      // Highlight Start Marker (Green)
      if (startLoc) {
        markers.push({
          id: 'start-marker',
          lat: startLoc.latitude,
          lng: startLoc.longitude,
          color: '#10b981',
          borderColor: '#ffffff',
          borderWeight: 3,
          radius: 12,
          fillOpacity: 1,
          title: `ORIGIN: ${startLoc.name}`,
          popup: (
            <div>
              <div className="map-popup-header" style={{ color: '#10b981' }}><span>Route Origin</span></div>
              <div className="map-popup-row"><span className="map-popup-label">Location:</span><span className="map-popup-val">{startLoc.name}</span></div>
              <div className="map-popup-row"><span className="map-popup-label">Coordinates:</span><span className="map-popup-val">{formatCoordinate(startLoc.latitude)}, {formatCoordinate(startLoc.longitude)}</span></div>
            </div>
          )
        });
      }

      // Highlight Destination Marker (Red)
      if (destLoc) {
        markers.push({
          id: 'dest-marker',
          lat: destLoc.latitude,
          lng: destLoc.longitude,
          color: '#ef4444',
          borderColor: '#ffffff',
          borderWeight: 3,
          radius: 12,
          fillOpacity: 1,
          title: `DESTINATION: ${destLoc.name}`,
          popup: (
            <div>
              <div className="map-popup-header" style={{ color: '#ef4444' }}><span>Route Destination</span></div>
              <div className="map-popup-row"><span className="map-popup-label">Location:</span><span className="map-popup-val">{destLoc.name}</span></div>
              {destLoc.incident_count && <div className="map-popup-row"><span className="map-popup-label">Incidents:</span><span className="map-popup-val">{destLoc.incident_count}</span></div>}
              {destLoc.avg_severity && <div className="map-popup-row"><span className="map-popup-label">Avg Severity:</span><span className="map-popup-val">{destLoc.avg_severity} / 5.0</span></div>}
              {destLoc.priority_level && <div className="map-popup-row"><span className="map-popup-label">Classification:</span><span className="map-popup-val">{destLoc.priority_level}</span></div>}
            </div>
          )
        });
      }
    } else if (routeMode === 'patrol') {
      // Display patrol stops
      const startLoc = locationMap.get(patrolStartId);

      // Base marker
      if (startLoc) {
        markers.push({
          id: 'patrol-base',
          lat: startLoc.latitude,
          lng: startLoc.longitude,
          color: '#10b981',
          borderColor: '#ffffff',
          borderWeight: 3,
          radius: 12,
          fillOpacity: 1,
          title: `PATROL BASE: ${startLoc.name}`,
          popup: <div><div className="map-popup-header"><span>Patrol Base</span></div><div>{startLoc.name}</div></div>
        });
      }

      // Selected waypoints
      selectedPatrolStops.forEach((id, idx) => {
        const loc = locationMap.get(id);
        if (loc && loc.id !== patrolStartId) {
          const isOrdered = patrolRouteData?.ordered_stops?.find(s => s.name === loc.name);
          const orderNum = isOrdered ? isOrdered.visit_order : idx + 1;
          markers.push({
            id: `patrol-stop-${loc.id}`,
            lat: loc.latitude,
            lng: loc.longitude,
            color: '#38bdf8',
            borderColor: '#ffffff',
            borderWeight: 2.5,
            radius: 10,
            fillOpacity: 0.95,
            title: `Stop #${orderNum}: ${loc.name}`,
            popup: (
              <div>
                <div className="map-popup-header"><span>Stop #{orderNum}</span></div>
                <div className="map-popup-row"><span className="map-popup-label">Hotspot:</span><span className="map-popup-val">{loc.name}</span></div>
                {loc.incident_count && <div className="map-popup-row"><span className="map-popup-label">Incidents:</span><span className="map-popup-val">{loc.incident_count}</span></div>}
                {loc.priority_level && <div className="map-popup-row"><span className="map-popup-label">Priority Tier:</span><span className="map-popup-val">{loc.priority_level}</span></div>}
              </div>
            )
          });
        }
      });
    } else if (routeMode === 'graph') {
      // Graph nodes
      nodesList.forEach((node) => {
        const id = String(node.id ?? node.node_id);
        const lat = Number(node.latitude ?? node.lat);
        const lng = Number(node.longitude ?? node.lng ?? node.lon);
        if (isNaN(lat) || isNaN(lng)) return;

        const isSource = String(sourceNode) === id;
        const isDest = String(destNode) === id;
        const isInPath = shortestPathData?.path?.some(p => String(p) === id);

        let color = '#3b82f6';
        let radius = 6;
        let borderWeight = 1.5;

        if (isSource) {
          color = '#10b981';
          radius = 10;
          borderWeight = 3;
        } else if (isDest) {
          color = '#ef4444';
          radius = 10;
          borderWeight = 3;
        } else if (isInPath) {
          color = '#14b8a6';
          radius = 8;
          borderWeight = 2;
        }

        markers.push({
          id: `node-${id}`,
          lat,
          lng,
          color,
          radius,
          borderColor: '#ffffff',
          borderWeight,
          fillOpacity: 0.9,
          title: `Node ${id}: ${node.name || 'Junction'}`,
          popup: (
            <div>
              <div className="map-popup-header"><span>Node #{id}</span></div>
              <div className="map-popup-row"><span className="map-popup-label">Name:</span><span className="map-popup-val">{node.name || `Sector ${id}`}</span></div>
              <div className="map-popup-row"><span className="map-popup-label">Coords:</span><span className="map-popup-val">{formatCoordinate(lat)}, {formatCoordinate(lng)}</span></div>
            </div>
          )
        });
      });
    }

    return markers;
  }, [routeMode, locations, locationMap, startLocId, destLocId, patrolStartId, selectedPatrolStops, patrolRouteData, nodesList, sourceNode, destNode, shortestPathData]);

  return (
    <div>
      {/* Page Header */}
      <div className="page-header">
        <h1>
          <Route size={28} color="var(--teal-400)" />
          Patrol Route Optimization & Geospatial Navigation
        </h1>
        <p>
          Calculate shortest feasible patrol routes following real Delhi NCR roads via OpenStreetMap / OSRM and schedule multi-hotspot dispatch tours.
        </p>
      </div>

      {networkError && <ErrorMessage message={networkError} onRetry={loadInitialData} />}
      {error && <ErrorMessage message={error} onRetry={() => setError(null)} />}

      {/* Mode Selector Tabs */}
      <div style={{
        display: 'flex',
        gap: '8px',
        marginBottom: '20px',
        backgroundColor: 'var(--bg-card)',
        padding: '6px',
        borderRadius: 'var(--radius-lg)',
        border: '1px solid var(--border-subtle)',
        width: 'fit-content'
      }}>
        <button
          onClick={() => { setRouteMode('road'); setError(null); }}
          className={`btn btn-sm ${routeMode === 'road' ? 'btn-teal' : 'btn-outline'}`}
          style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
        >
          <Navigation size={14} />
          Point-to-Point Road Route (OSRM)
        </button>
        <button
          onClick={() => { setRouteMode('patrol'); setError(null); }}
          className={`btn btn-sm ${routeMode === 'patrol' ? 'btn-teal' : 'btn-outline'}`}
          style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
        >
          <Car size={14} />
          Multi-Hotspot Patrol Tour (TSP)
        </button>
        <button
          onClick={() => { setRouteMode('graph'); setError(null); }}
          className={`btn btn-sm ${routeMode === 'graph' ? 'btn-teal' : 'btn-outline'}`}
          style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
        >
          <Share2 size={14} />
          Network Graph Analysis (Dijkstra)
        </button>
      </div>

      {/* Main Split: Control Sidebar + Map */}
      <div className="split-layout split-layout-sidebar-main">
        {/* Controls Panel */}
        <div className="panel-card">
          {/* ========================================================= */}
          {/* MODE A: Shortest Road Route (OSRM) */}
          {/* ========================================================= */}
          {routeMode === 'road' && (
            <div>
              <div className="panel-card-title">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Navigation size={18} color="var(--teal-400)" />
                  <span>Road Route Parameters</span>
                </div>
                <button onClick={loadInitialData} className="btn btn-outline btn-sm" title="Refresh locations">
                  <RefreshCw size={12} />
                </button>
              </div>

              {/* Origin Dropdown */}
              <div className="form-group">
                <label className="form-label">
                  <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#10b981' }} />
                    Origin / Patrol Dispatch Base
                  </span>
                </label>
                <select
                  className="form-select"
                  value={startLocId}
                  onChange={(e) => setStartLocId(e.target.value)}
                >
                  <optgroup label="Police Dispatch Stations">
                    {locations.filter(l => l.type === 'station').map((loc) => (
                      <option key={`src-${loc.id}`} value={loc.id}>
                        {loc.name}
                      </option>
                    ))}
                  </optgroup>
                  <optgroup label="Priority Crime Hotspots">
                    {locations.filter(l => l.type === 'hotspot').map((loc) => (
                      <option key={`src-${loc.id}`} value={loc.id}>
                        {loc.name} {loc.priority_level ? `[${loc.priority_level}]` : ''}
                      </option>
                    ))}
                  </optgroup>
                </select>
              </div>

              {/* Destination Dropdown */}
              <div className="form-group">
                <label className="form-label">
                  <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#ef4444' }} />
                    Target Crime Hotspot
                  </span>
                </label>
                <select
                  className="form-select"
                  value={destLocId}
                  onChange={(e) => setDestLocId(e.target.value)}
                >
                  <optgroup label="Priority Crime Hotspots">
                    {locations.filter(l => l.type === 'hotspot').map((loc) => (
                      <option key={`dst-${loc.id}`} value={loc.id}>
                        {loc.name} {loc.priority_level ? `[${loc.priority_level}]` : ''} ({loc.incident_count || 0} incidents)
                      </option>
                    ))}
                  </optgroup>
                  <optgroup label="Police Stations / Interchanges">
                    {locations.filter(l => l.type === 'station').map((loc) => (
                      <option key={`dst-${loc.id}`} value={loc.id}>
                        {loc.name}
                      </option>
                    ))}
                  </optgroup>
                </select>
              </div>

              {/* Travel Mode Selector */}
              <div className="form-group">
                <label className="form-label">Patrol Mode</label>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <span className="badge badge-teal" style={{ padding: '6px 12px', fontSize: '0.8rem' }}>
                    <Car size={14} style={{ marginRight: '6px' }} />
                    Patrol Vehicle (Road Navigation)
                  </span>
                </div>
              </div>

              {/* Execute Button */}
              <button
                onClick={handleCalculateRoadRoute}
                disabled={loading || !startLocId || !destLocId}
                className="btn btn-teal"
                style={{ width: '100%', marginTop: '8px' }}
              >
                {loading ? <RefreshCw size={16} className="spinner-icon" /> : <Navigation size={16} />}
                Calculate Road Shortest Route (OSRM)
              </button>

              <hr style={{ borderColor: 'var(--border-subtle)', margin: '16px 0 12px 0' }} />

              <div style={{
                background: 'var(--bg-input)',
                borderRadius: 'var(--radius-md)',
                padding: '12px',
                border: '1px solid var(--border-subtle)',
                fontSize: '0.78rem',
                color: 'var(--text-secondary)'
              }}>
                <div style={{ fontWeight: 600, color: 'var(--teal-400)', marginBottom: '4px' }}>
                  OpenStreetMap Real Routing Engine
                </div>
                <div>Snaps GPS coordinates to nearest roads and retrieves actual street-following geometry, road distances, and estimated travel times.</div>
              </div>
            </div>
          )}

          {/* ========================================================= */}
          {/* MODE B: Multi-Hotspot Patrol Route (TSP) */}
          {/* ========================================================= */}
          {routeMode === 'patrol' && (
            <div>
              <div className="panel-card-title">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Car size={18} color="#0284c7" />
                  <span>Patrol Tour Parameters</span>
                </div>
                <button onClick={handleSelectAllHotspots} className="btn btn-outline btn-sm" title="Select all hotspots">
                  Select All
                </button>
              </div>

              {/* Starting Patrol Base */}
              <div className="form-group">
                <label className="form-label">
                  <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#10b981' }} />
                    Patrol Base / Departure Point
                  </span>
                </label>
                <select
                  className="form-select"
                  value={patrolStartId}
                  onChange={(e) => setPatrolStartId(e.target.value)}
                >
                  {locations.map((loc) => (
                    <option key={`pstart-${loc.id}`} value={loc.id}>
                      {loc.name} {loc.type === 'station' ? '(HQ / Station)' : ''}
                    </option>
                  ))}
                </select>
              </div>

              {/* Select Hotspots to Visit */}
              <div className="form-group">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                  <label className="form-label" style={{ margin: 0 }}>
                    Select Priority Hotspots to Visit ({selectedPatrolStops.length} selected)
                  </label>
                  <button
                    onClick={() => setSelectedPatrolStops([])}
                    className="btn btn-outline btn-sm"
                    style={{ fontSize: '0.7rem', padding: '2px 6px' }}
                  >
                    Clear
                  </button>
                </div>

                <div style={{
                  maxHeight: '190px',
                  overflowY: 'auto',
                  background: 'var(--bg-input)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 'var(--radius-md)',
                  padding: '8px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '6px'
                }}>
                  {locations.filter(l => l.type === 'hotspot').map((hotspot) => {
                    const isSelected = selectedPatrolStops.includes(hotspot.id);
                    return (
                      <label
                        key={`chk-${hotspot.id}`}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: '8px',
                          fontSize: '0.78rem',
                          cursor: 'pointer',
                          padding: '4px 6px',
                          borderRadius: '4px',
                          backgroundColor: isSelected ? 'rgba(2, 132, 199, 0.1)' : 'transparent'
                        }}
                      >
                        <input
                          type="checkbox"
                          checked={isSelected}
                          onChange={() => togglePatrolStop(hotspot.id)}
                          style={{ accentColor: '#0284c7' }}
                        />
                        <span style={{
                          color: isSelected ? '#0284c7' : 'var(--text-secondary)',
                          fontWeight: isSelected ? 600 : 400
                        }}>
                          {hotspot.name}
                        </span>
                        {hotspot.priority_level && (
                          <span style={{
                            marginLeft: 'auto',
                            fontSize: '0.68rem',
                            padding: '1px 6px',
                            borderRadius: 'var(--radius-full)',
                            backgroundColor: `${getPriorityColor(hotspot.priority_score)}20`,
                            color: getPriorityColor(hotspot.priority_score)
                          }}>
                            {hotspot.priority_level}
                          </span>
                        )}
                      </label>
                    );
                  })}
                </div>
              </div>

              {/* Roundtrip Checkbox */}
              <div className="form-group">
                <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer', fontSize: '0.825rem' }}>
                  <input
                    type="checkbox"
                    checked={roundtrip}
                    onChange={(e) => setRoundtrip(e.target.checked)}
                    style={{ accentColor: 'var(--teal-400)' }}
                  />
                  <span>Return to Patrol Base after inspecting all hotspots</span>
                </label>
              </div>

              {/* Execute Patrol Button */}
              <button
                onClick={handleCalculatePatrolRoute}
                disabled={loading || selectedPatrolStops.length === 0}
                className="btn btn-teal"
                style={{ width: '100%', marginTop: '6px' }}
              >
                {loading ? <RefreshCw size={16} className="spinner-icon" /> : <Car size={16} />}
                Optimize Multi-Stop Patrol Route
              </button>
            </div>
          )}

          {/* ========================================================= */}
          {/* MODE C: Illustrative Graph Analysis (Dijkstra) */}
          {/* ========================================================= */}
          {routeMode === 'graph' && (
            <div>
              <div className="panel-card-title">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Share2 size={18} color="var(--teal-400)" />
                  <span>Graph Node Routing</span>
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Origin Vertex</label>
                <select className="form-select" value={sourceNode} onChange={(e) => setSourceNode(e.target.value)}>
                  {nodesList.map((n) => (
                    <option key={`gn-s-${n.id}`} value={n.id}>Node {n.id} ({n.name})</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Destination Vertex</label>
                <select className="form-select" value={destNode} onChange={(e) => setDestNode(e.target.value)}>
                  {nodesList.map((n) => (
                    <option key={`gn-d-${n.id}`} value={n.id}>Node {n.id} ({n.name})</option>
                  ))}
                </select>
              </div>

              <button
                onClick={handleFindGraphShortestPath}
                disabled={loading}
                className="btn btn-teal"
                style={{ width: '100%', marginBottom: '8px' }}
              >
                Run Dijkstra Shortest Path
              </button>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <button onClick={handleRunBFS} disabled={loading} className="btn btn-secondary">
                  <GitFork size={14} /> Run BFS
                </button>
                <button onClick={handleRunDFS} disabled={loading} className="btn btn-secondary">
                  <CornerDownRight size={14} /> Run DFS
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Map Panel */}
        <div className="panel-card" style={{ minHeight: '520px' }}>
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Compass size={18} color="var(--teal-400)" />
              <span>
                {routeMode === 'road' && 'Road-Following Route (OSRM Driven)'}
                {routeMode === 'patrol' && 'Optimized Patrol Route Polyline'}
                {routeMode === 'graph' && 'Road Graph Topology'}
              </span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', fontSize: '0.72rem', color: 'var(--text-muted)' }}>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#10b981' }} />
                Start / Base
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#ef4444' }} />
                Destination
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '16px', height: '3px', backgroundColor: '#0284c7' }} />
                Road Polyline
              </span>
            </div>
          </div>

          <MapView
            center={DEFAULT_MAP_CENTER}
            zoom={11}
            markers={mapMarkers}
            paths={mapPaths}
            height="480px"
          />
        </div>
      </div>

      {/* Results Section */}
      <div style={{ marginTop: '24px' }}>
        {/* Road Route Solution Summary */}
        {routeMode === 'road' && roadRouteData && (
          <RouteSummary
            path={[roadRouteData.start_name, roadRouteData.end_name]}
            totalCost={roadRouteData.distance_km}
            durationMin={roadRouteData.duration_min}
            message={roadRouteData.summary}
            steps={roadRouteData.steps}
            engine={roadRouteData.engine}
            routeTitle="Shortest Feasible Road Route"
          />
        )}

        {/* Patrol Route Solution Summary */}
        {routeMode === 'patrol' && patrolRouteData && (
          <RouteSummary
            orderedStops={patrolRouteData.ordered_stops}
            totalCost={patrolRouteData.total_distance_km}
            durationMin={patrolRouteData.total_duration_min}
            message={patrolRouteData.summary}
            legs={patrolRouteData.legs}
            engine={patrolRouteData.engine}
            routeTitle="Optimized Multi-Hotspot Patrol Tour"
          />
        )}

        {/* Graph Dijkstra Solution Summary */}
        {routeMode === 'graph' && shortestPathData && (
          <RouteSummary
            path={shortestPathData.path}
            totalCost={shortestPathData.totalCost}
            message={shortestPathData.message}
            nodeMap={nodeMap}
            engine="Dijkstra Algorithm"
          />
        )}

        {/* Graph Traversals Results */}
        {routeMode === 'graph' && (bfsData || dfsData) && (
          <div className="split-layout split-layout-half" style={{ marginTop: '16px' }}>
            {bfsData && (
              <div className="panel-card">
                <div className="panel-card-title">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <GitFork size={16} color="var(--teal-400)" />
                    <span>BFS Traversal (Origin: Node {bfsData.start})</span>
                  </div>
                  <span className="badge badge-low">{bfsData.visitedCount} Nodes Visited</span>
                </div>
                <div className="route-steps-container">
                  {bfsData.order.map((node, i) => (
                    <span key={i} className="route-node-pill">{String(node)}</span>
                  ))}
                </div>
              </div>
            )}

            {dfsData && (
              <div className="panel-card">
                <div className="panel-card-title">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <CornerDownRight size={16} color="var(--primary-400)" />
                    <span>DFS Traversal (Origin: Node {dfsData.start})</span>
                  </div>
                  <span className="badge badge-medium">{dfsData.visitedCount} Nodes Visited</span>
                </div>
                <div className="route-steps-container">
                  {dfsData.order.map((node, i) => (
                    <span key={i} className="route-node-pill">{String(node)}</span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
