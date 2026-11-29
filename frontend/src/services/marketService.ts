import { apiClient, validateApiEnvelope } from './apiClient';
import type { APIResponse, StateItem, DistrictItem, MarketItem } from '../types/api';

export const marketService = {
  async getStates(signal?: AbortSignal): Promise<APIResponse<StateItem[]>> {
    const { data } = await apiClient.get('/api/v1/states', { signal });
    return validateApiEnvelope<StateItem[]>(data);
  },

  async getDistricts(state?: string, signal?: AbortSignal): Promise<APIResponse<DistrictItem[]>> {
    const params = state && state !== 'all' ? { state } : {};
    const { data } = await apiClient.get('/api/v1/districts', { params, signal });
    return validateApiEnvelope<DistrictItem[]>(data);
  },

  async getMarkets(
    state?: string,
    district?: string,
    signal?: AbortSignal
  ): Promise<APIResponse<MarketItem[]>> {
    const params: Record<string, string> = {};
    if (state && state !== 'all') params.state = state;
    if (district && district !== 'all') params.district = district;
    const { data } = await apiClient.get('/api/v1/markets', { params, signal });
    return validateApiEnvelope<MarketItem[]>(data);
  },
};
