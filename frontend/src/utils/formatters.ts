import type { Language } from '../context/LanguageContext';

const COMMODITY_KANNADA_MAP: Record<string, string> = {
  'ragi (finger millet)': 'ರಾಗಿ (Ragi)',
  'ragi': 'ರಾಗಿ (Ragi)',
  'paddy (common)': 'ಭತ್ತ (ಸಾಮಾನ್ಯ)',
  'paddy (basmati)': 'ಬಾಸುಮತಿ ಭತ್ತ',
  'paddy(dhan)(common)': 'ಭತ್ತ (Paddy)',
  'onion': 'ಈರುಳ್ಳಿ (Onion)',
  'tomato': 'ಟೊಮೇಟೊ (Tomato)',
  'sugarcane': 'ಕಬ್ಬು (Sugarcane)',
  'maize': 'ಮೆಕ್ಕೆಜೋಳ (Maize)',
  'turmeric': 'ಅರಿಶಿನ (Turmeric)',
  'cotton': 'ಹತ್ತಿ (Cotton)',
  'groundnut': 'ಶೇಂಗಾ / ಕಡಲೆಕಾಯಿ',
  'garlic': 'ಬೆಳ್ಳುಳ್ಳಿ (Garlic)',
  'potato': 'ಆಲೂಗಡ್ಡೆ (Potato)',
  'arhar (tur/red gram)(whole)': 'ತೊಗರಿ ಬೇಳೆ (Tur)',
  'bengal gram(gram)(whole)': 'ಕಡಲೆ ಕಾಳು (Bengal Gram)',
};

export function formatCommodityLabel(name: string, language: Language): string {
  if (!name) return '';
  if (language === 'kn') {
    const mapped = COMMODITY_KANNADA_MAP[name.trim().toLowerCase()];
    if (mapped) return mapped;
  }
  return name;
}

export function formatINR(amount: number | null | undefined): string {
  if (amount === null || amount === undefined || Number.isNaN(amount)) {
    return '—';
  }
  return `₹${amount.toLocaleString('en-IN', { maximumFractionDigits: 0 })}`;
}

export function formatObservationDate(dateStr: string | null | undefined, language: Language): string {
  if (!dateStr) return '—';
  try {
    const d = new Date(`${dateStr}T00:00:00`);
    if (Number.isNaN(d.getTime())) return dateStr;
    return d.toLocaleDateString(language === 'kn' ? 'kn-IN' : 'en-IN', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
    });
  } catch {
    return dateStr;
  }
}

export function formatTimestamp(ts: string | null | undefined, language: Language): string {
  if (!ts) return '—';
  try {
    const d = new Date(ts);
    if (Number.isNaN(d.getTime())) return ts;
    return d.toLocaleString(language === 'kn' ? 'kn-IN' : 'en-IN', {
      day: '2-digit',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return ts;
  }
}

export function isTodayCalendarDate(dateStr: string): boolean {
  const today = new Date().toISOString().slice(0, 10);
  return dateStr === today;
}
