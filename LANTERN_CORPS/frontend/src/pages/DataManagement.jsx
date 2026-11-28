import React, { useState, useEffect, useMemo, useCallback, useRef } from 'react';
import {
  Database,
  Upload,
  Sparkles,
  Download,
  AlertCircle,
  CheckCircle2,
  FileText,
  Trash2,
  RefreshCw,
  Info,
  Check,
  Table
} from 'lucide-react';

import DataTable from '../components/DataTable';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';

import {
  getIncidents,
  getIncidentSummary,
  uploadIncidents,
  cleanIncidents
} from '../services/incidentService';
import { REQUIRED_CSV_COLUMNS } from '../utils/constants';
import {
  formatNumber,
  formatDate,
  formatCoordinate,
  getSeverityColor
} from '../utils/formatters';

export default function DataManagement() {
  const [incidents, setIncidents] = useState([]);
  const [summary, setSummary] = useState(null);
  const [cleaningReport, setCleaningReport] = useState(null);

  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [cleaning, setCleaning] = useState(false);

  const [selectedFile, setSelectedFile] = useState(null);
  const [statusMessage, setStatusMessage] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);

  const fileInputRef = useRef(null);

  // Load dataset and summary
  const loadDataset = useCallback(async () => {
    setLoading(true);
    setErrorMessage(null);
    try {
      const [incRes, sumRes] = await Promise.allSettled([
        getIncidents(),
        getIncidentSummary()
      ]);

      if (incRes.status === 'fulfilled' && incRes.value) {
        const raw = incRes.value;
        const list = Array.isArray(raw) ? raw : (raw.incidents || raw.data || []);
        setIncidents(list);
      }

      if (sumRes.status === 'fulfilled' && sumRes.value) {
        setSummary(sumRes.value);
      }
    } catch (err) {
      setErrorMessage(err.userMessage || err.message || 'Error loading incident repository');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDataset();
  }, [loadDataset]);

  // Handle file select
  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setStatusMessage(null);
      setErrorMessage(null);
    }
  };

  // Upload Incident CSV
  const handleUpload = async () => {
    if (!selectedFile) return;
    setUploading(true);
    setErrorMessage(null);
    setStatusMessage(null);
    try {
      const res = await uploadIncidents(selectedFile);
      setStatusMessage({
        type: 'success',
        text: res?.message || `Successfully uploaded "${selectedFile.name}". ${res?.records_imported ?? ''} records ingested.`
      });
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
      await loadDataset();
    } catch (err) {
      setErrorMessage(err.userMessage || err.message || 'CSV upload failed. Please verify format.');
    } finally {
      setUploading(false);
    }
  };

  // Clean Dataset Pipeline
  const handleCleanData = async () => {
    setCleaning(true);
    setErrorMessage(null);
    setStatusMessage(null);
    try {
      const res = await cleanIncidents();
      const report = {
        beforeCount: res?.before_count ?? incidents.length,
        afterCount: res?.after_count ?? res?.cleaned_count ?? incidents.length,
        duplicatesRemoved: res?.duplicates_removed ?? res?.duplicates ?? 0,
        invalidCoordsRemoved: res?.invalid_coordinates_removed ?? res?.invalid_coords ?? 0,
        missingValuesImputed: res?.missing_imputed ?? res?.missing_values ?? 0,
        timestamp: new Date().toLocaleTimeString()
      };
      setCleaningReport(report);
      setStatusMessage({
        type: 'success',
        text: `Data sanitization complete! Processed ${report.beforeCount} -> ${report.afterCount} clean records.`
      });
      await loadDataset();
    } catch (err) {
      setErrorMessage(err.userMessage || err.message || 'Failed to execute data cleaning pipeline');
    } finally {
      setCleaning(false);
    }
  };

  // Download Cleaned CSV
  const handleDownloadCleanedCSV = () => {
    if (!incidents || incidents.length === 0) {
      setErrorMessage('No loaded incidents available to download.');
      return;
    }

    try {
      const headers = ['incident_id', 'latitude', 'longitude', 'timestamp', 'incident_type', 'severity', 'cluster_id'];
      const csvRows = [headers.join(',')];

      incidents.forEach((item) => {
        const row = [
          item.incident_id || '',
          item.latitude ?? item.lat ?? '',
          item.longitude ?? item.lng ?? '',
          `"${item.timestamp || ''}"`,
          `"${item.incident_type || item.type || ''}"`,
          item.severity ?? 1,
          item.cluster_id ?? -1
        ];
        csvRows.push(row.join(','));
      });

      const blob = new Blob([csvRows.join('\n')], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.setAttribute('href', url);
      link.setAttribute('download', `lantern_corps_cleaned_${new Date().toISOString().slice(0, 10)}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch (err) {
      setErrorMessage('Failed to generate CSV export file: ' + err.message);
    }
  };

  // DataTable Preview Columns
  const previewColumns = useMemo(() => [
    {
      key: 'incident_id',
      label: 'Incident ID',
      sortable: true,
      mono: true,
      render: (val, row, idx) => val || `INC-${String(idx + 1).padStart(4, '0')}`
    },
    {
      key: 'timestamp',
      label: 'Occurrence Timestamp',
      sortable: true,
      render: (val) => formatDate(val)
    },
    {
      key: 'incident_type',
      label: 'Category',
      sortable: true,
      render: (val, row) => val || row.type || 'General Offense'
    },
    {
      key: 'severity',
      label: 'Severity',
      sortable: true,
      render: (val) => {
        const s = Number(val || 1);
        return (
          <span style={{ color: getSeverityColor(s), fontWeight: 600, fontFamily: 'JetBrains Mono, monospace' }}>
            ★ {s} / 5
          </span>
        );
      }
    },
    {
      key: 'coords',
      label: 'Coordinates (Lat, Lon)',
      sortable: false,
      mono: true,
      render: (_, row) => {
        const lat = row.latitude ?? row.lat;
        const lng = row.longitude ?? row.lng;
        return `${formatCoordinate(lat)}, ${formatCoordinate(lng)}`;
      }
    },
    {
      key: 'cluster_id',
      label: 'Cluster Assignment',
      sortable: true,
      mono: true,
      render: (val) => {
        if (val === undefined || val === null || val === -1) {
          return <span style={{ color: 'var(--text-muted)' }}>Noise (-1)</span>;
        }
        return <span style={{ color: 'var(--primary-600)', fontWeight: 600 }}>Cluster #{val}</span>;
      }
    }
  ], []);

  const previewData = useMemo(() => {
    return incidents.slice(0, 50);
  }, [incidents]);

  return (
    <div>
      {/* Page Header */}
      <div className="page-header">
        <h1>
          <Database size={28} color="var(--teal-400)" />
          Dataset Ingestion & Cleaning Pipeline
        </h1>
        <p>
          Upload raw incident logs, enforce spatial boundaries, remove coordinate duplicates, and export sanitized datasets.
        </p>
      </div>

      {errorMessage && <ErrorMessage message={errorMessage} onRetry={loadDataset} />}

      {statusMessage && (
        <div style={{
          padding: '12px 16px',
          background: 'rgba(16, 185, 129, 0.1)',
          border: '1px solid rgba(16, 185, 129, 0.3)',
          borderRadius: 'var(--radius-md)',
          color: '#34d399',
          fontSize: '0.85rem',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          marginBottom: '20px'
        }}>
          <CheckCircle2 size={16} />
          <span>{statusMessage.text}</span>
        </div>
      )}

      {/* Top Operations Split: Ingestion & Sanitization */}
      <div className="split-layout split-layout-half">
        {/* Upload Section */}
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Upload size={18} color="var(--primary-400)" />
              <span>CSV Ingestion Hub</span>
            </div>
          </div>

          <p style={{ fontSize: '0.825rem', color: 'var(--text-secondary)', marginBottom: '14px' }}>
            Upload raw crime records in standard comma-separated format for automated geospatial indexing.
          </p>

          {/* File Picker */}
          <div style={{
            border: '2px dashed var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '24px',
            textAlign: 'center',
            marginBottom: '16px',
            backgroundColor: 'var(--bg-input)'
          }}>
            <input
              type="file"
              ref={fileInputRef}
              accept=".csv"
              onChange={handleFileChange}
              style={{ display: 'none' }}
              id="dataset-csv-upload"
            />
            <FileText size={32} color="var(--primary-400)" style={{ margin: '0 auto 8px' }} />
            <div style={{ fontSize: '0.875rem', fontWeight: 500, marginBottom: '6px' }}>
              {selectedFile ? selectedFile.name : 'Select or drop incident CSV'}
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '12px' }}>
              {selectedFile ? `${(selectedFile.size / 1024).toFixed(1)} KB` : 'Maximum file size 25MB'}
            </div>
            <div style={{ display: 'flex', justifyContent: 'center', gap: '10px' }}>
              <button
                onClick={() => fileInputRef.current?.click()}
                className="btn btn-secondary btn-sm"
              >
                Browse Disk
              </button>
              {selectedFile && (
                <button
                  onClick={handleUpload}
                  disabled={uploading}
                  className="btn btn-teal btn-sm"
                >
                  {uploading ? <RefreshCw size={14} className="spinner-icon" /> : <Upload size={14} />}
                  Upload & Ingest
                </button>
              )}
            </div>
          </div>

          {/* Required Schema Specification Info Box */}
          <div style={{
            background: 'var(--bg-tertiary)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '12px 14px'
          }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Info size={14} color="var(--teal-400)" />
              <span>Mandatory CSV Column Headers</span>
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
              {REQUIRED_CSV_COLUMNS.map((col, i) => (
                <span
                  key={i}
                  style={{
                    fontSize: '0.7rem',
                    fontFamily: 'JetBrains Mono, monospace',
                    background: 'var(--bg-card)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: 'var(--radius-sm)',
                    padding: '2px 8px',
                    color: 'var(--text-secondary)'
                  }}
                  title={col.description}
                >
                  {col.name}
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* Cleaning & Export Section */}
        <div className="panel-card">
          <div className="panel-card-title">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sparkles size={18} color="var(--teal-400)" />
              <span>Data Sanitization Pipeline</span>
            </div>
          </div>

          <p style={{ fontSize: '0.825rem', color: 'var(--text-secondary)', marginBottom: '16px' }}>
            Applies coordinate range constraints (Delhi bbox), deduplicates redundant timestamps, and removes incomplete entries.
          </p>

          <div style={{ display: 'flex', gap: '12px', marginBottom: '20px', flexWrap: 'wrap' }}>
            <button
              onClick={handleCleanData}
              disabled={cleaning || incidents.length === 0}
              className="btn btn-primary"
            >
              {cleaning ? <RefreshCw size={16} className="spinner-icon" /> : <Sparkles size={16} />}
              Run Cleaning Routine
            </button>

            <button
              onClick={handleDownloadCleanedCSV}
              disabled={incidents.length === 0}
              className="btn btn-outline"
            >
              <Download size={16} />
              Download Cleaned CSV
            </button>
          </div>

          {/* Cleaning Summary Report */}
          <div style={{
            background: 'var(--bg-input)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-md)',
            padding: '16px'
          }}>
            <div style={{ fontSize: '0.785rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '10px', textTransform: 'uppercase' }}>
              Sanitization Audit Report
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '0.8125rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: 'var(--text-muted)' }}>Initial Raw Records:</span>
                <span style={{ fontFamily: 'JetBrains Mono, monospace', fontWeight: 600 }}>
                  {formatNumber(cleaningReport?.beforeCount ?? summary?.total_incidents ?? incidents.length)}
                </span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: 'var(--text-muted)' }}>Exact Coordinate Duplicates:</span>
                <span style={{ fontFamily: 'JetBrains Mono, monospace', color: '#f59e0b' }}>
                  -{cleaningReport?.duplicatesRemoved ?? summary?.duplicates_removed ?? 0}
                </span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: 'var(--text-muted)' }}>Out-of-Bounds / Invalid Coords:</span>
                <span style={{ fontFamily: 'JetBrains Mono, monospace', color: '#ef4444' }}>
                  -{cleaningReport?.invalidCoordsRemoved ?? summary?.invalid_coordinates ?? 0}
                </span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', borderTop: '1px solid var(--border-subtle)', paddingTop: '8px', marginTop: '4px' }}>
                <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>Final Valid Dataset:</span>
                <span style={{ fontFamily: 'JetBrains Mono, monospace', fontWeight: 700, color: '#16a34a' }}>
                  {formatNumber(cleaningReport?.afterCount ?? summary?.cleaned_count ?? incidents.length)} records
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Dataset Preview Table */}
      <div style={{ marginTop: '28px' }}>
        <div className="page-header" style={{ marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap' }}>
            <div>
              <h3>Loaded Dataset Sample Preview</h3>
              <p>Displaying first 50 rows of current spatial database.</p>
            </div>
            <button onClick={loadDataset} disabled={loading} className="btn btn-secondary btn-sm">
              <RefreshCw size={14} className={loading ? 'spinner-icon' : ''} />
              Reload Records
            </button>
          </div>
        </div>

        {loading ? (
          <LoadingSpinner message="Querying active incident table records..." />
        ) : (
          <DataTable
            columns={previewColumns}
            data={previewData}
            emptyMessage="No dataset records available. Upload a CSV file to begin analysis."
            pageSize={10}
          />
        )}
      </div>
    </div>
  );
}
