import { createContext, useContext, useEffect, type ReactNode } from 'react';
import { useTranslation } from 'react-i18next';
import '../i18n/config';

export type Language = 'kn' | 'en';

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  toggleLanguage: () => void;
  t: (path: string, fallbackOrOptions?: string | Record<string, unknown>) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export const LanguageProvider = ({ children }: { children: ReactNode }) => {
  const { t: i18nT, i18n } = useTranslation();

  const language: Language = i18n.language === 'en' ? 'en' : 'kn';

  const setLanguage = (lang: Language) => {
    i18n.changeLanguage(lang);
    if (typeof window !== 'undefined') {
      localStorage.setItem('raitha_mitra_lang', lang);
    }
  };

  const toggleLanguage = () => {
    setLanguage(language === 'kn' ? 'en' : 'kn');
  };

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  const t = (path: string, fallbackOrOptions?: string | Record<string, unknown>): string => {
    if (typeof fallbackOrOptions === 'string') {
      return i18nT(path, { defaultValue: fallbackOrOptions });
    }
    if (fallbackOrOptions) {
      return i18nT(path, fallbackOrOptions);
    }
    return i18nT(path);
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, toggleLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = (): LanguageContextType => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};
