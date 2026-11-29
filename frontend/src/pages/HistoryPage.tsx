import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { TrendingUp } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { priceService } from '../services/priceService';
import { MarketSelector } from '../components/selectors/MarketSelector';
import { CropSearch } from '../components/selectors/CropSearch';
import { PriceHistoryChart } from '../components/charts/PriceHistoryChart';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';

export const HistoryPage: React.FC = () => {
  const { t } = useLanguage();
  const [searchParams] = useSearchParams();

  const [commodity, setCommodity] = useState<string>(searchParams.get('commodity') || '');
  const [market, setMarket] = useState<string>(searchParams.get('market') || 'all');
  const [days, setDays] = useState<number>(30);

  const marketsQuery = useQuery({
    queryKey: ['markets', 'all', 'all'],
    queryFn: ({ signal }) => marketService.getMarkets(undefined, undefined, signal),
  });

  const commoditiesQuery = useQuery({
    queryKey: ['commodities', 'all'],
    queryFn: ({ signal }) => commodityService.getCommodities(undefined, undefined, signal),
  });

  // Auto-populate initial selection when API data exists and no query param provided
  useEffect(() => {
    if (!commodity && (commoditiesQuery.data?.data?.length ?? 0) > 0) {
      setCommodity(commoditiesQuery.data!.data[0].name);
    }
    if (market === 'all' && (marketsQuery.data?.data?.length ?? 0) > 0) {
      setMarket(marketsQuery.data!.data[0].name);
    }
  }, [commoditiesQuery.data, marketsQuery.data]);

  const activeMarket = market !== 'all' ? market : '';

  const historyQuery = useQuery({
    queryKey: ['prices', 'history', commodity, activeMarket, days],
    queryFn: ({ signal }) => priceService.getPriceHistory(commodity, activeMarket, days, signal),
    enabled: Boolean(commodity && activeMarket),
  });

  return (
    <div className="space-y-6 pb-10">
      <header className="glass-panel rounded-3xl p-6 sm:p-8 shadow-farmer-card space-y-1.5">
        <div className="inline-flex items-center gap-2 text-xs font-bold text-emerald-800 uppercase tracking-wider">
          <TrendingUp className="w-4 h-4" aria-hidden="true" />
          <span>{t('nav.history')}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-black text-forest-950">{t('history.title')}</h1>
        <p className="text-sm text-slate-600 max-w-2xl">{t('history.subtitle')}</p>
      </header>

      <section className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card grid grid-cols-1 md:grid-cols-3 gap-4 items-start">
        <CropSearch
          value={commodity}
          onChange={setCommodity}
          commodities={commoditiesQuery.data?.data ?? []}
        />
        <MarketSelector
          markets={marketsQuery.data?.data ?? []}
          value={market}
          onChange={setMarket}
        />

        <div className="flex flex-col gap-1.5">
          <span className="text-xs font-bold uppercase tracking-wider text-emerald-900">
            {t('history.date_col')}
          </span>
          <div className="flex flex-wrap gap-2">
            {[
              { d: 7, label: '7 Days' },
              { d: 30, label: '30 Days' },
              { d: 90, label: '90 Days' },
            ].map((opt) => (
              <button
                key={opt.d}
                type="button"
                aria-pressed={days === opt.d}
                onClick={() => setDays(opt.d)}
                className={`px-3.5 py-2.5 rounded-xl text-xs font-bold border transition-colors ${
                  days === opt.d
                    ? 'bg-emerald-800 text-white border-emerald-800'
                    : 'bg-white text-emerald-900 border-emerald-200 hover:bg-emerald-50'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>
      </section>

      {!commodity || !activeMarket ? (
        <EmptyState
          title={t('history.select_prompt')}
          description={t('states.empty_desc')}
        />
      ) : historyQuery.isLoading ? (
        <LoadingSkeleton variant="chart" />
      ) : historyQuery.isError ? (
        <ErrorState message={historyQuery.error?.message} onRetry={() => historyQuery.refetch()} />
      ) : historyQuery.data?.data ? (
        <PriceHistoryChart historyData={historyQuery.data.data} />
      ) : null}
    </div>
  );
};


