import { apiClient, validateApiEnvelope } from './apiClient';
import type { APIResponse, ThreeDayPredictionResponse } from '../types/api';

export const predictionService = {
  async getThreeDayPrediction(
    commodity: string,
    market: string,
    signal?: AbortSignal
  ): Promise<APIResponse<ThreeDayPredictionResponse>> {
    const { data } = await apiClient.get('/api/v1/predictions/three-day', {
      params: { commodity, market },
      signal,
    });
    return validateApiEnvelope<ThreeDayPredictionResponse>(data);
  },
};
