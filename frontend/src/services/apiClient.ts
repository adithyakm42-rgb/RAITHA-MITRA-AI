import axios, { AxiosError } from 'axios';
import type { APIResponse } from '../types/api';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export class ApiClientError extends Error {
  statusCode?: number;
  isNetworkError: boolean;

  constructor(message: string, statusCode?: number, isNetworkError = false) {
    super(message);
    this.name = 'ApiClientError';
    this.statusCode = statusCode;
    this.isNetworkError = isNetworkError;
  }
}

export const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
});

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<{ detail?: string; error?: string }>) => {
    if (axios.isCancel(error)) {
      return Promise.reject(error);
    }
    if (!error.response) {
      return Promise.reject(
        new ApiClientError(
          'Unable to connect to the RAITHA MITRA market server. Please check your connection.',
          undefined,
          true
        )
      );
    }
    const status = error.response.status;
    const detail =
      error.response.data?.detail ||
      error.response.data?.error ||
      error.message ||
      'An unexpected server error occurred.';
    return Promise.reject(new ApiClientError(detail, status, false));
  }
);

export function validateApiEnvelope<T>(payload: unknown): APIResponse<T> {
  if (!payload || typeof payload !== 'object' || !('success' in payload) || !('data' in payload)) {
    throw new ApiClientError('Received malformed response envelope from server.');
  }
  const envelope = payload as APIResponse<T>;
  if (!envelope.success && envelope.error) {
    throw new ApiClientError(envelope.error);
  }
  return envelope;
}
