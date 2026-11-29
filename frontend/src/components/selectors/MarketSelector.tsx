import React from 'react';
import { Building2 } from 'lucide-react';
import type { MarketItem } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';

interface MarketSelectorProps {
  markets: MarketItem[];
  value: string;
  onChange: (market: string) => void;
  disabled?: boolean;
}

export const MarketSelector: React.FC<MarketSelectorProps> = ({
  markets,
  value,
  onChange,
  disabled = false,
}) => {
  const { t } = useLanguage();
  const id = 'market-selector-input';

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-xs font-bold uppercase tracking-wider text-emerald-900 flex items-center gap-1.5">
        <Building2 className="w-3.5 h-3.5 text-emerald-700" aria-hidden="true" />
        <span>{t('dashboard.select_market')}</span>
      </label>
      <select
        id={id}
        value={value}
        disabled={disabled}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-xl border border-emerald-200 bg-white px-3.5 py-2.5 text-sm font-semibold text-slate-900 shadow-sm focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500/30 disabled:opacity-60"
      >
        <option value="all">{t('dashboard.all_markets')}</option>
        {markets.map((m) => (
          <option key={`${m.state}-${m.district}-${m.name}`} value={m.name}>
            {m.name} ({m.district})
          </option>
        ))}
      </select>
    </div>
  );
};
