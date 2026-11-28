import api from './api';

/**
 * Trigger DBSCAN hotspot detection
 * @param {number} epsKm - Epsilon radius in kilometers (default: 1.0)
 * @param {number} minSamples - Minimum samples to form a dense core (default: 3)
 */
export async function detectHotspots(epsKm = 1.0, minSamples = 3) {
  const payload = {
    eps_km: Number(epsKm),
    min_samples: Number(minSamples),
    epsKm: Number(epsKm),
    minSamples: Number(minSamples)
  };
  const response = await api.post('/hotspots/detect', payload, {
    params: {
      eps_km: Number(epsKm),
      min_samples: Number(minSamples)
    }
  });
  return response.data;
}

/**
 * Fetch list of detected hotspots/clusters
 */
export async function getHotspots() {
  const response = await api.get('/hotspots');
  return response.data;
}

/**
 * Fetch detailed metrics for a specific hotspot cluster
 */
export async function getHotspotById(id) {
  const response = await api.get(`/hotspots/${id}`);
  return response.data;
}
