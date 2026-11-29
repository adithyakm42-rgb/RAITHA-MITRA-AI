import React from 'react';
import { Search, X } from 'lucide-react';
import type { CommodityItem } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';
import { formatCommodityLabel } from '../../utils/formatters';

interface CropSearchProps {
  value: string;
  onChange: (commodity: string) => void;
  commodities?: CommodityItem[];
}

const DEFAULT_SUGGESTIONS = [
  'Ragi (Finger Millet)',
  'Onion',
  'Tomato',
  'Paddy (Common)',
  'Sugarcane',
];

export const CropSearch: React.FC<CropSearchProps> = ({
  value,
  onChange,
  commodities = [],
}) => {
  const { language, t } = useLanguage();
  const id = 'crop-search-input';

  const suggestionNames =
    commodities.length > 0
      ? commodities.slice(0, 5).map((c) => c.name)
      : DEFAULT_SUGGESTIONS;

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-xs font-bold uppercase tracking-wider text-emerald-900 flex items-center gap-1.5">
        <Search className="w-3.5 h-3.5 text-emerald-700" aria-hidden="true" />
        <span>{t('dashboard.search_crop')}</span>
      </label>
      <div className="relative">
        <input
          id={id}
          type="text"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={t('dashboard.search_placeholder')}
          list="crop-suggestions-datalist"
          className="w-full rounded-xl border border-emerald-200 bg-white pl-3.5 pr-10 py-2.5 text-sm font-semibold text-slate-900 shadow-sm focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500/30"
        />
        {value && (
          <button
            type="button"
            onClick={() => onChange('')}
            aria-label={t('dashboard.reset_filters')}
            className="absolute right-2 top-1/2 -translate-y-1/2 p-1 text-slate-400 hover:text-slate-700 rounded-lg"
          >
            <X className="w-4 h-4" aria-hidden="true" />
          </button>
        )}
        <datalist id="crop-suggestions-datalist">
          {suggestionNames.map((name) => (
            <option key={name} value={name} />
          ))}
        </datalist>
      </div>

      {/* Quick farmer-friendly crop suggestion pills */}
      <div className="flex items-center gap-1.5 flex-wrap pt-1">
        <span className="text-[11px] font-semibold text-slate-500">
          {t('dashboard.quick_suggestions')}
        </span>
        {suggestionNames.map((name) => {
          const active = value.toLowerCase() === name.toLowerCase();
          return (
            <button
              key={name}
              type="button"
              onClick={() => onChange(active ? '' : name)}
              className={`px-2.5 py-1 rounded-full text-xs font-bold border transition-colors ${
                active
                  ? 'bg-emerald-700 text-white border-emerald-700'
                  : 'bg-emerald-50 hover:bg-emerald-100 text-emerald-900 border-emerald-200'
              }`}
            >
              {formatCommodityLabel(name, language)}
            </button>
          );
        })}
      </div>
    </div>
  );
};
