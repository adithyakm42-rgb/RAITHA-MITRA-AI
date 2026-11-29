import React from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import { Sparkles, ShieldAlert, Cpu, Calendar } from 'lucide-react';
import type { ThreeDayPredictionResponse } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';
import {
  formatCommodityLabel,
  formatINR,
  formatObservationDate,
  formatTimestamp,
} from '../../utils/formatters';

interface PredictionChartProps {
  prediction: ThreeDayPredictionResponse;
}

export const PredictionChart: React.FC<PredictionChartProps> = ({ prediction }) => {
  const { language, t } = useLanguage();

  const disclaimerBanner = (
    <div
      role="note"
      className="p-3.5 rounded-2xl bg-amber-50 border border-amber-300/80 flex items-start gap-2.5 text-xs sm:text-sm font-bold text-amber-950"
    >
      <ShieldAlert className="w-4 h-4 text-amber-700 flex-shrink-0 mt-0.5" aria-hidden="true" />
      <span>{t('prediction.disclaimer')}</span>
    </div>
  );

  if (prediction.status === 'insufficient_data' || prediction.forecasts.length === 0) {
    return (
      <div className="glass-panel rounded-3xl p-6 shadow-farmer-card space-y-4 border border-emerald-900/10">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-2xl bg-amber-100 text-amber-800 flex items-center justify-center">
            <Sparkles className="w-5 h-5" aria-hidden="true" />
          </div>
          <div>
            <h3 className="text-base sm:text-lg font-extrabold text-forest-950">
              {formatCommodityLabel(prediction.commodity, language)} — {prediction.market}
            </h3>
            <p className="text-xs text-slate-600">{t('prediction.subtitle')}</p>
          </div>
        </div>
        {disclaimerBanner}
        <div className="p-5 rounded-2xl bg-cream-100 border border-emerald-200/70 text-center space-y-1">
          <p className="text-sm sm:text-base font-extrabold text-forest-950">
            {t('prediction.insufficient_data')}
          </p>
        </div>
      </div>
    );
  }

  const chartData = prediction.forecasts.map((f) => ({
    dateLabel: formatObservationDate(f.predicted_date, language),
    predicted: f.predicted_modal_price,
    lower: f.lower_bound,
    upper: f.upper_bound,
  }));

  const hasConfidenceInterval = prediction.forecasts.some(
    (f) => f.lower_bound !== null && f.upper_bound !== null
  );

  return (
    <figure className="glass-panel rounded-3xl p-5 sm:p-6 shadow-farmer-card space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-2xl bg-emerald-100 text-emerald-800 flex items-center justify-center">
            <Sparkles className="w-5 h-5" aria-hidden="true" />
          </div>
          <div>
            <h3 className="text-base sm:text-lg font-extrabold text-forest-950">
              {formatCommodityLabel(prediction.commodity, language)} • {prediction.market}
            </h3>
            <figcaption className="text-xs text-slate-600 font-medium">
              {t('prediction.subtitle')}
            </figcaption>
          </div>
        </div>
        {prediction.model_name && (
          <span className="inline-flex items-center gap-1.5 self-start px-3 py-1 rounded-full bg-emerald-900 text-emerald-100 text-xs font-bold">
            <Cpu className="w-3.5 h-3.5 text-emerald-300" aria-hidden="true" />
            <span>{prediction.model_name}</span>
          </span>
        )}
      </div>

      {disclaimerBanner}

      {/* Forecast Metadata */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
        <div className="bg-emerald-50/70 border border-emerald-200/70 rounded-2xl p-3">
          <span className="text-slate-500 font-semibold block">{t('prediction.base_date')}</span>
          <span className="font-extrabold text-forest-950 inline-flex items-center gap-1 mt-0.5">
            <Calendar className="w-3.5 h-3.5 text-emerald-700" aria-hidden="true" />
            {formatObservationDate(prediction.base_observation_date, language)}
          </span>
        </div>
        <div className="bg-emerald-50/70 border border-emerald-200/70 rounded-2xl p-3">
          <span className="text-slate-500 font-semibold block">{t('prediction.created_date')}</span>
          <span className="font-extrabold text-forest-950 block mt-0.5">
            {formatTimestamp(prediction.prediction_created_at, language)}
          </span>
        </div>
        <div className="bg-emerald-50/70 border border-emerald-200/70 rounded-2xl p-3">
          <span className="text-slate-500 font-semibold block">{t('prediction.evaluation')}</span>
          <span className="font-extrabold text-forest-950 block mt-0.5">
            {prediction.model_evaluation_info || '—'}
          </span>
        </div>
      </div>

      {/* Forecast Chart */}
      <div className="w-full h-60 min-w-0">
        <ResponsiveContainer width="100%" height={240} minWidth={240}>
          <AreaChart data={chartData} margin={{ top: 10, right: 16, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#d1fae5" />
            <XAxis dataKey="dateLabel" tick={{ fill: '#064e3b', fontSize: 12, fontWeight: 600 }} />
            <YAxis
              tick={{ fill: '#334155', fontSize: 12, fontWeight: 600 }}
              tickFormatter={(val: number) => `₹${val}`}
              width={64}
            />
            <Tooltip
              formatter={(value, name) => [
                typeof value === 'number' ? formatINR(value) : '—',
                String(name ?? ''),
              ]}
              contentStyle={{
                borderRadius: '1rem',
                border: '1px solid #a7f3d0',
                fontWeight: 600,
                fontSize: '12px',
              }}
            />
            {hasConfidenceInterval && (
              <Area
                type="monotone"
                dataKey="upper"
                name={t('prediction.confidence_range')}
                stroke="#a7f3d0"
                fill="#d1fae5"
                fillOpacity={0.45}
              />
            )}
            <Area
              type="monotone"
              dataKey="predicted"
              name={t('prediction.predicted_modal')}
              stroke="#047857"
              strokeWidth={3}
              fill="#10b981"
              fillOpacity={0.22}
              dot={{ r: 5, fill: '#047857', stroke: '#ffffff', strokeWidth: 2 }}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      {/* Forecast Day Cards & Semantic Table */}
      <div className="overflow-x-auto rounded-2xl border border-emerald-100 bg-white">
        <table className="w-full text-left border-collapse text-xs sm:text-sm">
          <caption className="sr-only">{t('prediction.table_caption')}</caption>
          <thead className="bg-emerald-50 text-emerald-950 font-bold">
            <tr>
              <th scope="col" className="py-2.5 px-3.5">{t('prediction.day')}</th>
              <th scope="col" className="py-2.5 px-3.5 text-right">{t('prediction.predicted_modal')}</th>
              <th scope="col" className="py-2.5 px-3.5 text-right">{t('prediction.confidence_range')}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {prediction.forecasts.map((f) => (
              <tr key={f.predicted_date}>
                <td className="py-2.5 px-3.5 font-semibold text-slate-800">
                  {formatObservationDate(f.predicted_date, language)}
                </td>
                <td className="py-2.5 px-3.5 text-right font-extrabold text-emerald-800">
                  {formatINR(f.predicted_modal_price)}
                </td>
                <td className="py-2.5 px-3.5 text-right text-slate-600 font-medium">
                  {f.lower_bound !== null && f.upper_bound !== null
                    ? `${formatINR(f.lower_bound)} – ${formatINR(f.upper_bound)}`
                    : t('prediction.no_confidence')}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </figure>
  );
};
