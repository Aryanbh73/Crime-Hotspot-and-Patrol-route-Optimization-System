import React from 'react';
import { Loader2 } from 'lucide-react';

export default function LoadingSpinner({ message = 'Loading spatial analytics data...' }) {
  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      minHeight: '220px',
      padding: '32px',
      gap: '14px',
      color: 'var(--text-secondary)'
    }}>
      <div style={{ position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Loader2 
          className="spinner-icon" 
          size={36} 
          style={{ 
            color: 'var(--primary-600)',
            animation: 'spin 1s linear infinite'
          }} 
        />
      </div>
      {message && (
        <span style={{ 
          fontSize: '0.875rem', 
          fontWeight: 500,
          color: 'var(--text-secondary)',
          textAlign: 'center'
        }}>
          {message}
        </span>
      )}
      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
