import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient } from '@tanstack/react-query';
import i18n from '../i18n/config';
import { AppProviders, AppShell } from '../App';
import { marketService } from '../services/marketService';
import { commodityService } from '../services/commodityService';
import { priceService } from '../services/priceService';
import { predictionService } from '../services/predictionService';
import { insightService } from '../services/insightService';
import { dataStatusService } from '../services/dataStatusService';

vi.mock('../services/marketService');
vi.mock('../services/commodityService');
vi.mock('../services/priceService');
vi.mock('../services/predictionService');
vi.mock('../services/insightService');
vi.mock('../services/dataStatusService');

function renderPage(initialRoute: string) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <AppProviders client={queryClient}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <AppShell />
      </MemoryRouter>
    </AppProviders>
  );
}

describe('Phase 4 Pages, APIs, Language Switching & Accessibility', () => {
  beforeEach(async () => {
    vi.clearAllMocks();
    localStorage.setItem('raitha_mitra_lang', 'en');
    await i18n.changeLanguage('en');

    vi.mocked(dataStatusService.getDataStatus).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        last_sync_timestamp: '2026-11-28T06:00:00Z',
        latest_observation_date: '2026-11-28',
        source_status: 'operational',
        total_records_ingested: 540,
        total_records_rejected: 4,
        data_freshness: 'fresh',
        retrieval_timestamp: '2026-11-28T06:05:00Z',
        active_sources: 1,
      },
    });

    vi.mocked(dataStatusService.getSources).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: [
        {
          name: 'Agmarknet (Open Government Data Portal)',
          description: 'Daily mandi market prices submitted by APMC secretaries.',
          publisher: 'Ministry of Agriculture and Farmers Welfare',
          catalog_id: '9ef84268-d588-465a-a308-a864a43d0070',
          endpoint_url: 'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070',
          update_cadence: 'Periodic daily updates',
          is_real_time: false,
          disclaimer: 'Periodic official updates.',
        },
      ],
    });

    vi.mocked(marketService.getStates).mockResolvedValue({ success: true, data: [], meta: null, error: null });
    vi.mocked(marketService.getDistricts).mockResolvedValue({ success: true, data: [], meta: null, error: null });
    vi.mocked(marketService.getMarkets).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: [
        {
          name: 'Mandya',
          district: 'Mandya',
          state: 'Karnataka',
          record_count: 12,
          latest_observation_date: '2026-11-28',
        },
      ],
    });
    vi.mocked(commodityService.getCommodities).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: [
        {
          name: 'Ragi (Finger Millet)',
          name_kn: 'ರಾಗಿ',
          category: 'Millets',
          market_count: 4,
          record_count: 15,
        },
      ],
    });
  });

  it('renders Landing Page with live API coverage, government sources, 3D fallback, and switches to Kannada', async () => {
    renderPage('/');

    expect(
      await screen.findByText(/Know Your True Mandi Price Before You Harvest & Sell/i, {}, { timeout: 5000 })
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Explore Market Prices/i })).toHaveAttribute('href', '/prices/today');
    expect(screen.getByRole('link', { name: /Open Farmer Dashboard/i })).toHaveAttribute('href', '/dashboard');

    // Accessible static hero image fallback
    const heroImg = screen.getByRole('img', { name: /agricultural harvest/i });
    expect(heroImg).toBeInTheDocument();

    // Real stats from /api/v1/data-status
    expect(await screen.findByText('540')).toBeInTheDocument();
    expect(await screen.findByText(/Agmarknet \(Open Government Data Portal\)/i)).toBeInTheDocument();

    // Landmarks & skip link accessibility check
    expect(screen.getByRole('link', { name: /Skip to main content/i })).toHaveAttribute('href', '#main-content');
    expect(screen.getByRole('navigation', { name: 'Primary' })).toBeInTheDocument();
    expect(screen.getByRole('navigation', { name: 'Mobile Bottom Navigation' })).toBeInTheDocument();

    // Switch to Kannada dynamically
    fireEvent.click(screen.getByTestId('language-switcher'));
    expect(await screen.findByText(/ಬೆಳೆ ಮಾರಾಟ ಮಾಡುವ ಮುನ್ನ ನಿಜವಾದ ಮಂಡಿ ಬೆಲೆ ತಿಳಿಯಿರಿ/i)).toBeInTheDocument();
  });

  it('renders Today Prices page with API records and metadata', async () => {
    vi.mocked(priceService.getTodayPrices).mockResolvedValue({
      success: true,
      meta: {
        source: 'AGMARKNET',
        data_as_of: '2026-11-28',
        retrieved_at: '2026-11-28T07:00:00Z',
        page: 1,
        page_size: 12,
        total_records: 1,
        total_pages: 1,
      },
      error: null,
      data: [
        {
          state: 'Maharashtra',
          district: 'Nashik',
          market: 'Lasalgaon',
          commodity: 'Onion',
          variety: 'Red',
          arrival_date: '2026-11-28',
          min_price: 2800,
          max_price: 3600,
          modal_price: 3200,
          price_unit: 'Rs/Quintal',
          source: 'AGMARKNET',
          retrieval_timestamp: '2026-11-28T07:00:00Z',
          freshness_status: 'fresh',
        },
      ],
    });

    renderPage('/prices/today');

    expect(await screen.findByText('₹3,200', {}, { timeout: 5000 })).toBeInTheDocument();
    expect(screen.getByText(/Lasalgaon, Nashik, Maharashtra/i)).toBeInTheDocument();
    expect(screen.getByText(/Records on latest date: 1/i)).toBeInTheDocument();
  });

  it('renders Historical Price page and handles insufficient_history cleanly', async () => {
    vi.mocked(priceService.getPriceHistory).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        commodity: 'Ragi (Finger Millet)',
        market: 'Mandya',
        days_requested: 3,
        records_found: 1,
        status: 'insufficient_history',
        history: [
          { observation_date: '2026-11-28', modal_price: 3650, min_price: 3400, max_price: 3850, status: 'recorded' },
        ],
      },
    });

    renderPage('/prices/history?commodity=Ragi%20(Finger%20Millet)&market=Mandya');

    expect(
      await screen.findByText(/minimum 2 observation dates required/i, {}, { timeout: 15000 })
    ).toBeInTheDocument();
    expect(screen.getByText('₹3,650')).toBeInTheDocument();
  });

  it('renders active 3-day Predictions page with model info & disclaimer', async () => {
    vi.mocked(predictionService.getThreeDayPrediction).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        commodity: 'Ragi (Finger Millet)',
        market: 'Mandya',
        district: 'Mandya',
        state: 'Karnataka',
        base_observation_date: '2026-11-28',
        model_name: 'ARIMA-Agri-v1',
        model_evaluation_info: 'MAPE: 2.8%',
        prediction_created_at: '2026-11-28T06:30:00Z',
        status: 'active',
        forecasts: [
          { predicted_date: '2026-11-29', predicted_modal_price: 3680, lower_bound: 3550, upper_bound: 3800 },
          { predicted_date: '2026-11-30', predicted_modal_price: 3710, lower_bound: 3580, upper_bound: 3840 },
          { predicted_date: '2026-12-01', predicted_modal_price: 3740, lower_bound: 3600, upper_bound: 3880 },
        ],
      },
    });

    renderPage('/predictions?commodity=Ragi%20(Finger%20Millet)&market=Mandya');

    expect(await screen.findByText('ARIMA-Agri-v1', {}, { timeout: 5000 })).toBeInTheDocument();
    expect(screen.getByText('MAPE: 2.8%')).toBeInTheDocument();
    expect(screen.getByText('₹3,680')).toBeInTheDocument();
    expect(screen.getByText(/AI predictions are estimates, not guaranteed market prices/i)).toBeInTheDocument();
  });

  it('renders Market Comparison page with sorting toggle and Insights page', async () => {
    vi.mocked(priceService.compareMarketPrices).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: [
        {
          market: 'Hubballi',
          district: 'Dharwad',
          state: 'Karnataka',
          commodity: 'Ragi (Finger Millet)',
          variety: 'Local',
          min_price: 3300,
          max_price: 3900,
          modal_price: 3750,
          observation_date: '2026-11-28',
          price_unit: 'Rs/Quintal',
          freshness_status: 'fresh',
        },
      ],
    });

    renderPage('/compare?commodity=Ragi%20(Finger%20Millet)');

    expect((await screen.findAllByText('Hubballi', {}, { timeout: 5000 })).length).toBeGreaterThan(0);
    expect(screen.getByText(/Higher modal prices do not automatically mean higher net profit/i)).toBeInTheDocument();

    const sortBtn = screen.getByRole('button', { name: /Highest Modal Price/i });
    fireEvent.click(sortBtn);

    await waitFor(() => {
      expect(priceService.compareMarketPrices).toHaveBeenCalledWith(
        expect.objectContaining({ order: 'asc' }),
        expect.anything()
      );
    });
  });

  it('renders Insights page cards and disclaimer', async () => {
    vi.mocked(insightService.getMarketInsights).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        commodity: 'Ragi (Finger Millet)',
        market: 'Mandya',
        generated_at: '2026-11-28T07:00:00Z',
        disclaimer: 'Informational reference only.',
        insights: [
          {
            type: 'better_alternate_market',
            title: 'Higher Modal Price in Alternate Mandi',
            description: "Alternative APMC 'Mysuru' reported ₹3900/Quintal.",
            severity: 'positive',
            supporting_data: { alternate_market: 'Mysuru', price_advantage: 250 },
          },
        ],
      },
    });

    renderPage('/insights?commodity=Ragi%20(Finger%20Millet)&market=Mandya');

    expect(
      await screen.findByText(/Higher Modal Price in Another Mandi/i, {}, { timeout: 5000 })
    ).toBeInTheDocument();
    expect(screen.getByText(/Alternative APMC 'Mysuru' reported ₹3900\/Quintal/i)).toBeInTheDocument();
    expect(screen.getByText(/Informational reference only/i)).toBeInTheDocument();
  });
});

