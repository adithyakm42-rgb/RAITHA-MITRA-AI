import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Lightbulb, ShieldCheck } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { insightService } from '../services/insightService';
import { MarketSelector } from '../components/selectors/MarketSelector';
import { CropSearch } from '../components/selectors/CropSearch';
import { MarketingInsightCard } from '../components/insights/MarketingInsightCard';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';

export const InsightsPage: React.FC = () => {
  const { t } = useLanguage();
  const [searchParams] = useSearchParams();

  const [commodity, setCommodity] = useState<string>(searchParams.get('commodity') || '');
  const [market, setMarket] = useState<string>(searchParams.get('market') || 'all');

  const marketsQuery = useQuery({
    queryKey: ['markets', 'all', 'all'],
    queryFn: ({ signal }) => marketService.getMarkets(undefined, undefined, signal),
  });
  const commoditiesQuery = useQuery({
    queryKey: ['commodities', 'all'],
    queryFn: ({ signal }) => commodityService.getCommodities(undefined, undefined, signal),
  });

  useEffect(() => {
    if (!commodity && (commoditiesQuery.data?.data?.length ?? 0) > 0) {
      setCommodity(commoditiesQuery.data!.data[0].name);
    }
    if (market === 'all' && (marketsQuery.data?.data?.length ?? 0) > 0) {
      setMarket(marketsQuery.data!.data[0].name);
    }
  }, [commoditiesQuery.data, marketsQuery.data]);

  const activeMarket = market !== 'all' ? market : '';

  const insightsQuery = useQuery({
    queryKey: ['insights', commodity, activeMarket],
    queryFn: ({ signal }) => insightService.getMarketInsights(commodity, activeMarket, signal),
    enabled: Boolean(commodity && activeMarket),
  });

  const payload = insightsQuery.data?.data;

  return (
    <div className="space-y-6 pb-10">
      <header className="glass-panel rounded-3xl p-6 sm:p-8 shadow-farmer-card space-y-1.5">
        <div className="inline-flex items-center gap-2 text-xs font-bold text-emerald-800 uppercase tracking-wider">
          <Lightbulb className="w-4 h-4" aria-hidden="true" />
          <span>{t('nav.insights')}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-black text-forest-950">{t('insights.title')}</h1>
        <p className="text-sm text-slate-600 max-w-2xl">{t('insights.subtitle')}</p>
      </header>

      <section className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card grid grid-cols-1 md:grid-cols-2 gap-4 items-start">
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
      </section>

      {!commodity || !activeMarket ? (
        <EmptyState
          title={t('insights.select_prompt')}
          description={t('states.empty_desc')}
        />
      ) : insightsQuery.isLoading ? (
        <LoadingSkeleton count={3} variant="card" />
      ) : insightsQuery.isError ? (
        <ErrorState message={insightsQuery.error?.message} onRetry={() => insightsQuery.refetch()} />
      ) : !payload || payload.insights.length === 0 ? (
        <EmptyState
          title={t('insights.no_insights')}
          description={t('states.empty_desc')}
        />
      ) : (
        <div className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {payload.insights.map((ins, idx) => (
              <MarketingInsightCard key={`${ins.type}-${idx}`} insight={ins} />
            ))}
          </div>

          <div
            role="note"
            className="p-4 rounded-2xl bg-cream-100 border border-emerald-200/80 flex items-start gap-2.5 text-xs text-slate-700 font-semibold"
          >
            <ShieldCheck className="w-4 h-4 text-emerald-700 flex-shrink-0 mt-0.5" aria-hidden="true" />
            <span>
              <strong>{t('insights.disclaimer_label')}:</strong> {payload.disclaimer}
            </span>
          </div>
        </div>
      )}
    </div>
  );
};
