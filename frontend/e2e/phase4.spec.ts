import { test, expect } from '@playwright/test';

const VIEWPORTS = [
  { name: 'mobile-360', width: 360, height: 740 },
  { name: 'mobile-390', width: 390, height: 844 },
  { name: 'tablet-768', width: 768, height: 1024 },
  { name: 'laptop-1024', width: 1024, height: 768 },
  { name: 'desktop-1440', width: 1440, height: 900 },
];

test.describe('Phase 4 Responsive & Route Verification (Mocked API)', () => {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      localStorage.setItem('raitha_mitra_lang', 'en');
    });

    await page.route('**/api/v1/**', async (route) => {
      const url = route.request().url();
      if (url.includes('/health')) {
        return route.fulfill({ json: { status: 'healthy', version: '1.0.0', environment: 'test', database: { status: 'connected' }, services: {} } });
      }
      if (url.includes('/data-status')) {
        return route.fulfill({ json: { success: true, data: { last_sync_timestamp: '2026-11-28T06:00:00Z', latest_observation_date: '2026-11-28', source_status: 'operational', total_records_ingested: 250, total_records_rejected: 0, data_freshness: 'fresh', retrieval_timestamp: '2026-11-28T06:05:00Z', active_sources: 1 }, meta: null, error: null } });
      }
      if (url.includes('/sources')) {
        return route.fulfill({ json: { success: true, data: [{ name: 'Agmarknet', description: 'APMC rates', publisher: 'Ministry of Agriculture', catalog_id: '9ef84268-d588-465a-a308-a864a43d0070', endpoint_url: 'https://data.gov.in', update_cadence: 'Daily', is_real_time: false, disclaimer: 'Official bulletin.' }], meta: null, error: null } });
      }
      if (url.includes('/states')) {
        return route.fulfill({ json: { success: true, data: [{ name: 'Karnataka', record_count: 10, market_count: 2 }], meta: null, error: null } });
      }
      if (url.includes('/districts')) {
        return route.fulfill({ json: { success: true, data: [{ state: 'Karnataka', name: 'Mandya', record_count: 5, market_count: 1 }], meta: null, error: null } });
      }
      if (url.includes('/markets')) {
        return route.fulfill({ json: { success: true, data: [{ name: 'Mandya', district: 'Mandya', state: 'Karnataka', record_count: 5, latest_observation_date: '2026-11-28' }], meta: null, error: null } });
      }
      if (url.includes('/commodities')) {
        return route.fulfill({ json: { success: true, data: [{ name: 'Ragi (Finger Millet)', name_kn: 'ರಾಗಿ', category: 'Millets', market_count: 2, record_count: 5 }], meta: null, error: null } });
      }
      if (url.includes('/prices/today')) {
        return route.fulfill({ json: { success: true, data: [{ state: 'Karnataka', district: 'Mandya', market: 'Mandya', commodity: 'Ragi (Finger Millet)', variety: 'Local', arrival_date: '2026-11-28', min_price: 3400, max_price: 3850, modal_price: 3650, price_unit: 'Rs/Quintal', source: 'AGMARKNET', retrieval_timestamp: '2026-11-28T06:00:00Z', freshness_status: 'fresh' }], meta: { source: 'AGMARKNET', data_as_of: '2026-11-28', total_records: 1, total_pages: 1 }, error: null } });
      }
      if (url.includes('/prices/history')) {
        return route.fulfill({ json: { success: true, data: { commodity: 'Ragi (Finger Millet)', market: 'Mandya', days_requested: 3, records_found: 2, status: 'complete', history: [{ observation_date: '2026-11-26', modal_price: 3500, min_price: 3300, max_price: 3700, status: 'recorded' }, { observation_date: '2026-11-27', modal_price: null, min_price: null, max_price: null, status: 'missing_day' }, { observation_date: '2026-11-28', modal_price: 3650, min_price: 3400, max_price: 3850, status: 'recorded' }] }, meta: null, error: null } });
      }
      if (url.includes('/predictions/three-day')) {
        return route.fulfill({ json: { success: true, data: { commodity: 'Ragi (Finger Millet)', market: 'Mandya', status: 'insufficient_data', forecasts: [] }, meta: null, error: null } });
      }
      if (url.includes('/prices/compare')) {
        return route.fulfill({ json: { success: true, data: [{ market: 'Mandya', district: 'Mandya', state: 'Karnataka', commodity: 'Ragi (Finger Millet)', variety: 'Local', min_price: 3400, max_price: 3850, modal_price: 3650, observation_date: '2026-11-28', price_unit: 'Rs/Quintal', freshness_status: 'fresh' }], meta: null, error: null } });
      }
      if (url.includes('/insights')) {
        return route.fulfill({ json: { success: true, data: { commodity: 'Ragi (Finger Millet)', market: 'Mandya', generated_at: '2026-11-28T06:05:00Z', disclaimer: 'Reference only.', insights: [] }, meta: null, error: null } });
      }
      return route.fulfill({ json: { success: true, data: [], meta: null, error: null } });
    });
  });

  for (const vp of VIEWPORTS) {
    test(`Landing and Dashboard render without horizontal overflow on ${vp.name}`, async ({ page }) => {
      await page.setViewportSize({ width: vp.width, height: vp.height });
      await page.goto('/');
      await expect(page.getByRole('heading', { level: 1 })).toBeVisible();

      const landingOverflow = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth + 1
      );
      expect(landingOverflow).toBe(false);

      await page.goto('/dashboard');
      // Scope to the price card: the same amount also appears in the table,
      // and an unscoped getByText() fails Playwright's strict-mode check.
      await expect(page.getByRole('article').getByText('₹3,650').first()).toBeVisible();

      const dashOverflow = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth + 1
      );
      expect(dashOverflow).toBe(false);
    });
  }
});
