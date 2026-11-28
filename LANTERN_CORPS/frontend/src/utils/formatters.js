import { CLUSTER_COLORS, NOISE_COLOR, SEVERITY_LABELS } from './constants';

/**
 * Format a number to locale string with optional decimals
 */
export function formatNumber(num, decimals = 0) {
  if (num === null || num === undefined || isNaN(Number(num))) {
    return '0';
  }
  const n = Number(num);
  return n.toLocaleString('en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  });
}

/**
 * Format date string into human-readable format
 */
export function formatDate(dateStr) {
  if (!dateStr) return 'N/A';
  try {
    const d = new Date(dateStr);
    if (isNaN(d.getTime())) return String(dateStr);
    return d.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  } catch {
    return String(dateStr);
  }
}

/**
 * Format GPS coordinates to fixed decimal places
 */
export function formatCoordinate(coord, decimals = 4) {
  if (coord === null || coord === undefined || isNaN(Number(coord))) {
    return '0.0000';
  }
  return Number(coord).toFixed(decimals);
}

/**
 * Truncate text with ellipsis
 */
export function truncateText(text, maxLength = 30) {
  if (!text) return '';
  if (String(text).length <= maxLength) return String(text);
  return String(text).slice(0, maxLength) + '...';
}

/**
 * Return color for cluster ID (-1 is noise)
 */
export function getColorForCluster(clusterId) {
  const id = Number(clusterId);
  if (isNaN(id) || id === -1) {
    return NOISE_COLOR;
  }
  return CLUSTER_COLORS[Math.abs(id) % CLUSTER_COLORS.length];
}

/**
 * Return color for severity 1-5
 */
export function getSeverityColor(severity) {
  const sev = Math.round(Number(severity));
  if (SEVERITY_LABELS[sev]) {
    return SEVERITY_LABELS[sev].color;
  }
  if (severity >= 4.5) return '#ef4444';
  if (severity >= 3.5) return '#f97316';
  if (severity >= 2.5) return '#f59e0b';
  if (severity >= 1.5) return '#06b6d4';
  return '#10b981';
}

/**
 * Return color based on normalized priority score (supports both 0-1 and 0-100 scales)
 */
export function getPriorityColor(score) {
  const s = Number(score) || 0;
  const val = s > 1.0 ? s : s * 100.0;
  if (val >= 70) return '#ef4444'; // Critical
  if (val >= 50) return '#f97316'; // High
  if (val >= 30) return '#eab308'; // Medium
  return '#10b981';                // Low
}

/**
 * Determine priority rank label and CSS class
 */
export function getPriorityTier(score, rank) {
  const s = Number(score) || 0;
  const val = s > 1.0 ? s : s * 100.0;

  if (val >= 70) return { label: 'Critical', colorClass: 'badge-critical' };
  if (val >= 50) return { label: 'High', colorClass: 'badge-high' };
  if (val >= 30) return { label: 'Medium', colorClass: 'badge-medium' };
  return { label: 'Low', colorClass: 'badge-low' };
}
