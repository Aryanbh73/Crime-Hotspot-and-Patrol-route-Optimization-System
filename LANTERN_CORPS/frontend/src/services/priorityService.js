import api from './api';

/**
 * Fetch current priority areas ranked by Max Heap / Priority Score
 */
export async function getPriorities() {
  const response = await api.get('/priority');
  return response.data;
}

/**
 * Calculate priority rankings using configurable weights
 * @param {Object} weights - { frequency_weight, severity_weight, recency_weight }
 */
export async function calculatePriorities(weights) {
  const freq = weights.frequency_weight ?? weights.frequency ?? 0.4;
  const sev = weights.severity_weight ?? weights.severity ?? 0.4;
  const rec = weights.recency_weight ?? weights.recency ?? 0.2;

  const payload = {
    frequency_weight: Number(freq),
    severity_weight: Number(sev),
    recency_weight: Number(rec),
    frequency: Number(freq),
    severity: Number(sev),
    recency: Number(rec),
    ...weights
  };

  const response = await api.post('/priority/calculate', payload, {
    params: {
      frequency_weight: Number(freq),
      severity_weight: Number(sev),
      recency_weight: Number(rec)
    }
  });
  return response.data;
}
