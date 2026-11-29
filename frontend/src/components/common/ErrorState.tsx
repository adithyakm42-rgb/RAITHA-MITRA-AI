import React from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

interface ErrorStateProps {
  message?: string;
  onRetry?: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ message, onRetry }) => {
  const { t } = useLanguage();

  return (
    <div
      role="alert"
      className="bg-rose-50/90 border border-rose-200 rounded-3xl p-6 sm:p-8 text-center shadow-sm space-y-4"
    >
      <div className="w-12 h-12 mx-auto rounded-2xl bg-rose-100 text-rose-700 flex items-center justify-center">
        <AlertTriangle className="w-6 h-6" aria-hidden="true" />
      </div>
      <div className="space-y-1.5 max-w-md mx-auto">
        <h3 className="text-lg font-extrabold text-rose-950">{t('states.error_title')}</h3>
        <p className="text-sm font-medium text-rose-800">
          {message || t('states.backend_offline')}
        </p>
      </div>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-rose-700 hover:bg-rose-800 text-white text-sm font-bold shadow transition-colors"
        >
          <RefreshCw className="w-4 h-4" aria-hidden="true" />
          <span>{t('states.error_retry')}</span>
        </button>
      )}
    </div>
  );
};
