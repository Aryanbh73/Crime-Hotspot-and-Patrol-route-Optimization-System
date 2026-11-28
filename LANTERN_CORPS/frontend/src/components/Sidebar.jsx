import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  Home,
  LayoutDashboard,
  Flame,
  BarChart3,
  Route,
  Database,
  Info,
  X,
  Compass
} from 'lucide-react';

const ICON_MAP = {
  Home,
  LayoutDashboard,
  Flame,
  BarChart3,
  Route,
  Database,
  Info
};

const NAV_ITEMS = [
  { path: '/', label: 'Home', icon: 'Home' },
  { path: '/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' },
  { path: '/hotspots', label: 'Hotspot Detection', icon: 'Flame' },
  { path: '/priority', label: 'Priority Areas', icon: 'BarChart3' },
  { path: '/routing', label: 'Route Optimization', icon: 'Route' },
  { path: '/data', label: 'Data Management', icon: 'Database' },
  { path: '/about', label: 'About Project', icon: 'Info' }
];

export default function Sidebar({ isOpen, onClose }) {
  return (
    <>
      <aside
        style={{
          width: 'var(--sidebar-width)',
          height: '100vh',
          position: 'fixed',
          top: 0,
          left: 0,
          backgroundColor: 'var(--bg-secondary)',
          backdropFilter: 'blur(16px)',
          WebkitBackdropFilter: 'blur(16px)',
          borderRight: '1px solid var(--border-subtle)',
          display: 'flex',
          flexDirection: 'column',
          zIndex: 50,
          transition: 'transform var(--transition-normal)',
          transform: isOpen ? 'translateX(0)' : undefined
        }}
        className={`app-sidebar ${isOpen ? 'mobile-open' : ''}`}
      >
        {/* Brand Header */}
        <div style={{
          height: 'var(--navbar-height)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 20px',
          borderBottom: '1px solid var(--border-subtle)'
        }}>
          <NavLink
            to="/"
            onClick={onClose}
            style={{ display: 'flex', alignItems: 'center', gap: '12px', textDecoration: 'none' }}
          >
            <img
              src="/logo.svg"
              alt="Lantern Corps Logo"
              style={{ width: '32px', height: '32px', filter: 'drop-shadow(0 0 8px rgba(56, 189, 248, 0.4))' }}
            />
            <div>
              <div style={{
                fontSize: '1rem',
                fontWeight: 800,
                letterSpacing: '0.08em',
                background: 'linear-gradient(90deg, #0284c7, #0ea5e9)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent'
              }}>
                LANTERN CORPS
              </div>
              <div style={{ fontSize: '0.625rem', color: 'var(--text-muted)', letterSpacing: '0.06em', textTransform: 'uppercase' }}>
                Spatial Intelligence
              </div>
            </div>
          </NavLink>

          {/* Close button on mobile */}
          <button
            onClick={onClose}
            className="btn btn-outline btn-sm mobile-close-btn"
            style={{ padding: '4px', borderRadius: 'var(--radius-sm)' }}
            aria-label="Close sidebar"
          >
            <X size={18} />
          </button>
        </div>

        {/* Navigation Links */}
        <nav style={{ flex: 1, padding: '16px 12px', overflowY: 'auto' }}>
          <div style={{
            fontSize: '0.6875rem',
            textTransform: 'uppercase',
            color: 'var(--text-muted)',
            fontWeight: 700,
            letterSpacing: '0.08em',
            padding: '4px 12px 8px 12px'
          }}>
            Operations & Analytics
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
            {NAV_ITEMS.map((item) => {
              const IconComponent = ICON_MAP[item.icon] || Compass;
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  onClick={onClose}
                  className={({ isActive }) => `sidebar-nav-link ${isActive ? 'active' : ''}`}
                >
                  <IconComponent size={18} className="nav-icon" />
                  <span className="nav-label">{item.label}</span>
                </NavLink>
              );
            })}
          </div>
        </nav>

        {/* System Version & Footer */}
        <div style={{
          padding: '16px',
          borderTop: '1px solid var(--border-subtle)',
          backgroundColor: 'rgba(234, 228, 215, 0.4)'
        }}>
          <div style={{
            background: 'var(--bg-tertiary)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '10px 12px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
              <span style={{ fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-secondary)' }}>System Core</span>
              <span style={{ fontSize: '0.65rem', color: 'var(--primary-600)', fontFamily: 'JetBrains Mono, monospace' }}>v1.0.0-prod</span>
            </div>
            <p style={{ fontSize: '0.6875rem', color: 'var(--text-muted)', margin: 0, lineHeight: 1.3 }}>
              DBSCAN &bull; Dijkstra &bull; QuadTree &bull; MaxHeap
            </p>
          </div>
        </div>
      </aside>

      <style>{`
        .sidebar-nav-link {
          display: flex;
          align-items: center;
          gap: 12px;
          padding: 10px 14px;
          border-radius: var(--radius-md);
          color: var(--text-secondary);
          font-weight: 500;
          font-size: 0.875rem;
          text-decoration: none;
          transition: all var(--transition-fast);
          border: 1px solid transparent;
        }

        .sidebar-nav-link:hover {
          color: var(--text-primary);
          background-color: rgba(255, 255, 255, 0.7);
          border-color: var(--border-subtle);
        }

        .sidebar-nav-link.active {
          color: #0284c7;
          font-weight: 600;
          background: linear-gradient(90deg, rgba(2, 132, 199, 0.12), rgba(56, 189, 248, 0.08));
          border-color: rgba(2, 132, 199, 0.35);
          box-shadow: 0 2px 6px rgba(2, 132, 199, 0.08);
        }

        .sidebar-nav-link.active .nav-icon {
          color: var(--primary-600);
        }

        .mobile-close-btn {
          display: none;
        }

        @media (max-width: 1024px) {
          .app-sidebar {
            transform: translateX(-100%);
          }
          .app-sidebar.mobile-open {
            transform: translateX(0);
          }
          .mobile-close-btn {
            display: inline-flex;
          }
        }
      `}</style>
    </>
  );
}
