import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ShieldAlert,
  ArrowRight,
  Database,
  Sparkles,
  Flame,
  BarChart3,
  Route,
  AlertTriangle,
  Layers,
  Cpu,
  Binary,
  MapPin,
  CheckCircle,
  FileCheck
} from 'lucide-react';

export default function Home() {
  const navigate = useNavigate();

  const workflowSteps = [
    {
      num: '01',
      title: 'Data Ingestion',
      icon: Database,
      desc: 'Ingests raw historical incident logs containing coordinates, timestamps, and severity levels.'
    },
    {
      num: '02',
      title: 'Automated Cleaning',
      icon: Sparkles,
      desc: 'Sanitizes anomalies, strips duplicate entries, and validates geospatial boundaries within the Delhi grid.'
    },
    {
      num: '03',
      title: 'Spatial Indexing',
      icon: Layers,
      desc: 'Indexes multi-dimensional spatial points using KD-Tree and QuadTree partitioning for O(log n) lookups.'
    },
    {
      num: '04',
      title: 'Hotspot Detection',
      icon: Flame,
      desc: 'Applies DBSCAN density-based clustering to isolate high-density incident cores while filtering sparse noise.'
    },
    {
      num: '05',
      title: 'Priority Allocation',
      icon: BarChart3,
      desc: 'Ranks clusters via Max-Heap based on weighted frequency, severity index, and temporal recency decay.'
    },
    {
      num: '06',
      title: 'Route Optimization',
      icon: Route,
      desc: 'Executes Dijkstra shortest path algorithm and graph traversals to optimize patrol routes between sectors.'
    }
  ];

  const techStack = [
    {
      category: 'Data Structures & Algorithms',
      icon: Binary,
      items: ['DBSCAN Clustering', 'KD-Tree / QuadTree', 'Max-Heap Priority Queue', 'Graph & Adjacency List', 'Dijkstra Shortest Path', 'BFS & DFS Traversals']
    },
    {
      category: 'Backend Infrastructure',
      icon: Cpu,
      items: ['FastAPI (Python)', 'Uvicorn ASGI', 'Pandas & NumPy', 'Pydantic v2', 'Scikit-Learn Spatial', 'NetworkX Graph Modeling']
    },
    {
      category: 'Frontend & Visual Analytics',
      icon: Layers,
      items: ['React 18 & Vite', 'React Router v6', 'Leaflet & React-Leaflet', 'Recharts Visualizations', 'Lucide Vector Icons', 'Custom Dark Design System']
    }
  ];

  return (
    <div style={{ paddingBottom: '48px' }}>
      {/* Hero Section */}
      <section style={{
        padding: '56px 24px',
        textAlign: 'center',
        background: 'rgba(255, 255, 255, 0.82)',
        backdropFilter: 'blur(12px)',
        WebkitBackdropFilter: 'blur(12px)',
        borderRadius: 'var(--radius-lg)',
        border: '1px solid var(--border-card)',
        boxShadow: '0 8px 30px rgba(143, 206, 250, 0.25)',
        marginBottom: '40px',
        position: 'relative',
        overflow: 'hidden'
      }}>
        <div style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '8px',
          background: 'rgba(2, 132, 199, 0.08)',
          border: '1px solid rgba(2, 132, 199, 0.25)',
          borderRadius: 'var(--radius-full)',
          padding: '6px 16px',
          fontSize: '0.75rem',
          fontWeight: 600,
          color: 'var(--primary-600)',
          textTransform: 'uppercase',
          letterSpacing: '0.08em',
          marginBottom: '20px'
        }}>
          <ShieldAlert size={14} />
          <span>Intelligent Public Safety Spatial Platform</span>
        </div>

        <h1 style={{
          fontSize: 'clamp(2.2rem, 5vw, 3.4rem)',
          fontWeight: 800,
          lineHeight: 1.15,
          letterSpacing: '-0.03em',
          marginBottom: '16px'
        }}>
          <span style={{
            background: 'linear-gradient(135deg, #1e293b 30%, #475569 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent'
          }}>
            LANTERN CORPS
          </span>
          <br />
          <span style={{
            background: 'linear-gradient(90deg, #0284c7, #38bdf8)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent'
          }}>
            Crime Hotspot & Patrol Route Optimizer
          </span>
        </h1>

        <p style={{
          maxWidth: '720px',
          margin: '0 auto 28px',
          fontSize: '1.05rem',
          color: 'var(--text-secondary)',
          lineHeight: 1.6
        }}>
          A unified analytical framework integrating density-based spatial clustering,
          hierarchical priority scheduling, and shortest-path graph optimization to assist
          public safety analysts and emergency response planners.
        </p>

        <div style={{ display: 'flex', justifyContent: 'center', gap: '14px', flexWrap: 'wrap' }}>
          <button
            onClick={() => navigate('/dashboard')}
            className="btn btn-teal btn-lg"
          >
            Launch Command Dashboard
            <ArrowRight size={18} />
          </button>
          <button
            onClick={() => navigate('/hotspots')}
            className="btn btn-secondary btn-lg"
          >
            <Flame size={18} color="var(--primary-600)" />
            Explore Hotspot Engine
          </button>
        </div>
      </section>

      {/* Limitations Notice Alert */}
      <div className="notice-box notice-warning" style={{ margin: '0 0 36px 0', padding: '16px 20px' }}>
        <AlertTriangle size={22} color="var(--color-warning)" style={{ flexShrink: 0, marginTop: '2px' }} />
        <div>
          <strong style={{ color: 'var(--color-warning)', fontSize: '0.9rem', display: 'block', marginBottom: '2px' }}>
            System Operating Boundary & Disclaimer
          </strong>
          <span>
            This is a historical-data analysis prototype. It does not predict future crimes. All analyses are strictly
            derived from validated historical records and deterministic spatial algorithms to assist resource scheduling.
          </span>
        </div>
      </div>

      {/* Project Objectives */}
      <section style={{ marginBottom: '48px' }}>
        <div className="page-header" style={{ marginBottom: '20px' }}>
          <h2>Core System Objectives</h2>
          <p>Key algorithmic and operational missions accomplished by the platform.</p>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '20px'
        }}>
          {[
            {
              title: 'Rigorous Incident Validation',
              desc: 'Enforce deterministic data integrity checks, geo-bounding box filtering, and coordinate deduplication before running analytical pipelines.'
            },
            {
              title: 'Density-Based Spatial Clustering',
              desc: 'Overcome the limitations of arbitrary grid cells by utilizing DBSCAN to discover arbitrary-shaped crime clusters and isolate background noise.'
            },
            {
              title: 'Multi-Criteria Resource Allocation',
              desc: 'Rank operational attention areas using a Max-Heap weighted by cluster frequency, average injury severity, and time-decay recency.'
            },
            {
              title: 'Deterministic Route Planning',
              desc: 'Compute cost-effective patrol trajectories across the connected sector road network using Dijkstra shortest path and graph traversals.'
            }
          ].map((obj, i) => (
            <div key={i} className="panel-card" style={{ borderLeft: '4px solid var(--primary-600)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                <CheckCircle size={18} color="var(--primary-600)" />
                <h4 style={{ margin: 0, color: 'var(--text-primary)' }}>{obj.title}</h4>
              </div>
              <p style={{ margin: 0, fontSize: '0.85rem', lineHeight: 1.5 }}>
                {obj.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Workflow: How It Works */}
      <section style={{ marginBottom: '48px' }}>
        <div className="page-header" style={{ marginBottom: '24px' }}>
          <h2>Integrated Analytical Workflow</h2>
          <p>End-to-end data processing and spatial intelligence sequence.</p>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '18px'
        }}>
          {workflowSteps.map((step, idx) => {
            const Icon = step.icon;
            return (
              <div
                key={idx}
                className="panel-card"
                style={{
                  position: 'relative',
                  overflow: 'hidden',
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-subtle)',
                  transition: 'border-color var(--transition-fast)'
                }}
              >
                <div style={{
                  position: 'absolute',
                  top: '12px',
                  right: '16px',
                  fontFamily: 'JetBrains Mono, monospace',
                  fontSize: '1.75rem',
                  fontWeight: 800,
                  color: 'rgba(30, 41, 59, 0.08)'
                }}>
                  {step.num}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '12px' }}>
                  <div style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: 'var(--radius-md)',
                    background: 'var(--primary-100)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--primary-600)'
                  }}>
                    <Icon size={20} />
                  </div>
                  <div>
                    <span style={{ fontSize: '0.7rem', color: 'var(--primary-600)', fontFamily: 'JetBrains Mono, monospace' }}>
                      STEP {step.num}
                    </span>
                    <h4 style={{ margin: 0, fontSize: '0.975rem' }}>{step.title}</h4>
                  </div>
                </div>

                <p style={{ margin: 0, fontSize: '0.825rem', lineHeight: 1.5, color: 'var(--text-secondary)' }}>
                  {step.desc}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Technology Stack */}
      <section style={{ marginBottom: '32px' }}>
        <div className="page-header" style={{ marginBottom: '20px' }}>
          <h2>Architecture & Technology Stack</h2>
          <p>Production-grade frameworks and algorithmic libraries underpinning the system.</p>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '20px'
        }}>
          {techStack.map((stack, idx) => {
            const StackIcon = stack.icon;
            return (
              <div key={idx} className="panel-card">
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '14px' }}>
                  <div style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: 'var(--radius-md)',
                    background: 'rgba(59, 130, 246, 0.15)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--primary-400)'
                  }}>
                    <StackIcon size={18} />
                  </div>
                  <h4 style={{ margin: 0, fontSize: '0.95rem' }}>{stack.category}</h4>
                </div>

                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {stack.items.map((item, itemIdx) => (
                    <span
                      key={itemIdx}
                      style={{
                        background: 'var(--bg-tertiary)',
                        border: '1px solid var(--border-subtle)',
                        borderRadius: 'var(--radius-sm)',
                        padding: '4px 10px',
                        fontSize: '0.775rem',
                        color: 'var(--text-secondary)'
                      }}
                    >
                      {item}
                    </span>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Bottom CTA */}
      <div style={{
        marginTop: '32px',
        padding: '32px',
        background: 'linear-gradient(135deg, rgba(16, 24, 41, 0.9), rgba(21, 29, 46, 0.9))',
        border: '1px solid var(--border-card)',
        borderRadius: 'var(--radius-lg)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '20px'
      }}>
        <div>
          <h3 style={{ marginBottom: '6px' }}>Ready to examine the spatial analysis?</h3>
          <p style={{ margin: 0, fontSize: '0.875rem' }}>
            Inspect cluster densities, priority rankings, and run patrol simulations.
          </p>
        </div>
        <button
          onClick={() => navigate('/dashboard')}
          className="btn btn-teal btn-lg"
        >
          View Live Analytics
          <ArrowRight size={18} />
        </button>
      </div>
    </div>
  );
}
