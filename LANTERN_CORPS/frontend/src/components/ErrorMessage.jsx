import React from 'react';
import { AlertCircle, RotateCcw } from 'lucide-react';

export default function ErrorMessage({
  message = 'An unexpected error occurred while communicating with the analytics engine.',
  onRetry
}) {
  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '32px 24px',
      margin: '16px 0',
      background: 'rgba(239, 68, 68, 0.08)',
      border: '1px solid rgba(239, 68, 68, 0.3)',
      borderRadius: 'var(--radius-lg)',
      textAlign: 'center',
      gap: '12px'
    }}>
      <div style={{
        width: '44px',
        height: '44px',
        borderRadius: '50%',
        background: 'rgba(239, 68, 68, 0.15)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: '#ef4444'
      }}>
        <AlertCircle size={24} />
      </div>

      <div style={{ maxWidth: '520px' }}>
        <h4 style={{ color: '#b91c1c', fontSize: '0.975rem', fontWeight: 600, marginBottom: '4px' }}>
          Service Communication Error
        </h4>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
          {message}
        </p>
      </div>

      {onRetry && (
        <button
          onClick={onRetry}
          className="btn btn-outline"
          style={{
            marginTop: '8px',
            borderColor: 'rgba(220, 38, 38, 0.4)',
            color: '#b91c1c'
          }}
        >
          <RotateCcw size={15} />
          Retry Request
        </button>
      )}
    </div>
  );
}
