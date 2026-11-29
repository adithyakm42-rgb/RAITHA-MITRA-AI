import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Sparkles } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { predictionService } from '../services/predictionService';
import { MarketSelector } from '../components/selectors/MarketSelector';
import { CropSearch } from '../components/selectors/CropSearch';
import { PredictionChart } from '../components/predictions/PredictionChart';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';

export const PredictionPage: React.FC = () => {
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

  const predictionQuery = useQuery({
    queryKey: ['predictions', 'three-day', commodity, activeMarket],
    queryFn: ({ signal }) => predictionService.getThreeDayPrediction(commodity, activeMarket, signal),
    enabled: Boolean(commodity && activeMarket),
  });

  return (
    <div className="space-y-6 pb-10">
      <header className="glass-panel rounded-3xl p-6 sm:p-8 shadow-farmer-card space-y-1.5">
        <div className="inline-flex items-center gap-2 text-xs font-bold text-emerald-800 uppercase tracking-wider">
          <Sparkles className="w-4 h-4" aria-hidden="true" />
          <span>{t('nav.predictions')}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-black text-forest-950">{t('prediction.title')}</h1>
        <p className="text-sm text-slate-600 max-w-2xl">{t('prediction.subtitle')}</p>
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
          title={t('prediction.select_prompt')}
          description={t('prediction.disclaimer')}
        />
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
    </div>
  );
};
