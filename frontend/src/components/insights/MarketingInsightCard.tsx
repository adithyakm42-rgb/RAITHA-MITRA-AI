import React from 'react';
import { TrendingUp, TrendingDown, AlertTriangle, Info, Lightbulb } from 'lucide-react';
import type { InsightItem } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';

interface MarketingInsightCardProps {
  insight: InsightItem;
}

export const MarketingInsightCard: React.FC<MarketingInsightCardProps> = ({ insight }) => {
  const { t } = useLanguage();

  const severityStyles: Record<
    InsightItem['severity'],
    { border: string; bg: string; iconBg: string; icon: React.ReactNode }
  > = {
    positive: {
      border: 'border-emerald-300',
      bg: 'bg-emerald-50/70',
      iconBg: 'bg-emerald-700 text-white',
      icon: <TrendingUp className="w-5 h-5" aria-hidden="true" />,
    },
    warning: {
      border: 'border-amber-300',
      bg: 'bg-amber-50/80',
      iconBg: 'bg-amber-600 text-white',
      icon: <AlertTriangle className="w-5 h-5" aria-hidden="true" />,
    },
    urgent: {
      border: 'border-rose-300',
      bg: 'bg-rose-50/80',
      iconBg: 'bg-rose-700 text-white',
      icon: <TrendingDown className="w-5 h-5" aria-hidden="true" />,
    },
    info: {
      border: 'border-sky-200',
      bg: 'bg-sky-50/60',
      iconBg: 'bg-sky-700 text-white',
      icon: <Info className="w-5 h-5" aria-hidden="true" />,
    },
  };

  const style = severityStyles[insight.severity] || severityStyles.info;

  const localizedTitleKey = `insights.types.${insight.type}`;
  const translatedTypeTitle = t(localizedTitleKey);
  const displayTitle =
    translatedTypeTitle !== localizedTitleKey ? translatedTypeTitle : insight.title;

  const supportingEntries = Object.entries(insight.supporting_data || {});

  return (
    <article
      className={`rounded-3xl p-5 border shadow-farmer-card space-y-3 ${style.border} ${style.bg}`}
    >
      <div className="flex items-start gap-3">
        <div className={`w-10 h-10 rounded-2xl flex items-center justify-center flex-shrink-0 ${style.iconBg}`}>
          {insight.type === 'price_trend_decrease' ? (
            <TrendingDown className="w-5 h-5" aria-hidden="true" />
          ) : insight.type === 'better_alternate_market' ? (
            <Lightbulb className="w-5 h-5" aria-hidden="true" />
          ) : (
            style.icon
          )}
        </div>
        <div className="space-y-1 flex-1">
          <h3 className="text-base font-extrabold text-forest-950">{displayTitle}</h3>
          <p className="text-sm text-slate-700 leading-relaxed">{insight.description}</p>
        </div>
      </div>

      {supportingEntries.length > 0 && (
        <div className="pt-2 border-t border-black/5">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 block mb-1.5">
            {t('insights.supporting_facts')}
          </span>
          <dl className="flex flex-wrap gap-2">
            {supportingEntries.map(([key, value]) => (
              <div
                key={key}
                className="px-2.5 py-1 rounded-xl bg-white/90 border border-black/10 text-xs flex items-center gap-1.5"
              >
                <dt className="font-semibold text-slate-500 capitalize">
                  {key.replace(/_/g, ' ')}:
                </dt>
                <dd className="font-extrabold text-forest-950">
                  {Array.isArray(value) ? value.join(', ') : String(value)}
                </dd>
              </div>
            ))}
          </dl>
        </div>
      )}
    </article>
  );
};
