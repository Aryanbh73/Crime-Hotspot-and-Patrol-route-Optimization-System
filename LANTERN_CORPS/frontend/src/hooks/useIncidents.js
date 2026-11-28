import { useState, useEffect, useCallback } from 'react';
import { getIncidents, getIncidentSummary } from '../services/incidentService';

export function useIncidents() {
  const [incidents, setIncidents] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [incidentsData, summaryData] = await Promise.all([
        getIncidents().catch((err) => {
          console.warn('Could not load incidents directly:', err.message);
          return null;
        }),
        getIncidentSummary().catch((err) => {
          console.warn('Could not load incident summary:', err.message);
          return null;
        })
      ]);

      if (incidentsData) {
        // Handle array or wrapped object { incidents: [...] } or { data: [...] }
        const list = Array.isArray(incidentsData)
          ? incidentsData
          : (incidentsData.incidents || incidentsData.data || []);
        setIncidents(list);
      }

      if (summaryData) {
        setSummary(summaryData);
      }

      if (!incidentsData && !summaryData) {
        throw new Error('Failed to connect to incident data service.');
      }
    } catch (err) {
      setError(err.userMessage || err.message || 'Error loading incident data');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return {
    incidents,
    summary,
    loading,
    error,
    refresh: fetchData
  };
}

export default useIncidents;
