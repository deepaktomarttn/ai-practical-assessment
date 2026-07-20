/**
 * Utilities for normalizing FastAPI error responses into a UI-friendly shape.
 */

/**
 * Map Pydantic validation errors to field-keyed messages.
 *
 * @param {Array<{ loc: string[], msg: string }>} detail
 * @returns {Record<string, string>}
 */
export function parseValidationErrors(detail) {
  if (!Array.isArray(detail)) {
    return {};
  }

  return detail.reduce((errors, item) => {
    if (!item?.loc || !item?.msg) {
      return errors;
    }

    const field = item.loc[item.loc.length - 1];
    if (field && field !== 'body') {
      errors[field] = item.msg;
    }
    return errors;
  }, {});
}

/**
 * @typedef {Object} NormalizedApiError
 * @property {number} status - HTTP status code, or 0 for network failures
 * @property {string} message - Human-readable error message
 * @property {Record<string, string>|null} fieldErrors - Validation errors keyed by field
 * @property {unknown} [rawDetail] - Original API `detail` payload when present
 */

/**
 * Convert an Axios error into a consistent application error object.
 * Supports JSON error bodies returned with `responseType: 'blob'`.
 *
 * @param {import('axios').AxiosError} error
 * @returns {Promise<NormalizedApiError>|NormalizedApiError}
 */
export async function parseApiError(error) {
  if (!error.response) {
    return {
      status: 0,
      message: error.code === 'ECONNABORTED'
        ? 'The request timed out. Please try again.'
        : 'Unable to reach the server. Check your connection and try again.',
      fieldErrors: null,
    };
  }

  let { status, data } = error.response;

  if (data instanceof Blob) {
    try {
      const text = await data.text();
      data = JSON.parse(text);
    } catch {
      data = null;
    }
  }

  const detail = data?.detail;

  if (status === 422 && Array.isArray(detail)) {
    return {
      status,
      message: 'Please correct the highlighted fields and try again.',
      fieldErrors: parseValidationErrors(detail),
      rawDetail: detail,
    };
  }

  if (typeof detail === 'string' && detail.trim()) {
    return {
      status,
      message: detail,
      fieldErrors: null,
      rawDetail: detail,
    };
  }

  return {
    status,
    message: 'An unexpected error occurred. Please try again.',
    fieldErrors: null,
    rawDetail: detail ?? null,
  };
}

/**
 * Error class thrown by the API client response interceptor.
 */
export class ApiError extends Error {
  /**
   * @param {NormalizedApiError} normalized
   * @param {import('axios').AxiosError} [cause]
   */
  constructor(normalized, cause) {
    super(normalized.message);
    this.name = 'ApiError';
    this.status = normalized.status;
    this.fieldErrors = normalized.fieldErrors;
    this.rawDetail = normalized.rawDetail;
    this.cause = cause;
  }
}
