import React from 'react';
import { ShieldCheck, Phone } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

export const Footer: React.FC = () => {
  const { t } = useLanguage();

  return (
    <footer className="mt-12 bg-forest-950 text-emerald-100/85 py-8 border-t border-emerald-900 pb-24 lg:pb-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-center justify-between gap-4 text-xs sm:text-sm">
        <div className="flex items-center gap-2 text-center md:text-left">
          <ShieldCheck className="w-5 h-5 text-emerald-400 flex-shrink-0" aria-hidden="true" />
          <span className="font-bold text-white">
            {t('app.name')} • {t('footer.built_for')}
          </span>
        </div>

        <p className="text-center text-emerald-200/80 max-w-xl">
          {t('footer.disclaimer')}
        </p>

        <a
          href="tel:18001801551"
          className="inline-flex items-center gap-1.5 text-amber-400 font-bold hover:underline whitespace-nowrap"
        >
          <Phone className="w-4 h-4" aria-hidden="true" />
          <span>{t('footer.kisan_call')}</span>
        </a>
      </div>
    </footer>
  );
};
