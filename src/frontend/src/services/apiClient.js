import axios from 'axios';
import apiConfig from '../config/api';
import { ApiError, parseApiError } from '../utils/apiError';
import { getCurrentUserId } from './userContext';

/**
 * Shared Axios instance for all backend communication.
 *
 * - Base URL and timeout come from `config/api.js` (Vite env vars)
 * - Default JSON headers are applied to every request
 * - Request interceptor attaches `X-User-Id` when a current user is set
 * - Response interceptor normalizes FastAPI errors into `ApiError`
 */
const apiClient = axios.create({
  baseURL: apiConfig.baseURL,
  timeout: apiConfig.timeout,
  headers: { ...apiConfig.headers },
});

apiClient.interceptors.request.use(
  (config) => {
    const userId = getCurrentUserId();
    if (userId != null) {
      config.headers['X-User-Id'] = userId;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (!axios.isAxiosError(error)) {
      return Promise.reject(error);
    }

    const normalized = await parseApiError(error);
    return Promise.reject(new ApiError(normalized, error));
  },
);

export default apiClient;
