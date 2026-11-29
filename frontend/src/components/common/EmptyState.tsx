import React from 'react';
import { Sprout, RotateCcw } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

interface EmptyStateProps {
  title?: string;
  description?: string;
  onReset?: () => void;
}

export const EmptyState: React.FC<EmptyStateProps> = ({ title, description, onReset }) => {
  const { t } = useLanguage();

  return (
    <div className="glass-panel rounded-3xl p-8 text-center space-y-4 shadow-farmer-card">
      <div className="w-14 h-14 mx-auto rounded-2xl bg-emerald-100 text-emerald-700 flex items-center justify-center border border-emerald-200">
        <Sprout className="w-7 h-7" aria-hidden="true" />
      </div>
      <div className="space-y-1.5 max-w-md mx-auto">
        <h3 className="text-lg font-bold text-slate-900">
          {title || t('states.empty_title')}
        </h3>
        <p className="text-sm text-slate-600 font-medium">
          {description || t('states.empty_desc')}
        </p>
      </div>
      {onReset && (
        <button
          type="button"
          onClick={onReset}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-sm font-bold shadow transition-colors"
        >
          <RotateCcw className="w-4 h-4" aria-hidden="true" />
          <span>{t('dashboard.reset_filters')}</span>
        </button>
      )}
    </div>
  );
};
