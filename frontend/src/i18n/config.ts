import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import enTranslations from '../locales/en.json';
import knTranslations from '../locales/kn.json';

const savedLang = typeof window !== 'undefined' ? localStorage.getItem('raitha_mitra_lang') : null;
const initialLang = savedLang === 'en' || savedLang === 'kn' ? savedLang : 'kn';

i18n.use(initReactI18next).init({
  resources: {
    en: { translation: enTranslations },
    kn: { translation: knTranslations },
  },
  lng: initialLang,
  fallbackLng: 'en',
  interpolation: {
    escapeValue: false,
  },
});

export default i18n;
