import { apiClient, validateApiEnvelope } from './apiClient';
import type { APIResponse, MarketInsightsResponse } from '../types/api';

export const insightService = {
  async getMarketInsights(
    commodity: string,
    market: string,
    signal?: AbortSignal
  ): Promise<APIResponse<MarketInsightsResponse>> {
    const { data } = await apiClient.get('/api/v1/insights', {
      params: { commodity, market },
      signal,
    });
    return validateApiEnvelope<MarketInsightsResponse>(data);
  },
};
