import React from 'react';
import { CheckCircle2, Clock, AlertTriangle, HelpCircle } from 'lucide-react';
import type { FreshnessStatus } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';

interface DataFreshnessIndicatorProps {
  status: FreshnessStatus;
  observationDate?: string | null;
  retrievalTimestamp?: string | null;
  compact?: boolean;
}

export const DataFreshnessIndicator: React.FC<DataFreshnessIndicatorProps> = ({
  status,
  observationDate,
  retrievalTimestamp,
  compact = false,
}) => {
  const { t } = useLanguage();

  const configMap: Record<
    FreshnessStatus,
    { bg: string; text: string; border: string; icon: React.ReactNode; label: string }
  > = {
    fresh: {
      bg: 'bg-emerald-100',
      text: 'text-emerald-900',
      border: 'border-emerald-300',
      icon: <CheckCircle2 className="w-4 h-4 text-emerald-700" aria-hidden="true" />,
      label: t('freshness.fresh'),
    },
    delayed: {
      bg: 'bg-amber-100',
      text: 'text-amber-900',
      border: 'border-amber-300',
      icon: <Clock className="w-4 h-4 text-amber-700" aria-hidden="true" />,
      label: t('freshness.delayed'),
    },
    stale: {
      bg: 'bg-rose-100',
      text: 'text-rose-900',
      border: 'border-rose-300',
      icon: <AlertTriangle className="w-4 h-4 text-rose-700" aria-hidden="true" />,
      label: t('freshness.stale'),
    },
    missing_data: {
      bg: 'bg-slate-100',
      text: 'text-slate-700',
      border: 'border-slate-300',
      icon: <HelpCircle className="w-4 h-4 text-slate-500" aria-hidden="true" />,
      label: t('freshness.missing_data'),
    },
  };

  const cfg = configMap[status] || configMap.missing_data;

  return (
    <div
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-xs font-bold ${cfg.bg} ${cfg.text} ${cfg.border}`}
      title={
        observationDate
          ? `${t('price_card.observed_on')}: ${observationDate}${retrievalTimestamp ? ` | ${t('price_card.retrieved_at')}: ${retrievalTimestamp}` : ''}`
          : cfg.label
      }
    >
      {cfg.icon}
      <span>{cfg.label}</span>
      {!compact && observationDate && (
        <span className="opacity-80 font-medium hidden sm:inline">• {observationDate}</span>
      )}
    </div>
  );
};
