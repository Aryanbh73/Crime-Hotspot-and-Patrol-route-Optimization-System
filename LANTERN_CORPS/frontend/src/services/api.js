import axios from 'axios';
import { API_BASE_URL } from '../utils/constants';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  }
});

// Request Interceptor
api.interceptors.request.use(
  (config) => {
    // If sending FormData, let the browser set Content-Type with boundary
    if (config.data instanceof FormData) {
      delete config.headers['Content-Type'];
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response Interceptor for centralized logging and error extraction
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    let errorMessage = 'An unexpected network error occurred.';
    if (error.response) {
      // Backend returned an error response
      errorMessage = error.response.data?.detail || error.response.data?.message || `Server Error (${error.response.status})`;
    } else if (error.request) {
      // Backend unreachable or timed out
      errorMessage = 'Backend service is unreachable. Please verify that the FastAPI backend is running on 127.0.0.1:8000.';
    } else {
      errorMessage = error.message;
    }
    
    // Attach user-friendly error message to the error object
    error.userMessage = errorMessage;
    return Promise.reject(error);
  }
);

export default api;
export { api };
