/**
 * Centralized API configuration.
 * Values are loaded from Vite environment variables (VITE_*).
 */
const apiConfig = {
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: Number(import.meta.env.VITE_API_TIMEOUT) || 10000,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
};

export default apiConfig;
