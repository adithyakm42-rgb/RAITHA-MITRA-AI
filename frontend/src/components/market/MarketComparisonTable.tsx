import React from 'react';
import { ArrowUpDown, ArrowUp, ArrowDown, Info, Calendar, Trophy } from 'lucide-react';
import type { MarketComparisonItem } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';
import { formatINR, formatObservationDate } from '../../utils/formatters';
import { DataFreshnessIndicator } from '../common/DataFreshnessIndicator';

interface MarketComparisonTableProps {
  items: MarketComparisonItem[];
  sortOrder: 'asc' | 'desc';
  onToggleSort: () => void;
}

export const MarketComparisonTable: React.FC<MarketComparisonTableProps> = ({
  items,
  sortOrder,
  onToggleSort,
}) => {
  const { language, t } = useLanguage();
  const captionId = 'market-comparison-table-caption';

  const validItems = items.filter((item) => Number.isFinite(item.modal_price));
  const highestPrice = validItems.length
    ? Math.max(...validItems.map((item) => item.modal_price))
    : null;
  const lowestPrice = validItems.length
    ? Math.min(...validItems.map((item) => item.modal_price))
    : null;
  const priceDifference =
    highestPrice !== null && lowestPrice !== null
      ? highestPrice - lowestPrice
      : null;

  return (
    <div className="space-y-4">
      <div className="p-3.5 rounded-2xl bg-amber-50/90 border border-amber-200 flex items-start gap-2.5 text-xs sm:text-sm text-amber-950 font-medium">
        <Info className="w-4 h-4 text-amber-700 flex-shrink-0 mt-0.5" aria-hidden="true" />
        <p>{t('compare.transport_note')}</p>
      </div>

      {items.length > 0 && highestPrice !== null && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-4">
            <div className="flex items-center gap-2 text-sm font-bold text-emerald-900">
              <Trophy className="w-4 h-4" />
              Best Modal Price
            </div>
            <div className="text-2xl font-black text-emerald-800 mt-2">
              {formatINR(highestPrice)}
            </div>
            <p className="text-xs text-emerald-700 mt-1">
              {validItems.find((item) => item.modal_price === highestPrice)?.market}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="text-sm font-bold text-slate-700">
              Lowest Modal Price
            </div>
            <div className="text-2xl font-black text-slate-700 mt-2">
              {formatINR(lowestPrice)}
            </div>
            <p className="text-xs text-slate-500 mt-1">
              {validItems.find((item) => item.modal_price === lowestPrice)?.market}
            </p>
          </div>

          <div className="rounded-2xl border border-blue-200 bg-blue-50 p-4">
            <div className="text-sm font-bold text-blue-900">
              Price Difference
            </div>
            <div className="text-2xl font-black text-blue-800 mt-2">
              {formatINR(priceDifference)}
            </div>
            <p className="text-xs text-blue-700 mt-1">
              Difference between highest and lowest mandi price
            </p>
          </div>
        </div>
      )}

      <div className="flex items-center justify-between gap-3 flex-wrap">
        <h3 id={captionId} className="text-base sm:text-lg font-extrabold text-forest-950">
          {t('compare.title')}
        </h3>

        <button
          type="button"
          onClick={onToggleSort}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-900 border border-emerald-200 text-xs sm:text-sm font-bold transition-colors"
        >
          <ArrowUpDown className="w-4 h-4 text-emerald-700" aria-hidden="true" />
          <span>
            {sortOrder === 'desc' ? t('compare.sort_modal_desc') : t('compare.sort_modal_asc')}
          </span>
          {sortOrder === 'desc' ? (
            <ArrowDown className="w-3.5 h-3.5" aria-hidden="true" />
          ) : (
            <ArrowUp className="w-3.5 h-3.5" aria-hidden="true" />
          )}
        </button>
      </div>

      <div
        tabIndex={0}
        role="region"
        aria-labelledby={captionId}
        className="comparison-table-wrapper rounded-2xl border border-emerald-200/80 bg-white shadow-farmer-card"
      >
        <table className="comparison-table w-full text-left border-collapse">
          <thead className="bg-forest-900 text-white text-xs uppercase tracking-wider">
            <tr>
              <th className="py-3.5 px-4 font-bold">{t('compare.market')}</th>
              <th className="py-3.5 px-4 font-bold">{t('compare.district')}</th>
              <th className="py-3.5 px-4 font-bold">{t('compare.state')}</th>
              <th className="py-3.5 px-4 font-bold text-right">{t('compare.modal_price')}</th>
              <th className="py-3.5 px-4 font-bold text-right">{t('compare.min_price')}</th>
              <th className="py-3.5 px-4 font-bold text-right">{t('compare.max_price')}</th>
              <th className="py-3.5 px-4 font-bold">{t('compare.observation_date')}</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-100 text-sm">
            {items.map((row, idx) => {
              const isBest =
                highestPrice !== null && row.modal_price === highestPrice;

              return (
                <tr
                  key={`${row.market}-${row.observation_date}-${idx}`}
                  className={
                    isBest
                      ? 'bg-emerald-50 hover:bg-emerald-100 transition-colors'
                      : 'hover:bg-emerald-50/50 transition-colors'
                  }
                >
                  <td data-label={t('compare.market')} className="py-3.5 px-4 font-bold text-forest-950">
                    <div>
                      <span>{row.market}</span>
                      {isBest && (
                        <span className="ml-2 inline-flex items-center gap-1 rounded-full bg-emerald-700 text-white px-2 py-1 text-[10px] font-bold">
                          <Trophy className="w-3 h-3" />
                          BEST PRICE
                        </span>
                      )}
                      <span className="block text-[11px] font-normal text-slate-500">
                        {row.variety} • {row.price_unit}
                      </span>
                    </div>
                  </td>

                  <td data-label={t('compare.district')} className="py-3.5 px-4 text-slate-700 font-medium">
                    {row.district}
                  </td>

                  <td data-label={t('compare.state')} className="py-3.5 px-4 text-slate-700 font-medium">
                    {row.state}
                  </td>

                  <td
                    data-label={t('compare.modal_price')}
                    className={`py-3.5 px-4 text-right font-black text-base ${
                      isBest ? 'text-emerald-900' : 'text-emerald-800'
                    }`}
                  >
                    {formatINR(row.modal_price)}
                  </td>

                  <td data-label={t('compare.min_price')} className="py-3.5 px-4 text-right text-slate-600 font-semibold">
                    {formatINR(row.min_price)}
                  </td>

                  <td data-label={t('compare.max_price')} className="py-3.5 px-4 text-right text-slate-600 font-semibold">
                    {formatINR(row.max_price)}
                  </td>

                  <td data-label={t('compare.observation_date')} className="py-3.5 px-4">
                    <div className="flex flex-col sm:flex-row sm:items-center gap-1.5 justify-end sm:justify-start">
                      <span className="inline-flex items-center gap-1 text-xs font-bold text-slate-800">
                        <Calendar className="w-3.5 h-3.5 text-emerald-700" aria-hidden="true" />
                        {formatObservationDate(row.observation_date, language)}
                      </span>
                      <DataFreshnessIndicator status={row.freshness_status} compact />
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
