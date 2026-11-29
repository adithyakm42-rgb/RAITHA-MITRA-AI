import { apiClient, validateApiEnvelope } from './apiClient';
import type { APIResponse, CommodityItem } from '../types/api';

export const commodityService = {
  async getCommodities(
    category?: string,
    state?: string,
    signal?: AbortSignal
  ): Promise<APIResponse<CommodityItem[]>> {
    const params: Record<string, string> = {};
    if (category && category !== 'all') params.category = category;
    if (state && state !== 'all') params.state = state;
    const { data } = await apiClient.get('/api/v1/commodities', { params, signal });
    return validateApiEnvelope<CommodityItem[]>(data);
  },
};
