import React from 'react';
import {
  Info,
  Shield,
  Layers,
  Cpu,
  Binary,
  Code2,
  AlertTriangle,
  Lightbulb,
  Users,
  Compass,
  CheckCircle2
} from 'lucide-react';

export default function About() {
  const algorithms = [
    {
      name: 'DBSCAN',
      type: 'Clustering',
      timeComplexity: 'O(n log n) with Spatial Index',
      desc: 'Density-Based Spatial Clustering of Applications with Noise. Discovers arbitrary-shaped crime clusters while rejecting background noise as outliers. Eliminates the artificial boundary bias inherent in standard rectangular grid bins.'
    },
    {
      name: 'KD-Tree',
      type: 'Spatial Indexing',
      timeComplexity: 'O(log n) query',
      desc: 'Hierarchical 2-dimensional binary space partitioning tree. Used to accelerate fixed-radius spatial range queries (epsilon radius) during DBSCAN core-point expansion.'
    },
    {
      name: 'QuadTree',
      type: 'Spatial Partitioning',
      timeComplexity: 'O(log n) lookup',
      desc: 'Recursive 2D space decomposition into 4 quadrants. Enables efficient bounding box intersection checks, spatial data ingestion filtering, and regional clustering acceleration.'
    },
    {
      name: 'Max-Heap',
      type: 'Priority Queue',
      timeComplexity: 'O(log k) extraction',
      desc: 'Binary heap maintaining root element with maximum priority score. Used to rank high-risk crime hotspots dynamically according to combined frequency, severity, and time-decay factors.'
    },
    {
      name: 'Hash Table',
      type: 'Dictionary / Indexing',
      timeComplexity: 'O(1) average lookup',
      desc: 'Key-value mapping structures storing node lookups, deduplication signatures, and incident metadata for instantaneous access.'
    },
    {
      name: 'Road Graph & Adjacency List',
      type: 'Network Modeling',
      timeComplexity: 'O(V + E) storage',
      desc: 'Weighted undirected graph representing patrol road sectors, intersections, and traversal costs connecting police depots to cluster centroids.'
    },
    {
      name: "Dijkstra's Algorithm",
      type: 'Shortest Path',
      timeComplexity: 'O((V + E) log V)',
      desc: 'Greedy shortest path solver utilizing a min-priority queue to compute minimum traversal costs and waypoint sequences between dispatch headquarters and incident hotspots.'
    },
    {
      name: 'BFS & DFS Traversals',
      type: 'Graph Exploration',
      timeComplexity: 'O(V + E)',
      desc: 'Breadth-First Search (level-by-level inspection for neighborhood sweep) and Depth-First Search (branch-deep sweep for boundary perimeter tracing).'
    }
  ];

  const teamMembers = [
    {
      name: 'Project Lead & Spatial Algorithmist',
      role: 'Team Lead / Spatial Analytics Specialist',
      focus: 'DBSCAN implementation, KD-Tree / QuadTree spatial structures, Haversine metrics'
    },
    {
      name: 'Backend Architecture Engineer',
      role: 'FastAPI & Service Layer Developer',
      focus: 'FastAPI REST architecture, Max-Heap priority scheduling, Graph traversal engines'
    },
    {
      name: 'Frontend & Visual Analytics Engineer',
      role: 'React & UI/UX Specialist',
      focus: 'React 18 SPA architecture, Leaflet geospatial mapping, Recharts dashboards'
    },
    {
      name: 'Data Integrity & Quality Specialist',
      role: 'Data Analyst & Test Engineer',
      focus: 'CSV ingestion pipeline, geospatial boundary validation, automated benchmarks'
    }
  ];

  return (
    <div style={{ paddingBottom: '48px', maxWidth: '1200px', margin: '0 auto' }}>
      {/* Page Header */}
      <div className="page-header">
        <h1>
          <Info size={28} color="var(--primary-600)" />
          About LANTERN CORPS
        </h1>
        <p>Comprehensive technical specification, system motivation, algorithmic foundation, and team roles.</p>
      </div>

      {/* Motivation & Problem Statement */}
      <div className="split-layout split-layout-half" style={{ marginBottom: '28px' }}>
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Shield size={18} color="var(--primary-600)" />
              <span>Project Motivation</span>
            </div>
          </div>
          <p style={{ fontSize: '0.875rem', lineHeight: 1.6, color: 'var(--text-secondary)' }}>
            Public safety agencies routinely manage vast quantities of historical incident reports.
            However, operational dispatch decisions often rely on arbitrary administrative jurisdictions or
            uniform grid bins that fail to capture the true organic dispersion of crime clusters.
            LANTERN CORPS was conceptualized to apply sound, deterministic data structures and algorithms
            (DSA) to assist resource allocation without falling prey to opaque or biased predictive models.
          </p>
        </div>

        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <AlertTriangle size={18} color="#f59e0b" />
              <span>Problem Statement</span>
            </div>
          </div>
          <p style={{ fontSize: '0.875rem', lineHeight: 1.6, color: 'var(--text-secondary)' }}>
            Given a spatio-temporal collection of historical incidents with coordinates, timestamps, and severity indices,
            how can an automated analytics engine:
          </p>
          <ul style={{ paddingLeft: '20px', fontSize: '0.825rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
            <li>Sanitize and filter noise without manual human oversight.</li>
            <li>Discover arbitrary-shaped high-density clusters independent of grid borders.</li>
            <li>Rank operational attention areas using a multi-criteria weighted priority queue.</li>
            <li>Compute deterministic, cost-effective patrol traversal paths across a road network.</li>
          </ul>
        </div>
      </div>

      {/* Objectives */}
      <div className="panel-card" style={{ marginBottom: '28px' }}>
        <div className="panel-card-title">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <CheckCircle2 size={18} color="var(--primary-600)" />
            <span>Key Objectives</span>
          </div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '16px' }}>
          {[
            'Implement an end-to-end data pipeline from raw CSV ingestion to spatial validation.',
            'Apply DBSCAN clustering accelerated by KD-Tree spatial indexing for sub-second cluster identification.',
            'Provide dynamic parameter tuning for Epsilon radius (0.1–5.0 km) and Min Samples.',
            'Implement a configurable weighted priority scoring model utilizing a Binary Max-Heap.',
            'Model road networks as weighted undirected graphs and implement Dijkstra shortest path.',
            'Build a responsive, refined beige and light-blue geospatial dashboard in React 18 with Leaflet and Recharts.'
          ].map((obj, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
              <span style={{ color: 'var(--primary-600)', fontWeight: 700, fontFamily: 'JetBrains Mono, monospace' }}>
                0{i + 1}.
              </span>
              <span style={{ fontSize: '0.825rem', color: 'var(--text-secondary)' }}>{obj}</span>
            </div>
          ))}
        </div>
      </div>

      {/* System Architecture */}
      <div className="panel-card" style={{ marginBottom: '28px' }}>
        <div className="panel-card-title">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Layers size={18} color="var(--primary-600)" />
            <span>System Architecture</span>
          </div>
        </div>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>
          LANTERN CORPS is designed with a decoupled client-server architecture:
        </p>

        <div style={{
          background: 'var(--bg-input)',
          border: '1px solid var(--border-subtle)',
          borderRadius: 'var(--radius-md)',
          padding: '20px',
          fontFamily: 'JetBrains Mono, monospace',
          fontSize: '0.75rem',
          color: 'var(--text-secondary)',
          lineHeight: 1.6,
          overflowX: 'auto'
        }}>
          +-----------------------------------------------------------------------------------+<br />
          |                               REACT FRONTEND (Vite)                              |<br />
          |  React Router v6 | Leaflet Maps | Recharts Visuals | Lucide Icons | Axios Client  |<br />
          +-----------------------------------------+-----------------------------------------+<br />
                                                    | REST APIs (HTTP / JSON)<br />
          +-----------------------------------------v-----------------------------------------+<br />
          |                           FASTAPI BACKEND (Python 3.10+)                          |<br />
          |  /incidents       /hotspots       /priority        /routing        /summary       |<br />
          +-----------------------------------------+-----------------------------------------+<br />
                                                    |<br />
          +-----------------------------------------v-----------------------------------------+<br />
          |                          ALGORITHMIC & SPATIAL ENGINE                             |<br />
          |  * Data Sanitizer (Pandas/NumPy)          * Spatial Index (KD-Tree / QuadTree)   |<br />
          |  * DBSCAN Cluster Engine (Haversine)      * Priority Queue (Max-Heap)             |<br />
          |  * Graph Topology (Adjacency Network)     * Traversal Engine (Dijkstra / BFS/DFS) |<br />
          +-----------------------------------------------------------------------------------+
        </div>
      </div>

      {/* Algorithms Used */}
      <div className="panel-card" style={{ marginBottom: '28px' }}>
        <div className="panel-card-title">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Binary size={18} color="var(--primary-600)" />
            <span>Data Structures & Algorithmic Foundations</span>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }}>
          {algorithms.map((algo, i) => (
            <div
              key={i}
              style={{
                background: 'var(--bg-tertiary)',
                border: '1px solid var(--border-subtle)',
                borderRadius: 'var(--radius-md)',
                padding: '16px'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                <h4 style={{ margin: 0, color: 'var(--text-primary)', fontSize: '0.95rem' }}>{algo.name}</h4>
                <span className="badge badge-low" style={{ fontSize: '0.65rem' }}>{algo.type}</span>
              </div>
              <div style={{ fontSize: '0.7rem', color: 'var(--teal-400)', fontFamily: 'JetBrains Mono, monospace', marginBottom: '8px' }}>
                Complexity: {algo.timeComplexity}
              </div>
              <p style={{ fontSize: '0.775rem', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
                {algo.desc}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Limitations & Future Scope */}
      <div className="split-layout split-layout-half" style={{ marginBottom: '28px' }}>
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <AlertTriangle size={18} color="#ef4444" />
              <span>System Limitations</span>
            </div>
          </div>
          <ul style={{ paddingLeft: '20px', fontSize: '0.825rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <li>
              <strong>Non-Predictive Scope:</strong> The system identifies historical clusters; it does not forecast individual crimes or predict perpetrator identities.
            </li>
            <li>
              <strong>Illustrative Graph:</strong> The road network utilizes abstract connected vertices and Euclidean/Haversine weights rather than live turn-by-turn road topologies.
            </li>
            <li>
              <strong>Static Reporting:</strong> Cluster calculations do not reflect live streaming GPS telemetry in this prototype.
            </li>
          </ul>
        </div>

        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Lightbulb size={18} color="#22d3ee" />
              <span>Future Scope</span>
            </div>
          </div>
          <ul style={{ paddingLeft: '20px', fontSize: '0.825rem', color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <li>Integration with OpenStreetMap real road network graph using OSMnx.</li>
            <li>Real-time MQTT / WebSocket streaming ingestion of emergency 112 dispatch reports.</li>
            <li>Multi-vehicle Traveling Salesperson (mTSP) optimization for multi-patrol car routes.</li>
            <li>Temporal seasonality filters (day/night shifts, weekend variations).</li>
          </ul>
        </div>
      </div>

      {/* Team Members */}
      <div className="panel-card">
        <div className="panel-card-title">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Users size={18} color="var(--primary-400)" />
            <span>Project Engineering Team</span>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '16px' }}>
          {teamMembers.map((member, i) => (
            <div
              key={i}
              style={{
                background: 'var(--bg-tertiary)',
                border: '1px solid var(--border-subtle)',
                borderRadius: 'var(--radius-md)',
                padding: '16px'
              }}
            >
              <div style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '4px' }}>
                {member.name}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--teal-400)', fontWeight: 500, marginBottom: '8px' }}>
                {member.role}
              </div>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.4 }}>
                {member.focus}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
