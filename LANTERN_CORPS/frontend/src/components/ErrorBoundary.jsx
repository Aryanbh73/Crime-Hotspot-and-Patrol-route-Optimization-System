import React from 'react';
import { AlertTriangle, RefreshCw, Home } from 'lucide-react';

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('LANTERN CORPS UI Error Caught:', error, errorInfo);
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null });
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          minHeight: '400px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '40px 24px',
          backgroundColor: '#faf7f2',
          border: '1px solid #fca5a5',
          borderRadius: '12px',
          margin: '24px 0',
          textAlign: 'center'
        }}>
          <div style={{
            width: '56px',
            height: '56px',
            borderRadius: '50%',
            backgroundColor: 'rgba(220, 38, 38, 0.12)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#dc2626',
            marginBottom: '16px'
          }}>
            <AlertTriangle size={32} />
          </div>

          <h2 style={{ color: '#b91c1c', fontSize: '1.25rem', fontWeight: 600, marginBottom: '8px' }}>
            System Interface Error
          </h2>

          <p style={{ color: '#64748b', fontSize: '0.875rem', maxWidth: '480px', marginBottom: '20px' }}>
            A rendering exception occurred in this module: {this.state.error?.message || 'Unknown component error'}
          </p>

          <div style={{ display: 'flex', gap: '12px' }}>
            <button
              onClick={this.handleReset}
              className="btn btn-teal"
              style={{ display: 'flex', alignItems: 'center', gap: '8px' }}
            >
              <RefreshCw size={16} />
              Reload Page
            </button>
            <a
              href="/"
              className="btn btn-outline"
              style={{ display: 'flex', alignItems: 'center', gap: '8px' }}
            >
              <Home size={16} />
              Return Home
            </a>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
