import { useState, useEffect, useCallback } from 'react';
import { getHotspots } from '../services/hotspotService';

export function useHotspots() {
  const [hotspots, setHotspots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getHotspots();
      // Handle array or wrapped response object
      const list = Array.isArray(data)
        ? data
        : (data.hotspots || data.clusters || data.data || []);
      setHotspots(list);
    } catch (err) {
      setError(err.userMessage || err.message || 'Error loading hotspot clusters');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return {
    hotspots,
    loading,
    error,
    refresh: fetchData
  };
}

export default useHotspots;
