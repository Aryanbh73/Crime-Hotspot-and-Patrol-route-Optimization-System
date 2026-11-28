import api from './api';

/**
 * Fetch all nodes and edges in the road graph network
 */
export async function getNodes() {
  const response = await api.get('/routing/nodes');
  return response.data;
}

/**
 * Find shortest path between two nodes using Dijkstra's algorithm
 * @param {string|number} start - Source node ID
 * @param {string|number} end - Destination node ID
 */
export async function findShortestPath(start, end) {
  const payload = {
    start_node: start,
    end_node: end,
    start: start,
    end: end,
    source: start,
    destination: end
  };
  const response = await api.post('/routing/shortest-path', payload, {
    params: {
      start_node: start,
      end_node: end
    }
  });
  return response.data;
}

/**
 * Perform Breadth-First Search (BFS) starting at a specific node
 * @param {string|number} start - Origin node ID
 */
export async function getBfsTraversal(start) {
  const payload = {
    start_node: start,
    start: start
  };
  const response = await api.post('/routing/bfs', payload, {
    params: {
      start_node: start
    }
  });
  return response.data;
}

/**
 * Perform Depth-First Search (DFS) starting at a specific node
 * @param {string|number} start - Origin node ID
 */
export async function getDfsTraversal(start) {
  const payload = {
    start_node: start,
    start: start
  };
  const response = await api.post('/routing/dfs', payload, {
    params: {
      start_node: start
    }
  });
  return response.data;
}

/**
 * Calculate shortest feasible road route following actual roads via OpenStreetMap / OSRM
 * @param {Object} params - { start_lat, start_lon, end_lat, end_lon, start_name, end_name }
 */
export async function getRoadRoute(params) {
  const response = await api.post('/routing/road-route', params);
  return response.data;
}

/**
 * Calculate optimized multi-stop patrol route connecting priority crime hotspots
 * @param {Object} params - { stops: [{ name, lat, lon }], roundtrip: boolean }
 */
export async function getPatrolRoute(params) {
  const response = await api.post('/routing/patrol-route', params);
  return response.data;
}

/**
 * Fetch all available routing destinations (Priority Hotspots and Police Stations)
 */
export async function getRoutingLocations() {
  const response = await api.get('/routing/locations');
  return response.data;
}
