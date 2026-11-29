import React from 'react';
import { Calendar, MapPin, Sprout, Clock, ShieldCheck, ArrowUpRight } from 'lucide-react';
import type { TodayPriceItem } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';
import {
  formatCommodityLabel,
  formatINR,
  formatObservationDate,
  formatTimestamp,
  isTodayCalendarDate,
} from '../../utils/formatters';
import { DataFreshnessIndicator } from '../common/DataFreshnessIndicator';

interface MarketPriceCardProps {
  item: TodayPriceItem;
  onSelect?: (item: TodayPriceItem) => void;
  selected?: boolean;
}

export const MarketPriceCard: React.FC<MarketPriceCardProps> = ({
  item,
  onSelect,
  selected = false,
}) => {
  const { language, t } = useLanguage();
  const isTodayObs = isTodayCalendarDate(item.arrival_date);

  return (
    <article
      className={`glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card hover:shadow-farmer-card-hover transition-shadow flex flex-col justify-between gap-4 border-2 ${
        selected
          ? 'border-emerald-600 bg-emerald-50/40 shadow-farmer-card-hover'
          : 'border-emerald-900/10'
      }`}
    >
      {/* Top: Commodity & Freshness */}
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-start gap-3">
          <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-emerald-600 to-emerald-800 text-white flex items-center justify-center flex-shrink-0 shadow-sm">
            <Sprout className="w-6 h-6" aria-hidden="true" />
          </div>
          <div>
            <h3 className="text-lg font-extrabold text-forest-950 leading-snug">
              {formatCommodityLabel(item.commodity, language)}
            </h3>
            <p className="text-xs font-semibold text-emerald-800">
              {t('price_card.variety')}: {item.variety}
            </p>
          </div>
        </div>
        <DataFreshnessIndicator
          status={item.freshness_status}
          observationDate={item.arrival_date}
          retrievalTimestamp={item.retrieval_timestamp}
          compact
        />
      </div>

      {/* Center: 5-Second Scannable Modal Price */}
      <div className="bg-gradient-to-br from-emerald-50 to-cream-100 rounded-2xl p-4 border border-emerald-200/70">
        <div className="flex items-baseline justify-between gap-2">
          <span className="text-xs font-bold uppercase tracking-wider text-emerald-900">
            {t('price_card.modal_price')}
          </span>
          <span className="text-xs font-bold text-slate-600">
            {item.price_unit || t('price_card.unit')}
          </span>
        </div>
        <div className="mt-1 text-3xl sm:text-4xl font-black text-forest-900 tracking-tight">
          {formatINR(item.modal_price)}
        </div>
        <div className="mt-3 pt-2.5 border-t border-emerald-200/80 grid grid-cols-2 gap-2 text-xs">
          <div>
            <span className="text-slate-500 font-medium">{t('price_card.min_price')}: </span>
            <span className="font-bold text-slate-800">{formatINR(item.min_price)}</span>
          </div>
          <div className="text-right">
            <span className="text-slate-500 font-medium">{t('price_card.max_price')}: </span>
            <span className="font-bold text-slate-800">{formatINR(item.max_price)}</span>
          </div>
        </div>
      </div>

      {/* Bottom: Location, Observation Date & Source Audit */}
      <div className="space-y-2 text-xs text-slate-600">
        <div className="flex items-center gap-1.5 font-bold text-slate-800">
          <MapPin className="w-4 h-4 text-emerald-700 flex-shrink-0" aria-hidden="true" />
          <span>
            {item.market}, {item.district}, {item.state}
          </span>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 pt-1 border-t border-slate-100">
          <div className="flex items-center gap-1.5 font-semibold text-emerald-900">
            <Calendar className="w-3.5 h-3.5 text-emerald-700" aria-hidden="true" />
            <span>
              {t('price_card.observed_on')}: {formatObservationDate(item.arrival_date, language)}
            </span>
          </div>
          {!isTodayObs && (
            <span className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-900 font-bold text-[10px]">
              {t('price_card.older_notice')}
            </span>
          )}
        </div>

        <div className="flex items-center justify-between text-[11px] text-slate-500">
          <span className="inline-flex items-center gap-1">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" aria-hidden="true" />
            {t('price_card.source')}: {item.source}
          </span>
          <span className="inline-flex items-center gap-1">
            <Clock className="w-3.5 h-3.5 text-slate-400" aria-hidden="true" />
            {formatTimestamp(item.retrieval_timestamp, language)}
          </span>
        </div>

        {onSelect && (
          <footer className="pt-2">
            <button
              type="button"
              onClick={() => onSelect(item)}
              aria-pressed={selected}
              className={`w-full inline-flex items-center justify-center gap-1.5 px-3.5 py-2.5 rounded-xl text-xs font-extrabold transition-colors ${
                selected
                  ? 'bg-emerald-800 text-white'
                  : 'bg-emerald-50 hover:bg-emerald-100 text-emerald-900 border border-emerald-200'
              }`}
            >
              <span>
                {selected
                  ? t('price_card.selected_for_analysis')
                  : t('price_card.analyze_crop')}
              </span>
              <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
            </button>
          </footer>
        )}
      </div>
    </article>
  );
};
