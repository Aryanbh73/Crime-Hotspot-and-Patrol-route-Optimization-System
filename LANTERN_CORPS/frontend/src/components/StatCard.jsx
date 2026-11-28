import React from 'react';

export default function StatCard({
  title,
  value,
  icon: Icon,
  color = '#0284c7',
  subtitle
}) {
  return (
    <div className="stat-card" style={{ '--accent-color': color }}>
      <div className="stat-card-accent-line" />
      <div className="stat-card-header">
        <span className="stat-card-title">{title}</span>
        {Icon && (
          <div className="stat-card-icon-wrap" style={{ color: color }}>
            {React.isValidElement(Icon) ? Icon : <Icon size={20} />}
          </div>
        )}
      </div>
      <div className="stat-card-value">{value ?? '—'}</div>
      {subtitle && <div className="stat-card-subtitle">{subtitle}</div>}
    </div>
  );
}
