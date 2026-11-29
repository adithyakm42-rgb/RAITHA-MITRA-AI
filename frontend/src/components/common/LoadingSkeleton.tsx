import React from 'react';
import { useLanguage } from '../../context/LanguageContext';

interface LoadingSkeletonProps {
  count?: number;
  variant?: 'card' | 'chart' | 'table';
}

export const LoadingSkeleton: React.FC<LoadingSkeletonProps> = ({
  count = 3,
  variant = 'card',
}) => {
  const { t } = useLanguage();

  if (variant === 'chart') {
    return (
      <div
        role="status"
        aria-label={t('states.loading')}
        className="glass-panel rounded-3xl p-6 animate-pulse space-y-4"
      >
        <div className="h-5 w-48 bg-emerald-200/70 rounded-lg" />
        <div className="h-56 w-full bg-emerald-100/70 rounded-2xl" />
        <span className="sr-only">{t('states.loading')}</span>
      </div>
    );
  }

  if (variant === 'table') {
    return (
      <div
        role="status"
        aria-label={t('states.loading')}
        className="glass-panel rounded-3xl p-6 animate-pulse space-y-3"
      >
        <div className="h-6 w-56 bg-emerald-200/70 rounded-lg" />
        {Array.from({ length: count }).map((_, idx) => (
          <div key={idx} className="h-12 w-full bg-emerald-100/60 rounded-xl" />
        ))}
        <span className="sr-only">{t('states.loading')}</span>
      </div>
    );
  }

  return (
    <div
      role="status"
      aria-label={t('states.loading')}
      className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
    >
      {Array.from({ length: count }).map((_, idx) => (
        <div
          key={idx}
          className="glass-panel rounded-3xl p-6 animate-pulse space-y-4 shadow-farmer-card"
        >
          <div className="flex justify-between">
            <div className="h-5 w-32 bg-emerald-200/80 rounded-lg" />
            <div className="h-5 w-20 bg-emerald-100 rounded-full" />
          </div>
          <div className="h-10 w-36 bg-emerald-200/90 rounded-xl" />
          <div className="h-4 w-full bg-emerald-100/70 rounded" />
        </div>
      ))}
      <span className="sr-only">{t('states.loading')}</span>
    </div>
  );
};
