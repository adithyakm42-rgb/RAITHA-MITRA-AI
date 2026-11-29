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

function renderRoute(route = '/dashboard') {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <AppProviders client={queryClient}>
      <MemoryRouter initialEntries={[route]}>
        <AppShell />
      </MemoryRouter>
    </AppProviders>
  );
}

describe('Farmer Dashboard & Interactive Selectors (Mocked API)', () => {
  beforeEach(async () => {
    vi.clearAllMocks();
    localStorage.setItem('raitha_mitra_lang', 'en');
    await i18n.changeLanguage('en');

    vi.mocked(dataStatusService.getHealthStatus).mockResolvedValue({
      status: 'healthy',
      version: '1.0.0',
      environment: 'test',
      database: { status: 'connected' },
      services: { api: 'ok' },
    });

    vi.mocked(dataStatusService.getDataStatus).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        last_sync_timestamp: '2026-11-28T08:00:00Z',
        latest_observation_date: '2026-11-27',
        source_status: 'operational',
        total_records_ingested: 120,
        total_records_rejected: 2,
        data_freshness: 'fresh',
        retrieval_timestamp: '2026-11-28T08:05:00Z',
        active_sources: 1,
      },
    });

    vi.mocked(marketService.getStates).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: [
        { name: 'Karnataka', record_count: 80, market_count: 10 },
        { name: 'Maharashtra', record_count: 40, market_count: 5 },
      ],
    });

    vi.mocked(marketService.getDistricts).mockImplementation(async (state) => ({
      success: true,
      meta: null,
      error: null,
      data:
        state === 'Maharashtra'
          ? [{ state: 'Maharashtra', name: 'Nashik', record_count: 20, market_count: 2 }]
          : [{ state: 'Karnataka', name: 'Mandya', record_count: 45, market_count: 4 }],
    }));

    vi.mocked(marketService.getMarkets).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: [
        {
          name: 'Mandya',
          district: 'Mandya',
          state: 'Karnataka',
          record_count: 30,
          latest_observation_date: '2026-11-27',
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
          market_count: 8,
          record_count: 40,
        },
      ],
    });

    vi.mocked(priceService.getTodayPrices).mockResolvedValue({
      success: true,
      meta: {
        source: 'AGMARKNET',
        data_as_of: '2026-11-27',
        retrieved_at: '2026-11-28T08:00:00Z',
        page: 1,
        page_size: 6,
        total_records: 1,
        total_pages: 1,
      },
      error: null,
      data: [
        {
          state: 'Karnataka',
          district: 'Mandya',
          market: 'Mandya',
          commodity: 'Ragi (Finger Millet)',
          variety: 'Local',
          arrival_date: '2026-11-27',
          min_price: 3400,
          max_price: 3850,
          modal_price: 3650,
          price_unit: 'Rs/Quintal',
          source: 'AGMARKNET',
          retrieval_timestamp: '2026-11-28T08:00:00Z',
          freshness_status: 'fresh',
        },
      ],
    });

    vi.mocked(priceService.getPriceHistory).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        commodity: 'Ragi (Finger Millet)',
        market: 'Mandya',
        days_requested: 3,
        records_found: 2,
        status: 'complete',
        history: [
          { observation_date: '2026-11-25', modal_price: 3400, min_price: 3200, max_price: 3600, status: 'recorded' },
          { observation_date: '2026-11-26', modal_price: null, min_price: null, max_price: null, status: 'missing_day' },
          { observation_date: '2026-11-27', modal_price: 3650, min_price: 3400, max_price: 3850, status: 'recorded' },
        ],
      },
    });

    vi.mocked(predictionService.getThreeDayPrediction).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        commodity: 'Ragi (Finger Millet)',
        market: 'Mandya',
        district: 'Mandya',
        state: 'Karnataka',
        base_observation_date: null,
        model_name: null,
        model_evaluation_info: null,
        prediction_created_at: null,
        status: 'insufficient_data',
        forecasts: [],
      },
    });

    vi.mocked(priceService.compareMarketPrices).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: [
        {
          market: 'Mysuru (Bandipalya)',
          district: 'Mysuru',
          state: 'Karnataka',
          commodity: 'Ragi (Finger Millet)',
          variety: 'Local',
          min_price: 3600,
          max_price: 4100,
          modal_price: 3900,
          observation_date: '2026-11-27',
          price_unit: 'Rs/Quintal',
          freshness_status: 'fresh',
        },
        {
          market: 'Mandya',
          district: 'Mandya',
          state: 'Karnataka',
          commodity: 'Ragi (Finger Millet)',
          variety: 'Local',
          min_price: 3400,
          max_price: 3850,
          modal_price: 3650,
          observation_date: '2026-11-27',
          price_unit: 'Rs/Quintal',
          freshness_status: 'fresh',
        },
      ],
    });

    vi.mocked(insightService.getMarketInsights).mockResolvedValue({
      success: true,
      meta: null,
      error: null,
      data: {
        commodity: 'Ragi (Finger Millet)',
        market: 'Mandya',
        generated_at: '2026-11-28T08:05:00Z',
        disclaimer: 'Market intelligence indicators are for informational reference only.',
        insights: [
          {
            type: 'price_trend_increase',
            title: 'Upward Price Movement',
            description: 'Modal price increased by ₹250/Quintal (+7.4%) from ₹3400 on 2026-11-25 to ₹3650 on 2026-11-27.',
            severity: 'positive',
            supporting_data: { absolute_change: 250, percentage_change: 7.4 },
          },
        ],
      },
    });
  });

  it('loads today prices, missing-day history, insufficient prediction notice, comparison, and insights', async () => {
    renderRoute('/dashboard');

    await waitFor(
      () => {
        expect(screen.getAllByText('₹3,650').length).toBeGreaterThan(0);
        expect(screen.getAllByText(/No Auction \/ Missing Data/i).length).toBeGreaterThan(0);
      },
      { timeout: 15000 }
    );

    expect(screen.getByText(/Earlier observation \(not today's date\)/i)).toBeInTheDocument();
    expect(screen.getByText(/Not enough reliable historical data to generate a prediction/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Mysuru \(Bandipalya\)/).length).toBeGreaterThan(0);
    expect(screen.getByText(/Modal price increased by ₹250\/Quintal/i)).toBeInTheDocument();
    expect(screen.getByText(/AI predictions are estimates, not guaranteed market prices/i)).toBeInTheDocument();
  });

  it('supports cascading state -> district selection and crop search filters', async () => {
    renderRoute('/dashboard');

    await screen.findByRole('option', { name: /Maharashtra/i }, { timeout: 10000 });
    const stateSelect = screen.getByLabelText(/State/i);
    fireEvent.change(stateSelect, { target: { value: 'Maharashtra' } });

    await waitFor(
      () => {
        expect(marketService.getDistricts).toHaveBeenCalledWith('Maharashtra', expect.anything());
      },
      { timeout: 5000 }
    );

    await screen.findByRole('option', { name: /Nashik/i }, { timeout: 5000 });
    const districtSelect = screen.getByLabelText(/District/i);
    fireEvent.change(districtSelect, { target: { value: 'Nashik' } });

    const cropInput = screen.getByLabelText(/Search Crop/i);
    fireEvent.change(cropInput, { target: { value: 'Onion' } });

    await waitFor(
      () => {
        expect(priceService.getTodayPrices).toHaveBeenCalledWith(
          expect.objectContaining({
            state: 'Maharashtra',
            district: 'Nashik',
            commodity: 'Onion',
          }),
          expect.anything()
        );
      },
      { timeout: 5000 }
    );
  });

  it('renders clear error recovery UI when price API fails', async () => {
    vi.mocked(priceService.getTodayPrices).mockRejectedValueOnce(new Error('Database unreachable'));

    renderRoute('/dashboard');

    await waitFor(
      () => {
        expect(screen.getByRole('alert')).toBeInTheDocument();
        expect(screen.getByText(/Database unreachable/i)).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    const retryBtn = screen.getByRole('button', { name: /Try Again/i });
    expect(retryBtn).toBeInTheDocument();
  });
});



