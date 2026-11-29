import { apiClient, validateApiEnvelope } from './apiClient';
import type {
  APIResponse,
  TodayPriceItem,
  HistoricalPriceResponse,
  MarketComparisonItem,
} from '../types/api';

export interface TodayPricesParams {
  state?: string;
  district?: string;
  market?: string;
  commodity?: string;
  variety?: string;
  page?: number;
  page_size?: number;
}

export interface ComparePricesParams {
  commodity: string;
  state?: string;
  district?: string;
  variety?: string;
  sort_by?: 'modal_price' | 'min_price' | 'max_price' | 'market';
  order?: 'asc' | 'desc';
  page?: number;
  page_size?: number;
}

export const priceService = {
  async getTodayPrices(
    params: TodayPricesParams = {},
    signal?: AbortSignal
  ): Promise<APIResponse<TodayPriceItem[]>> {
    const cleanParams = Object.fromEntries(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== '' && v !== 'all')
    );
    const { data } = await apiClient.get('/api/v1/prices/today', {
      params: cleanParams,
      signal,
    });
    return validateApiEnvelope<TodayPriceItem[]>(data);
  },

  async getPriceHistory(
    commodity: string,
    market: string,
    days = 3,
    signal?: AbortSignal
  ): Promise<APIResponse<HistoricalPriceResponse>> {
    const { data } = await apiClient.get('/api/v1/prices/history', {
      params: { commodity, market, days },
      signal,
    });
    return validateApiEnvelope<HistoricalPriceResponse>(data);
  },

  async compareMarketPrices(
    params: ComparePricesParams,
    signal?: AbortSignal
  ): Promise<APIResponse<MarketComparisonItem[]>> {
    const cleanParams = Object.fromEntries(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== '' && v !== 'all')
    );
    const { data } = await apiClient.get('/api/v1/prices/compare', {
      params: cleanParams,
      signal,
    });
    return validateApiEnvelope<MarketComparisonItem[]>(data);
  },
};
