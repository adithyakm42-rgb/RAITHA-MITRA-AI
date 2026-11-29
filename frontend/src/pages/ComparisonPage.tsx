import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Scale, RotateCcw } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { priceService } from '../services/priceService';
import { StateSelector } from '../components/selectors/StateSelector';
import { DistrictSelector } from '../components/selectors/DistrictSelector';
import { CropSearch } from '../components/selectors/CropSearch';
import { MarketComparisonTable } from '../components/market/MarketComparisonTable';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';

export const ComparisonPage: React.FC = () => {
  const { t } = useLanguage();
  const [searchParams] = useSearchParams();

  const [commodity, setCommodity] = useState<string>(searchParams.get('commodity') || '');
  const [stateFilter, setStateFilter] = useState<string>('all');
  const [districtFilter, setDistrictFilter] = useState<string>('all');
  const [varietyFilter, setVarietyFilter] = useState<string>('');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');

  const statesQuery = useQuery({
    queryKey: ['states'],
    queryFn: ({ signal }) => marketService.getStates(signal),
  });
  const districtsQuery = useQuery({
    queryKey: ['districts', stateFilter],
    queryFn: ({ signal }) => marketService.getDistricts(stateFilter, signal),
  });
  const commoditiesQuery = useQuery({
    queryKey: ['commodities', stateFilter],
    queryFn: ({ signal }) => commodityService.getCommodities(undefined, stateFilter, signal),
  });

  useEffect(() => {
    if (!commodity && (commoditiesQuery.data?.data?.length ?? 0) > 0) {
      setCommodity(commoditiesQuery.data!.data[0].name);
    }
  }, [commoditiesQuery.data]);

  const compareQuery = useQuery({
    queryKey: ['prices', 'compare', commodity, stateFilter, districtFilter, varietyFilter, sortOrder],
    queryFn: ({ signal }) =>
      priceService.compareMarketPrices(
        {
          commodity,
          state: stateFilter,
          district: districtFilter,
          variety: varietyFilter,
          sort_by: 'modal_price',
          order: sortOrder,
          page: 1,
          page_size: 25,
        },
        signal
      ),
    enabled: Boolean(commodity),
  });

  const resetFilters = () => {
    setStateFilter('all');
    setDistrictFilter('all');
    setVarietyFilter('');
  };

  return (
    <div className="space-y-6 pb-10">
      <header className="glass-panel rounded-3xl p-6 sm:p-8 shadow-farmer-card space-y-1.5">
        <div className="inline-flex items-center gap-2 text-xs font-bold text-emerald-800 uppercase tracking-wider">
          <Scale className="w-4 h-4" aria-hidden="true" />
          <span>{t('nav.compare')}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-black text-forest-950">{t('compare.title')}</h1>
        <p className="text-sm text-slate-600 max-w-2xl">{t('compare.subtitle')}</p>
      </header>

      <section className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-start">
          <CropSearch
            value={commodity}
            onChange={setCommodity}
            commodities={commoditiesQuery.data?.data ?? []}
          />
          <StateSelector
            states={statesQuery.data?.data ?? []}
            value={stateFilter}
            onChange={(val) => {
              setStateFilter(val);
              setDistrictFilter('all');
            }}
          />
          <DistrictSelector
            districts={districtsQuery.data?.data ?? []}
            value={districtFilter}
            onChange={setDistrictFilter}
          />
          <div className="flex flex-col gap-1.5">
            <label
              htmlFor="compare-variety-input"
              className="text-xs font-bold uppercase tracking-wider text-emerald-900"
            >
              {t('price_card.variety')}
            </label>
            <input
              id="compare-variety-input"
              type="text"
              value={varietyFilter}
              onChange={(e) => setVarietyFilter(e.target.value)}
              placeholder={t('compare.variety_placeholder')}
              className="w-full rounded-xl border border-emerald-200 bg-white px-3.5 py-2.5 text-sm font-semibold text-slate-900 shadow-sm focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500/30"
            />
          </div>
        </div>

        <div className="flex justify-end">
          <button
            type="button"
            onClick={resetFilters}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-cream-100 hover:bg-cream-200 text-forest-900 text-xs font-bold border border-emerald-200"
          >
            <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{t('dashboard.reset_filters')}</span>
          </button>
        </div>
      </section>

      {!commodity ? (
        <EmptyState
          title={t('compare.select_commodity_prompt')}
          description={t('states.empty_desc')}
        />
      ) : compareQuery.isLoading ? (
        <LoadingSkeleton count={5} variant="table" />
      ) : compareQuery.isError ? (
        <ErrorState message={compareQuery.error?.message} onRetry={() => compareQuery.refetch()} />
      ) : (compareQuery.data?.data?.length ?? 0) === 0 ? (
        <EmptyState onReset={resetFilters} />
      ) : (
        <MarketComparisonTable
          items={compareQuery.data?.data ?? []}
          sortOrder={sortOrder}
          onToggleSort={() => setSortOrder((o) => (o === 'desc' ? 'asc' : 'desc'))}
        />
      )}
    </div>
  );
};
