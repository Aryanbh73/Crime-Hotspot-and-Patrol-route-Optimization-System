import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Compass, Home, ArrowLeft } from 'lucide-react';

export default function NotFound() {
  const navigate = useNavigate();

  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      minHeight: '65vh',
      textAlign: 'center',
      padding: '40px 20px'
    }}>
      <div style={{
        width: '80px',
        height: '80px',
        borderRadius: '50%',
        background: 'var(--primary-100)',
        border: '1px solid var(--primary-200)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'var(--primary-600)',
        marginBottom: '20px'
      }}>
        <Compass size={44} />
      </div>

      <h1 style={{
        fontSize: '4.5rem',
        fontWeight: 800,
        fontFamily: 'JetBrains Mono, monospace',
        background: 'linear-gradient(90deg, #0284c7, #38bdf8)',
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
        margin: 0,
        lineHeight: 1
      }}>
        404
      </h1>

      <h2 style={{ fontSize: '1.5rem', fontWeight: 600, color: 'var(--text-primary)', margin: '16px 0 8px 0' }}>
        Coordinates Out of Bounds
      </h2>

      <p style={{ maxWidth: '440px', color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '28px' }}>
        The requested routing node or analytic page does not exist within the LANTERN CORPS operational sector grid.
      </p>

      <div style={{ display: 'flex', gap: '12px' }}>
        <button onClick={() => navigate(-1)} className="btn btn-secondary">
          <ArrowLeft size={16} />
          Go Back
        </button>
        <button onClick={() => navigate('/')} className="btn btn-teal">
          <Home size={16} />
          Return to Command Center
        </button>
      </div>
    </div>
  );
}
