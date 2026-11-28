import React from 'react';

export default function ChartCard({
  title,
  children,
  subtitle,
  action
}) {
  return (
    <div className="chart-card">
      <div className="chart-card-header">
        <div>
          <h3 className="chart-card-title">{title}</h3>
          {subtitle && <span className="chart-card-subtitle">{subtitle}</span>}
        </div>
        {action && <div>{action}</div>}
      </div>
      <div className="chart-card-body">
        {children}
      </div>
    </div>
  );
}
