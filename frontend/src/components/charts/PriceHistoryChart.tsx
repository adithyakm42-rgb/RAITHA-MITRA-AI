import React from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';
import { AlertCircle, CalendarX2, TrendingUp } from 'lucide-react';
import type { HistoricalPriceResponse } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';
import {
  formatCommodityLabel,
  formatINR,
  formatObservationDate,
} from '../../utils/formatters';

interface PriceHistoryChartProps {
  historyData: HistoricalPriceResponse;
}

export const PriceHistoryChart: React.FC<PriceHistoryChartProps> = ({ historyData }) => {
  const { language, t } = useLanguage();

  const hasMissingDays = historyData.history.some((pt) => pt.status === 'missing_day');

  const chartPoints = historyData.history.map((pt) => ({
    dateLabel: formatObservationDate(pt.observation_date, language),
    rawDate: pt.observation_date,
    modal: pt.modal_price,
    min: pt.min_price,
    max: pt.max_price,
    status: pt.status,
  }));

  if (historyData.status === 'insufficient_history' || historyData.records_found < 2) {
    return (
      <div className="glass-panel rounded-3xl p-6 border border-amber-200 bg-amber-50/50 space-y-4">
        <div className="flex items-start gap-3">
          <div className="w-10 h-10 rounded-2xl bg-amber-100 text-amber-800 flex items-center justify-center flex-shrink-0">
            <AlertCircle className="w-5 h-5" aria-hidden="true" />
          </div>
          <div>
            <h3 className="text-base sm:text-lg font-extrabold text-forest-950">
              {formatCommodityLabel(historyData.commodity, language)} — {historyData.market}
            </h3>
            <p className="mt-1 text-sm font-semibold text-amber-900">
              {t('history.insufficient')}
            </p>
            <p className="mt-1 text-xs text-slate-600">
              {t('history.records_found_label')}: {historyData.records_found}
            </p>
          </div>
        </div>

        {historyData.history.length > 0 && (
          <div className="bg-white rounded-2xl p-4 border border-amber-200/80 text-sm">
            {historyData.history.map((pt) => (
              <div key={pt.observation_date} className="flex items-center justify-between py-1">
                <span className="font-semibold text-slate-700">
                  {formatObservationDate(pt.observation_date, language)}
                </span>
                <span className="font-extrabold text-emerald-800">
                  {pt.modal_price !== null ? formatINR(pt.modal_price) : t('history.missing_day')}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  return (
    <figure className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-2xl bg-emerald-100 text-emerald-800 flex items-center justify-center">
            <TrendingUp className="w-5 h-5" aria-hidden="true" />
          </div>
          <div>
            <h3 className="text-base sm:text-lg font-extrabold text-forest-950">
              {formatCommodityLabel(historyData.commodity, language)} • {historyData.market}
            </h3>
            <figcaption className="text-xs text-slate-600 font-medium">
              {t('history.subtitle')}
            </figcaption>
          </div>
        </div>
        <span className="inline-flex items-center self-start px-3 py-1 rounded-full bg-emerald-100 text-emerald-900 text-xs font-bold">
          {t('history.records_found_label')}: {historyData.records_found}
        </span>
      </div>

      {hasMissingDays && (
        <div
          role="status"
          className="p-3 rounded-2xl bg-amber-50 border border-amber-200 flex items-center gap-2 text-xs font-semibold text-amber-950"
        >
          <CalendarX2 className="w-4 h-4 text-amber-700 flex-shrink-0" aria-hidden="true" />
          <span>{t('history.missing_banner')}</span>
        </div>
      )}

      {/* Recharts Line Chart (connectNulls={false} ensures missing days are never bridged with fake curves) */}
      <div className="w-full h-64 sm:h-72 min-w-0">
        <ResponsiveContainer width="100%" height={256} minWidth={240}>
          <LineChart data={chartPoints} margin={{ top: 10, right: 16, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#d1fae5" />
            <XAxis
              dataKey="dateLabel"
              tick={{ fill: '#064e3b', fontSize: 12, fontWeight: 600 }}
              tickMargin={8}
            />
            <YAxis
              tick={{ fill: '#334155', fontSize: 12, fontWeight: 600 }}
              tickFormatter={(val: number) => `₹${val}`}
              width={64}
            />
            <Tooltip
              formatter={(value, name) => [
                typeof value === 'number' ? formatINR(value) : t('history.missing_day'),
                String(name ?? ''),
              ]}
              contentStyle={{
                borderRadius: '1rem',
                border: '1px solid #a7f3d0',
                backgroundColor: '#ffffff',
                fontWeight: 600,
                fontSize: '12px',
              }}
            />
            <Legend wrapperStyle={{ fontSize: '12px', fontWeight: 700 }} />
            <Line
              type="monotone"
              dataKey="max"
              name={t('history.max')}
              stroke="#d97706"
              strokeWidth={2}
              strokeDasharray="4 4"
              dot={{ r: 4 }}
              connectNulls={false}
            />
            <Line
              type="monotone"
              dataKey="modal"
              name={t('history.modal')}
              stroke="#059669"
              strokeWidth={3.5}
              dot={{ r: 6, fill: '#047857', strokeWidth: 2, stroke: '#ffffff' }}
              activeDot={{ r: 8 }}
              connectNulls={false}
            />
            <Line
              type="monotone"
              dataKey="min"
              name={t('history.min')}
              stroke="#0284c7"
              strokeWidth={2}
              strokeDasharray="4 4"
              dot={{ r: 4 }}
              connectNulls={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Accessible Semantic Data Table Alternative */}
      <div className="overflow-x-auto rounded-2xl border border-emerald-100 bg-white">
        <table className="w-full text-left border-collapse text-xs sm:text-sm">
          <caption className="sr-only">{t('history.table_caption')}</caption>
          <thead className="bg-emerald-50 text-emerald-950 font-bold">
            <tr>
              <th scope="col" className="py-2.5 px-3.5">{t('history.date_col')}</th>
              <th scope="col" className="py-2.5 px-3.5 text-right">{t('history.modal')}</th>
              <th scope="col" className="py-2.5 px-3.5 text-right">{t('history.min')}</th>
              <th scope="col" className="py-2.5 px-3.5 text-right">{t('history.max')}</th>
              <th scope="col" className="py-2.5 px-3.5">{t('history.status_col')}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {historyData.history.map((pt) => {
              const isMissing = pt.status === 'missing_day';
              return (
                <tr key={pt.observation_date} className={isMissing ? 'bg-amber-50/40' : ''}>
                  <td className="py-2.5 px-3.5 font-semibold text-slate-800">
                    {formatObservationDate(pt.observation_date, language)}
                  </td>
                  <td className="py-2.5 px-3.5 text-right font-extrabold text-emerald-800">
                    {isMissing ? '—' : formatINR(pt.modal_price)}
                  </td>
                  <td className="py-2.5 px-3.5 text-right text-slate-600">
                    {isMissing ? '—' : formatINR(pt.min_price)}
                  </td>
                  <td className="py-2.5 px-3.5 text-right text-slate-600">
                    {isMissing ? '—' : formatINR(pt.max_price)}
                  </td>
                  <td className="py-2.5 px-3.5">
                    {isMissing ? (
                      <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-amber-100 text-amber-900 font-bold text-[11px]">
                        {t('history.missing_day')}
                      </span>
                    ) : (
                      <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-900 font-bold text-[11px]">
                        {t('history.recorded_status')}
                      </span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </figure>
  );
};
