import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  ArrowRight,
  RotateCcw,
  HeartHandshake,
  SlidersHorizontal,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { priceService } from '../services/priceService';
import { predictionService } from '../services/predictionService';
import { insightService } from '../services/insightService';
import { dataStatusService } from '../services/dataStatusService';
import type { TodayPriceItem } from '../types/api';
import { StateSelector } from '../components/selectors/StateSelector';
import { DistrictSelector } from '../components/selectors/DistrictSelector';
import { MarketSelector } from '../components/selectors/MarketSelector';
import { CropSearch } from '../components/selectors/CropSearch';
import { MarketPriceCard } from '../components/market/MarketPriceCard';
import { MarketComparisonTable } from '../components/market/MarketComparisonTable';
import { PriceHistoryChart } from '../components/charts/PriceHistoryChart';
import { PredictionChart } from '../components/predictions/PredictionChart';
import { MarketingInsightCard } from '../components/insights/MarketingInsightCard';
import { DataFreshnessIndicator } from '../components/common/DataFreshnessIndicator';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';
import { formatCommodityLabel } from '../utils/formatters';

const EMPTY_TODAY_PRICES: TodayPriceItem[] = [];

export const FarmerDashboard: React.FC = () => {
  const { language, t } = useLanguage();

  const [selectedState, setSelectedState] = useState<string>('all');
  const [selectedDistrict, setSelectedDistrict] = useState<string>('all');
  const [selectedMarket, setSelectedMarket] = useState<string>('all');
  const [cropSearch, setCropSearch] = useState<string>('');
  const [activePair, setActivePair] = useState<{ commodity: string; market: string } | null>(null);
  const [compareOrder, setCompareOrder] = useState<'asc' | 'desc'>('desc');

  // Health & freshness telemetry
  const healthQuery = useQuery({
    queryKey: ['health'],
    queryFn: ({ signal }) => dataStatusService.getHealthStatus(signal),
    retry: 1,
    staleTime: 60_000,
  });

  const dataStatusQuery = useQuery({
    queryKey: ['data-status'],
    queryFn: ({ signal }) => dataStatusService.getDataStatus(signal),
    retry: 1,
    staleTime: 60_000,
  });

  // Reference selectors
  const statesQuery = useQuery({
    queryKey: ['states'],
    queryFn: ({ signal }) => marketService.getStates(signal),
    staleTime: 120_000,
  });

  const districtsQuery = useQuery({
    queryKey: ['districts', selectedState],
    queryFn: ({ signal }) => marketService.getDistricts(selectedState, signal),
    staleTime: 120_000,
  });

  const marketsQuery = useQuery({
    queryKey: ['markets', selectedState, selectedDistrict],
    queryFn: ({ signal }) => marketService.getMarkets(selectedState, selectedDistrict, signal),
    staleTime: 120_000,
  });

  const commoditiesQuery = useQuery({
    queryKey: ['commodities', selectedState],
    queryFn: ({ signal }) => commodityService.getCommodities(undefined, selectedState, signal),
    staleTime: 120_000,
  });

  // Today's latest prices
  const todayPricesQuery = useQuery({
    queryKey: ['prices', 'today', selectedState, selectedDistrict, selectedMarket, cropSearch],
    queryFn: ({ signal }) =>
      priceService.getTodayPrices(
        {
          state: selectedState,
          district: selectedDistrict,
          market: selectedMarket,
          commodity: cropSearch,
          page: 1,
          page_size: 6,
        },
        signal
      ),
  });

  const todayItems = todayPricesQuery.data?.data ?? EMPTY_TODAY_PRICES;

  // Default selected commodity+market pair automatically from the first verified record returned
  useEffect(() => {
    if (todayItems.length > 0) {
      const first = todayItems[0];
      if (
        !activePair ||
        !todayItems.some(
          (i) => i.commodity === activePair.commodity && i.market === activePair.market
        )
      ) {
        setActivePair({ commodity: first.commodity, market: first.market });
      }
    } else if (cropSearch && selectedMarket !== 'all') {
      setActivePair({ commodity: cropSearch, market: selectedMarket });
    } else {
      setActivePair(null);
    }
  }, [todayItems, cropSearch, selectedMarket]);

  const effectiveCommodity = activePair?.commodity || cropSearch;
  const effectiveMarket = activePair?.market || (selectedMarket !== 'all' ? selectedMarket : '');

  // 3-Day Price History
  const historyQuery = useQuery({
    queryKey: ['prices', 'history', effectiveCommodity, effectiveMarket, 3],
    queryFn: ({ signal }) => priceService.getPriceHistory(effectiveCommodity, effectiveMarket, 3, signal),
    enabled: Boolean(effectiveCommodity && effectiveMarket),
  });

  // Next 3-Day Prediction
  const predictionQuery = useQuery({
    queryKey: ['predictions', 'three-day', effectiveCommodity, effectiveMarket],
    queryFn: ({ signal }) =>
      predictionService.getThreeDayPrediction(effectiveCommodity, effectiveMarket, signal),
    enabled: Boolean(effectiveCommodity && effectiveMarket),
  });

  // Nearby Market Comparison
  const comparisonQuery = useQuery({
    queryKey: ['prices', 'compare', effectiveCommodity, selectedState, compareOrder],
    queryFn: ({ signal }) =>
      priceService.compareMarketPrices(
        {
          commodity: effectiveCommodity,
          state: selectedState,
          sort_by: 'modal_price',
          order: compareOrder,
          page: 1,
          page_size: 8,
        },
        signal
      ),
    enabled: Boolean(effectiveCommodity),
  });

  // Marketing Insights
  const insightsQuery = useQuery({
    queryKey: ['insights', effectiveCommodity, effectiveMarket],
    queryFn: ({ signal }) =>
      insightService.getMarketInsights(effectiveCommodity, effectiveMarket, signal),
    enabled: Boolean(effectiveCommodity && effectiveMarket),
  });

  const handleStateChange = (stateVal: string) => {
    setSelectedState(stateVal);
    setSelectedDistrict('all');
    setSelectedMarket('all');
  };

  const handleDistrictChange = (districtVal: string) => {
    setSelectedDistrict(districtVal);
    setSelectedMarket('all');
  };

  const resetFilters = () => {
    setSelectedState('all');
    setSelectedDistrict('all');
    setSelectedMarket('all');
    setCropSearch('');
  };

  const handleSelectPriceCard = (item: TodayPriceItem) => {
    setActivePair({ commodity: item.commodity, market: item.market });
  };

  const freshnessStatus = dataStatusQuery.data?.data?.data_freshness ?? 'missing_data';
  const latestObsDate = dataStatusQuery.data?.data?.latest_observation_date;
  const retrievalTs = dataStatusQuery.data?.data?.retrieval_timestamp;

  return (
    <div className="space-y-8 pb-10">
      {/* 1 & 12: Welcome Banner + Live Status + Freshness Indicator */}
      <section className="bg-gradient-to-r from-forest-950 via-forest-900 to-emerald-800 rounded-3xl p-6 sm:p-8 text-white shadow-farmer-card border border-emerald-700/50">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-5">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-800/80 text-emerald-100 text-xs font-bold border border-emerald-500/40">
              <HeartHandshake className="w-3.5 h-3.5 text-amber-300" aria-hidden="true" />
              <span>{t('app.government_badge')}</span>
            </div>
            <h1 className="text-2xl sm:text-3xl lg:text-4xl font-black tracking-tight">
              {t('dashboard.welcome')}
            </h1>
            <p className="text-sm sm:text-base text-emerald-100/90 font-medium max-w-2xl">
              {t('dashboard.subtitle')}
            </p>
          </div>

          <div className="flex flex-col sm:flex-row lg:flex-col items-start sm:items-center lg:items-end gap-2.5">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-forest-950/75 border border-emerald-600/50 text-xs font-bold">
              <span
                className={`w-2.5 h-2.5 rounded-full ${
                  healthQuery.data?.status === 'healthy' ? 'bg-emerald-400' : 'bg-amber-400'
                }`}
              />
              <span>
                {healthQuery.data?.status === 'healthy'
                  ? t('dashboard.system_online')
                  : t('dashboard.system_offline')}
              </span>
            </div>

            <DataFreshnessIndicator
              status={freshnessStatus}
              observationDate={latestObsDate}
              retrievalTimestamp={retrievalTs}
            />
          </div>
        </div>
      </section>

      {/* 3, 4, 5, 6: Filter & Search Controls */}
      <section
        aria-labelledby="dashboard-filters-heading"
        className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card space-y-4"
      >
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <h2
            id="dashboard-filters-heading"
            className="text-base sm:text-lg font-extrabold text-forest-950 flex items-center gap-2"
          >
            <SlidersHorizontal className="w-5 h-5 text-emerald-700" aria-hidden="true" />
            <span>{t('dashboard.filters_title')}</span>
          </h2>
          <button
            type="button"
            onClick={resetFilters}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-cream-100 hover:bg-cream-200 text-forest-900 text-xs font-bold border border-emerald-200 transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{t('dashboard.reset_filters')}</span>
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StateSelector
            states={statesQuery.data?.data ?? []}
            value={selectedState}
            onChange={handleStateChange}
            disabled={statesQuery.isLoading}
          />
          <DistrictSelector
            districts={districtsQuery.data?.data ?? []}
            value={selectedDistrict}
            onChange={handleDistrictChange}
            disabled={districtsQuery.isLoading}
          />
          <MarketSelector
            markets={marketsQuery.data?.data ?? []}
            value={selectedMarket}
            onChange={setSelectedMarket}
            disabled={marketsQuery.isLoading}
          />
          <CropSearch
            value={cropSearch}
            onChange={setCropSearch}
            commodities={commoditiesQuery.data?.data ?? []}
          />
        </div>
      </section>

      {/* 7: Today's Price Cards */}
      <section aria-labelledby="section-today-heading" className="space-y-4">
        <div className="flex items-center justify-between gap-3 flex-wrap">
          <div>
            <h2 id="section-today-heading" className="text-xl sm:text-2xl font-black text-forest-950">
              {t('dashboard.section_today')}
            </h2>
            {todayItems.length > 0 && (
              <p className="text-xs sm:text-sm text-slate-600 font-medium">
                {t('dashboard.click_card_hint')}
              </p>
            )}
          </div>
          <Link
            to="/prices/today"
            className="inline-flex items-center gap-1.5 text-sm font-bold text-emerald-800 hover:text-emerald-950 hover:underline"
          >
            <span>{t('dashboard.view_all')}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </Link>
        </div>

        {todayPricesQuery.isLoading ? (
          <LoadingSkeleton count={3} variant="card" />
        ) : todayPricesQuery.isError ? (
          <ErrorState
            message={todayPricesQuery.error?.message}
            onRetry={() => todayPricesQuery.refetch()}
          />
        ) : todayItems.length === 0 ? (
          <EmptyState onReset={resetFilters} />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {todayItems.map((item) => {
              const isSelected =
                effectiveCommodity === item.commodity && effectiveMarket === item.market;
              return (
                <MarketPriceCard
                  key={`${item.market}-${item.commodity}-${item.variety}-${item.arrival_date}`}
                  item={item}
                  selected={isSelected}
                  onSelect={handleSelectPriceCard}
                />
              );
            })}
          </div>
        )}
      </section>

      {/* Active Context Pill */}
      {effectiveCommodity && (
        <div className="px-4 py-3 rounded-2xl bg-emerald-900 text-white text-xs sm:text-sm font-bold flex flex-wrap items-center gap-2 shadow-sm">
          <span className="text-emerald-200">{t('dashboard.selected_pair')}:</span>
          <span className="px-2.5 py-0.5 rounded-full bg-amber-400 text-forest-950">
            {formatCommodityLabel(effectiveCommodity, language)}
          </span>
          {effectiveMarket && (
            <span className="px-2.5 py-0.5 rounded-full bg-emerald-700 text-white">
              {effectiveMarket}
            </span>
          )}
        </div>
      )}

      {/* 8 & 9: 3-Day Price History + 3-Day AI Prediction */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section aria-labelledby="section-history-heading" className="space-y-3">
          <div className="flex items-center justify-between gap-2">
            <h2 id="section-history-heading" className="text-xl font-black text-forest-950">
              {t('dashboard.section_history')}
            </h2>
            <Link
              to={`/prices/history${
                effectiveCommodity && effectiveMarket
                  ? `?commodity=${encodeURIComponent(effectiveCommodity)}&market=${encodeURIComponent(effectiveMarket)}`
                  : ''
              }`}
              className="inline-flex items-center gap-1 text-xs sm:text-sm font-bold text-emerald-800 hover:underline"
            >
              <span>{t('dashboard.view_all')}</span>
              <ArrowRight className="w-4 h-4" aria-hidden="true" />
            </Link>
          </div>

          {!effectiveCommodity || !effectiveMarket ? (
            <div className="glass-panel rounded-3xl p-6 text-sm font-semibold text-slate-600">
              {t('history.select_prompt')}
            </div>
          ) : historyQuery.isLoading ? (
            <LoadingSkeleton variant="chart" />
          ) : historyQuery.isError ? (
            <ErrorState
              message={historyQuery.error?.message}
              onRetry={() => historyQuery.refetch()}
            />
          ) : historyQuery.data?.data ? (
            <PriceHistoryChart historyData={historyQuery.data.data} />
          ) : null}
        </section>

        <section aria-labelledby="section-prediction-heading" className="space-y-3">
          <div className="flex items-center justify-between gap-2">
            <h2 id="section-prediction-heading" className="text-xl font-black text-forest-950">
              {t('dashboard.section_prediction')}
            </h2>
            <Link
              to={`/predictions${
                effectiveCommodity && effectiveMarket
                  ? `?commodity=${encodeURIComponent(effectiveCommodity)}&market=${encodeURIComponent(effectiveMarket)}`
                  : ''
              }`}
              className="inline-flex items-center gap-1 text-xs sm:text-sm font-bold text-emerald-800 hover:underline"
            >
              <span>{t('dashboard.view_all')}</span>
              <ArrowRight className="w-4 h-4" aria-hidden="true" />
            </Link>
          </div>

          {!effectiveCommodity || !effectiveMarket ? (
            <div className="glass-panel rounded-3xl p-6 text-sm font-semibold text-slate-600">
              {t('prediction.select_prompt')}
            </div>
          ) : predictionQuery.isLoading ? (
            <LoadingSkeleton variant="chart" />
          ) : predictionQuery.isError ? (
            <ErrorState
              message={predictionQuery.error?.message}
              onRetry={() => predictionQuery.refetch()}
            />
          ) : predictionQuery.data?.data ? (
            <PredictionChart prediction={predictionQuery.data.data} />
          ) : null}
        </section>
      </div>

      {/* 11: Marketing Insights */}
      <section aria-labelledby="section-insights-heading" className="space-y-4">
        <div className="flex items-center justify-between gap-2">
          <h2 id="section-insights-heading" className="text-xl sm:text-2xl font-black text-forest-950">
            {t('dashboard.section_insights')}
          </h2>
          <Link
            to={`/insights${
              effectiveCommodity && effectiveMarket
                ? `?commodity=${encodeURIComponent(effectiveCommodity)}&market=${encodeURIComponent(effectiveMarket)}`
                : ''
            }`}
            className="inline-flex items-center gap-1 text-xs sm:text-sm font-bold text-emerald-800 hover:underline"
          >
            <span>{t('dashboard.view_all')}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </Link>
        </div>

        {!effectiveCommodity || !effectiveMarket ? (
          <div className="glass-panel rounded-3xl p-6 text-sm font-semibold text-slate-600">
            {t('insights.select_prompt')}
          </div>
        ) : insightsQuery.isLoading ? (
          <LoadingSkeleton count={2} variant="card" />
        ) : insightsQuery.isError ? (
          <ErrorState
            message={insightsQuery.error?.message}
            onRetry={() => insightsQuery.refetch()}
          />
        ) : insightsQuery.data?.data ? (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {insightsQuery.data.data.insights.map((ins, idx) => (
                <MarketingInsightCard key={`${ins.type}-${idx}`} insight={ins} />
              ))}
            </div>
            <p className="text-xs text-slate-500 font-medium px-2">
              {insightsQuery.data.data.disclaimer}
            </p>
          </div>
        ) : null}
      </section>

      {/* 10: Nearby Market Comparison */}
      <section aria-labelledby="section-compare-heading" className="space-y-4">
        <div className="flex items-center justify-between gap-2">
          <h2 id="section-compare-heading" className="text-xl sm:text-2xl font-black text-forest-950">
            {t('dashboard.section_compare')}
          </h2>
          <Link
            to={`/compare${effectiveCommodity ? `?commodity=${encodeURIComponent(effectiveCommodity)}` : ''}`}
            className="inline-flex items-center gap-1 text-xs sm:text-sm font-bold text-emerald-800 hover:underline"
          >
            <span>{t('dashboard.view_all')}</span>
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </Link>
        </div>

        {!effectiveCommodity ? (
          <div className="glass-panel rounded-3xl p-6 text-sm font-semibold text-slate-600">
            {t('compare.select_commodity_prompt')}
          </div>
        ) : comparisonQuery.isLoading ? (
          <LoadingSkeleton count={4} variant="table" />
        ) : comparisonQuery.isError ? (
          <ErrorState
            message={comparisonQuery.error?.message}
            onRetry={() => comparisonQuery.refetch()}
          />
        ) : (comparisonQuery.data?.data?.length ?? 0) === 0 ? (
          <EmptyState onReset={resetFilters} />
        ) : (
          <MarketComparisonTable
            items={comparisonQuery.data?.data ?? []}
            sortOrder={compareOrder}
            onToggleSort={() => setCompareOrder((o) => (o === 'desc' ? 'asc' : 'desc'))}
          />
        )}
      </section>
    </div>
  );
};
