import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen, act } from '@testing-library/react';
import { LanguageProvider, useLanguage } from '../context/LanguageContext';

const TestComponent = () => {
  const { language, toggleLanguage, setLanguage, t } = useLanguage();
  return (
    <div>
      <span data-testid="current-lang">{language}</span>
      <span data-testid="app-name">{t('app.name')}</span>
      <span data-testid="greeting">{t('dashboard.welcome')}</span>
      <span data-testid="page-info">{t('states.page_info', { page: 2, total: 5 })}</span>
      <button type="button" onClick={toggleLanguage} data-testid="toggle-btn">
        Toggle
      </button>
      <button type="button" onClick={() => setLanguage('en')} data-testid="set-en-btn">
        Set EN
      </button>
      <button type="button" onClick={() => setLanguage('kn')} data-testid="set-kn-btn">
        Set KN
      </button>
    </div>
  );
};

describe('LanguageContext Localization (i18next)', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('switches seamlessly between Kannada and English and persists choice', () => {
    render(
      <LanguageProvider>
        <TestComponent />
      </LanguageProvider>
    );

    const initialLang = screen.getByTestId('current-lang').textContent;
    expect(['kn', 'en']).toContain(initialLang);

    act(() => {
      screen.getByTestId('set-kn-btn').click();
    });

    expect(screen.getByTestId('current-lang').textContent).toBe('kn');
    expect(screen.getByTestId('app-name').textContent).toBe('ರೈತ ಮಿತ್ರ AI');
    expect(screen.getByTestId('greeting').textContent).toContain('ನಮಸ್ಕಾರ, ರೈತ ಬಂಧು');
    expect(localStorage.getItem('raitha_mitra_lang')).toBe('kn');
    expect(document.documentElement.lang).toBe('kn');

    act(() => {
      screen.getByTestId('set-en-btn').click();
    });

    expect(screen.getByTestId('current-lang').textContent).toBe('en');
    expect(screen.getByTestId('app-name').textContent).toBe('RAITHA MITRA AI');
    expect(screen.getByTestId('greeting').textContent).toContain('Namaskara, Farmer Friend');
    expect(screen.getByTestId('page-info').textContent).toBe('Page 2 of 5');
    expect(localStorage.getItem('raitha_mitra_lang')).toBe('en');
    expect(document.documentElement.lang).toBe('en');

    act(() => {
      screen.getByTestId('toggle-btn').click();
    });

    expect(screen.getByTestId('current-lang').textContent).toBe('kn');
  });
});
