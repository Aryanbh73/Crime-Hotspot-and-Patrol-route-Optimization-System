import React, { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { Menu, Activity, ShieldCheck, Database, Server } from 'lucide-react';
import api from '../services/api';

const PAGE_TITLES = {
  '/': 'Operational Command Center',
  '/dashboard': 'Spatial Analytics Dashboard',
  '/hotspots': 'DBSCAN Hotspot Cluster Engine',
  '/priority': 'Max Heap Priority Area Allocator',
  '/routing': 'Patrol Route & Traversal Optimizer',
  '/data': 'Dataset Ingestion & Cleaning Pipeline',
  '/about': 'Architecture, Algorithms & Specifications'
};

export default function Navbar({ onToggleSidebar }) {
  const location = useLocation();
  const currentTitle = PAGE_TITLES[location.pathname] || 'Public Safety Operations';

  const [backendOnline, setBackendOnline] = useState(null);
  const [dataCount, setDataCount] = useState(null);

  // Check health status on mount and periodic interval
  useEffect(() => {
    let isMounted = true;

    async function checkBackendHealth() {
      try {
        const res = await api.get('/incidents/summary');
        if (isMounted) {
          setBackendOnline(true);
          const count = res.data?.total_incidents ?? res.data?.cleaned_count ?? res.data?.count;
          if (count !== undefined) setDataCount(count);
        }
      } catch (err) {
        if (isMounted) {
          setBackendOnline(false);
        }
      }
    }

    checkBackendHealth();
    const interval = setInterval(checkBackendHealth, 20000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <header style={{
      height: 'var(--navbar-height)',
      backgroundColor: 'var(--bg-secondary)',
      borderBottom: '1px solid var(--border-subtle)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '0 24px',
      position: 'sticky',
      top: 0,
      zIndex: 30,
      backdropFilter: 'blur(16px)',
      WebkitBackdropFilter: 'blur(16px)'
    }}>
      {/* Left: Mobile Toggle + Title */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <button
          onClick={onToggleSidebar}
          className="btn btn-secondary btn-sm"
          style={{ display: 'none' }}
          id="mobile-nav-toggle"
          aria-label="Toggle navigation menu"
        >
          <Menu size={18} />
        </button>

        <div>
          <h2 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--text-primary)', margin: 0 }}>
            {currentTitle}
          </h2>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
            LANTERN CORPS &bull; Historical Incident Analytics &bull; Delhi NCR Grid
          </span>
        </div>
      </div>

      {/* Right: Status Indicators */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '18px' }}>
        {/* Dataset Status */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          background: 'var(--bg-tertiary)',
          border: '1px solid var(--border-subtle)',
          borderRadius: 'var(--radius-full)',
          padding: '4px 12px',
          fontSize: '0.75rem',
          color: 'var(--text-secondary)'
        }}>
          <Database size={13} color="var(--primary-600)" />
          <span>
            {dataCount !== null ? `${dataCount} Records Loaded` : 'Spatial Core Active'}
          </span>
        </div>

        {/* Backend Connection Status */}
        <div
          title={backendOnline ? 'FastAPI Backend online (127.0.0.1:8000)' : 'Backend unreachable or starting up'}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'var(--bg-tertiary)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-full)',
            padding: '4px 12px',
            fontSize: '0.75rem',
            color: 'var(--text-secondary)'
          }}
        >
          <span style={{
            width: '8px',
            height: '8px',
            borderRadius: '50%',
            backgroundColor: backendOnline === true ? '#10b981' : backendOnline === false ? '#ef4444' : '#f59e0b',
            boxShadow: backendOnline === true ? '0 0 8px #10b981' : backendOnline === false ? '0 0 8px #ef4444' : 'none'
          }} />
          <Server size={13} />
          <span>
            {backendOnline === true ? 'API Connected' : backendOnline === false ? 'API Offline' : 'Connecting...'}
          </span>
        </div>
      </div>

      <style>{`
        @media (max-width: 1024px) {
          #mobile-nav-toggle {
            display: inline-flex !important;
          }
        }
      `}</style>
    </header>
  );
}
