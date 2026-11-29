import { apiClient, validateApiEnvelope } from './apiClient';
import type {
  APIResponse,
  DataStatusResponse,
  DataSourceInfo,
  HealthStatus,
} from '../types/api';

export const dataStatusService = {
  async getDataStatus(signal?: AbortSignal): Promise<APIResponse<DataStatusResponse>> {
    const { data } = await apiClient.get('/api/v1/data-status', { signal });
    return validateApiEnvelope<DataStatusResponse>(data);
  },

  async getSources(signal?: AbortSignal): Promise<APIResponse<DataSourceInfo[]>> {
    const { data } = await apiClient.get('/api/v1/sources', { signal });
    return validateApiEnvelope<DataSourceInfo[]>(data);
  },

  async getHealthStatus(signal?: AbortSignal): Promise<HealthStatus> {
    const { data } = await apiClient.get<HealthStatus>('/api/v1/health', { signal });
    return data;
  },
};
