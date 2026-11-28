import React from 'react';
import { getPriorityTier } from '../utils/formatters';

export default function PriorityBadge({ score, rank }) {
  const { label, colorClass } = getPriorityTier(score, rank);

  return (
    <span className={`badge ${colorClass}`} title={`Score: ${score ?? 'N/A'}${rank ? `, Rank: #${rank}` : ''}`}>
      <span style={{
        width: '6px',
        height: '6px',
        borderRadius: '50%',
        backgroundColor: 'currentColor'
      }} />
      {label}
      {rank !== undefined && rank !== null && (
        <span style={{ opacity: 0.8, fontSize: '0.7rem' }}>#{rank}</span>
      )}
    </span>
  );
}
