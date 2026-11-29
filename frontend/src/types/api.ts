export interface ResponseMeta {
  source: string;
  data_as_of: string | null;
  retrieved_at: string | null;
  page?: number | null;
  page_size?: number | null;
  total_records?: number | null;
  total_pages?: number | null;
}

export interface APIResponse<T> {
  success: boolean;
  data: T;
  meta: ResponseMeta | null;
  error: string | null;
}

export interface StateItem {
  name: string;
  record_count: number;
  market_count: number;
}

export interface DistrictItem {
  state: string;
  name: string;
  record_count: number;
  market_count: number;
}

export interface MarketItem {
  name: string;
  district: string;
  state: string;
  record_count: number;
  latest_observation_date: string | null;
}

export interface CommodityItem {
  name: string;
  name_kn: string | null;
  category: string | null;
  market_count: number;
  record_count: number;
}

export type FreshnessStatus = 'fresh' | 'delayed' | 'stale' | 'missing_data';

export interface TodayPriceItem {
  state: string;
  district: string;
  market: string;
  commodity: string;
  variety: string;
  arrival_date: string;
  min_price: number;
  max_price: number;
  modal_price: number;
  price_unit: string;
  source: string;
  retrieval_timestamp: string;
  freshness_status: FreshnessStatus;
}

export interface HistoricalPricePoint {
  observation_date: string;
  modal_price: number | null;
  min_price: number | null;
  max_price: number | null;
  status: 'recorded' | 'missing_day';
}

export interface HistoricalPriceResponse {
  commodity: string;
  market: string;
  days_requested: number;
  records_found: number;
  status: 'complete' | 'insufficient_history';
  history: HistoricalPricePoint[];
}

export interface MarketComparisonItem {
  market: string;
  district: string;
  state: string;
  commodity: string;
  variety: string;
  min_price: number;
  max_price: number;
  modal_price: number;
  observation_date: string;
  price_unit: string;
  freshness_status: FreshnessStatus;
}

export interface PredictedDay {
  predicted_date: string;
  predicted_modal_price: number | null;
  lower_bound: number | null;
  upper_bound: number | null;
}

export interface ThreeDayPredictionResponse {
  commodity: string;
  market: string;
  district: string | null;
  state: string | null;
  base_observation_date: string | null;
  model_name: string | null;
  model_evaluation_info: string | null;
  prediction_created_at: string | null;
  status: 'active' | 'insufficient_data';
  forecasts: PredictedDay[];
}

export interface InsightItem {
  type: string;
  title: string;
  description: string;
  severity: 'info' | 'positive' | 'warning' | 'urgent';
  supporting_data: Record<string, unknown>;
}

export interface MarketInsightsResponse {
  commodity: string;
  market: string;
  generated_at: string;
  insights: InsightItem[];
  disclaimer: string;
}

export interface DataStatusResponse {
  last_sync_timestamp: string | null;
  latest_observation_date: string | null;
  source_status: 'operational' | 'delayed' | 'error';
  total_records_ingested: number;
  total_records_rejected: number;
  data_freshness: FreshnessStatus;
  retrieval_timestamp: string;
  active_sources: number;
}

export interface DataSourceInfo {
  name: string;
  description: string;
  publisher: string;
  catalog_id: string;
  endpoint_url: string;
  update_cadence: string;
  is_real_time: boolean;
  disclaimer: string;
}

export interface HealthStatus {
  status: string;
  version: string;
  environment: string;
  database: {
    status: string;
    driver?: string;
  };
  services: Record<string, string>;
  uptime_seconds?: number;
}
