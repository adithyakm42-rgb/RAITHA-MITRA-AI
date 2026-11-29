import React from 'react';
import { MapPin } from 'lucide-react';
import type { StateItem } from '../../types/api';
import { useLanguage } from '../../context/LanguageContext';

interface StateSelectorProps {
  states: StateItem[];
  value: string;
  onChange: (state: string) => void;
  disabled?: boolean;
}

export const StateSelector: React.FC<StateSelectorProps> = ({
  states,
  value,
  onChange,
  disabled = false,
}) => {
  const { t } = useLanguage();
  const id = 'state-selector-input';

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-xs font-bold uppercase tracking-wider text-emerald-900 flex items-center gap-1.5">
        <MapPin className="w-3.5 h-3.5 text-emerald-700" aria-hidden="true" />
        <span>{t('dashboard.select_state')}</span>
      </label>
      <select
        id={id}
        value={value}
        disabled={disabled}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-xl border border-emerald-200 bg-white px-3.5 py-2.5 text-sm font-semibold text-slate-900 shadow-sm focus:border-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-500/30 disabled:opacity-60"
      >
        <option value="all">{t('dashboard.all_states')}</option>
        {states.map((st) => (
          <option key={st.name} value={st.name}>
            {st.name} ({st.market_count})
          </option>
        ))}
      </select>
    </div>
  );
};
