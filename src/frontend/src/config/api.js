/**
 * Parse and validate API configuration from Vite environment variables.
 */

const DEFAULT_BASE_URL = '/api/v1';
const DEFAULT_TIMEOUT_MS = 10000;

function parseTimeout(value, fallback) {
  const parsed = Number(value);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
}

function parseBaseUrl(value) {
  if (typeof value === 'string' && value.trim()) {
    return value.trim().replace(/\/$/, '');
  }
  return DEFAULT_BASE_URL;
}

export const API_BASE_URL = parseBaseUrl(import.meta.env.VITE_API_BASE_URL);
export const API_TIMEOUT = parseTimeout(import.meta.env.VITE_API_TIMEOUT, DEFAULT_TIMEOUT_MS);

export const DEFAULT_HEADERS = {
  'Content-Type': 'application/json',
  Accept: 'application/json',
};

const apiConfig = {
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUT,
  headers: { ...DEFAULT_HEADERS },
};

export default apiConfig;
