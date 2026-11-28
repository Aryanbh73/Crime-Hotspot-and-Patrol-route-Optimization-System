import api from './api';

/**
 * Fetch all loaded incidents
 */
export async function getIncidents() {
  const response = await api.get('/incidents');
  return response.data;
}

/**
 * Upload a CSV file of incidents
 */
export async function uploadIncidents(file) {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/incidents/upload', formData);
  return response.data;
}

/**
 * Trigger data cleaning pipeline
 */
export async function cleanIncidents() {
  const response = await api.post('/incidents/clean');
  return response.data;
}

/**
 * Get statistical summary of incident dataset
 */
export async function getIncidentSummary() {
  const response = await api.get('/incidents/summary');
  return response.data;
}
