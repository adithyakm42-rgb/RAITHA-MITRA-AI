import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Calendar, ChevronLeft, ChevronRight, IndianRupee, RotateCcw } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { priceService } from '../services/priceService';
import { StateSelector } from '../components/selectors/StateSelector';
import { DistrictSelector } from '../components/selectors/DistrictSelector';
import { MarketSelector } from '../components/selectors/MarketSelector';
import { CropSearch } from '../components/selectors/CropSearch';
import { MarketPriceCard } from '../components/market/MarketPriceCard';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';
import { formatObservationDate } from '../utils/formatters';

export const TodayPricesPage: React.FC = () => {
  const { language, t } = useLanguage();

  const [stateFilter, setStateFilter] = useState<string>('all');
  const [districtFilter, setDistrictFilter] = useState<string>('all');
  const [marketFilter, setMarketFilter] = useState<string>('all');
  const [commodityFilter, setCommodityFilter] = useState<string>('');
  const [varietyFilter, setVarietyFilter] = useState<string>('');
  const [page, setPage] = useState<number>(1);
  const pageSize = 12;

  const statesQuery = useQuery({
    queryKey: ['states'],
    queryFn: ({ signal }) => marketService.getStates(signal),
  });
  const districtsQuery = useQuery({
    queryKey: ['districts', stateFilter],
    queryFn: ({ signal }) => marketService.getDistricts(stateFilter, signal),
  });
  const marketsQuery = useQuery({
    queryKey: ['markets', stateFilter, districtFilter],
    queryFn: ({ signal }) => marketService.getMarkets(stateFilter, districtFilter, signal),
  });
  const commoditiesQuery = useQuery({
    queryKey: ['commodities', stateFilter],
    queryFn: ({ signal }) => commodityService.getCommodities(undefined, stateFilter, signal),
  });

  const pricesQuery = useQuery({
    queryKey: [
      'prices',
      'today-page',
      stateFilter,
      districtFilter,
      marketFilter,
      commodityFilter,
      varietyFilter,
      page,
    ],
    queryFn: ({ signal }) =>
      priceService.getTodayPrices(
        {
          state: stateFilter,
          district: districtFilter,
          market: marketFilter,
          commodity: commodityFilter,
          variety: varietyFilter,
          page,
          page_size: pageSize,
        },
        signal
      ),
  });

  const items = pricesQuery.data?.data ?? [];
  const meta = pricesQuery.data?.meta;
  const totalPages = meta?.total_pages ?? 1;

  const resetAll = () => {
    setStateFilter('all');
    setDistrictFilter('all');
    setMarketFilter('all');
    setCommodityFilter('');
    setVarietyFilter('');
    setPage(1);
  };

  return (
    <div className="space-y-6 pb-10">
      <header className="glass-panel rounded-3xl p-6 sm:p-8 shadow-farmer-card flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-2 text-xs font-bold text-emerald-800 uppercase tracking-wider">
            <IndianRupee className="w-4 h-4" aria-hidden="true" />
            <span>{t('app.government_badge')}</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-black text-forest-950">{t('today.title')}</h1>
          <p className="text-sm text-slate-600 max-w-2xl">{t('today.subtitle')}</p>
        </div>

        {meta?.data_as_of && (
          <div className="bg-emerald-900 text-white rounded-2xl px-4 py-3 text-xs space-y-0.5 self-start sm:self-center">
            <span className="text-emerald-200 font-semibold block">{t('today.showing_date')}</span>
            <span className="text-base font-black inline-flex items-center gap-1.5">
              <Calendar className="w-4 h-4 text-amber-300" aria-hidden="true" />
              {formatObservationDate(meta.data_as_of, language)}
            </span>
          </div>
        )}
      </header>

      {/* Filters */}
      <section className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          <StateSelector
            states={statesQuery.data?.data ?? []}
            value={stateFilter}
            onChange={(val) => {
              setStateFilter(val);
              setDistrictFilter('all');
              setMarketFilter('all');
              setPage(1);
            }}
          />
          <DistrictSelector
            districts={districtsQuery.data?.data ?? []}
            value={districtFilter}
            onChange={(val) => {
              setDistrictFilter(val);
              setMarketFilter('all');
              setPage(1);
            }}
          />
          <MarketSelector
            markets={marketsQuery.data?.data ?? []}
            value={marketFilter}
            onChange={(val) => {
              setMarketFilter(val);
              setPage(1);
            }}
          />
          <CropSearch
            value={commodityFilter}
            onChange={(val) => {
              setCommodityFilter(val);
              setPage(1);
            }}
            commodities={commoditiesQuery.data?.data ?? []}
          />
          <div className="flex flex-col gap-1.5">
            <label
              htmlFor="today-variety-input"
              className="text-xs font-bold uppercase tracking-wider text-emerald-900"
            >
              {t('today.variety_filter')}
            </label>
            <input
              id="today-variety-input"
              type="text"
              value={varietyFilter}
              onChange={(e) => {
                setVarietyFilter(e.target.value);
                setPage(1);
              }}
              placeholder={t('today.variety_placeholder')}
              className="w-full rounded-xl border border-emerald-200 bg-white px-3.5 py-2.5 text-sm font-semibold text-slate-900 shadow-sm focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500/30"
            />
          </div>
        </div>

        <div className="flex items-center justify-between pt-2 border-t border-emerald-100 text-xs">
          <span className="font-bold text-slate-600">
            {t('today.total_found')}: {meta?.total_records ?? 0}
          </span>
          <button
            type="button"
            onClick={resetAll}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-cream-100 hover:bg-cream-200 text-forest-900 font-bold border border-emerald-200"
          >
            <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{t('dashboard.reset_filters')}</span>
          </button>
        </div>
      </section>

      {/* Results */}
      {pricesQuery.isLoading ? (
        <LoadingSkeleton count={6} variant="card" />
      ) : pricesQuery.isError ? (
        <ErrorState message={pricesQuery.error?.message} onRetry={() => pricesQuery.refetch()} />
      ) : items.length === 0 ? (
        <EmptyState onReset={resetAll} />
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {items.map((item) => (
              <MarketPriceCard
                key={`${item.market}-${item.commodity}-${item.variety}-${item.arrival_date}`}
                item={item}
              />
            ))}
          </div>

          {totalPages > 1 && (
            <nav
              aria-label="Pagination"
              className="flex items-center justify-center gap-3 pt-4"
            >
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-white border border-emerald-200 font-bold text-sm text-forest-900 disabled:opacity-50"
              >
                <ChevronLeft className="w-4 h-4" aria-hidden="true" />
                <span>{t('states.page_prev')}</span>
              </button>
              <span className="text-sm font-bold text-slate-700">
                {t('states.page_info', { page, total: totalPages })}
              </span>
              <button
                type="button"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-white border border-emerald-200 font-bold text-sm text-forest-900 disabled:opacity-50"
              >
                <span>{t('states.page_next')}</span>
                <ChevronRight className="w-4 h-4" aria-hidden="true" />
              </button>
            </nav>
          )}
        </>
      )}
    </div>
  );
};
