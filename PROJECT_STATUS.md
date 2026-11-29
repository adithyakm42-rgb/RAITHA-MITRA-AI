# PROJECT_STATUS.md

**Project:** RAITHA MITRA AI
**Status date:** 28 November 2026
**Purpose:** Replaces informal status claims with checked evidence. A phase is marked
**Done** only when its code exists AND its tests were run and passed. "Implemented" in
code but not run is marked **Written, not run**.

---

## 1. Phase status

| # | Phase | Status | Evidence | Still needed |
|---|---|---|---|---|
| 1 | Foundation | **Written, not run** | Backend and frontend structure, Docker files, `.env.example`, Alembic migrations present. | `docker compose up` on a machine with Docker. |
| 2 | Data ingestion | **Blocked: live API not verified** | Client, validation, normalization, and scheduler written. Tests use recorded fixtures only. | Live data.gov.in check (see section 3). Filter names, date filter, and field names are unconfirmed. |
| 3 | Backend APIs | **Written, not run here** | Endpoints for prices, history, compare, insights, predictions, data status, and sources exist. Test files exist. Last recorded pytest cache shows no failures. | Re-run `pytest` in a working Python environment. FastAPI was not installed in this pass. |
| 4 | Frontend | **Partly verified** | Pages, components, and i18n files present. Playwright failure cause identified and fixed (see section 2). | TypeScript, Vitest, and Playwright could not run here: the bundled `node_modules` was built for Windows. Run `npm install` locally, then `npm test` and `npm run test:e2e`. |
| 5 | Intelligence (insights) | **Partial** | One insight service function with rule-based logic. | Trend, average, and comparison rules still need full coverage and unit tests. |
| 6 | ML prediction | **Engine done (tested); not wired** | `backend/app/ml/forecasting.py` added. 18 tests pass (see section 4). | Connect to a training job that reads `market_prices` and writes `price_predictions`. Calibrate thresholds on real data. |
| 7 | Farmer personalization | **Not implemented** | Only a basic `Farmer` table exists. No login, no favourites endpoints. | Auth design decision (see section 5), then build. |
| 8 | Voice chatbot | **Not implemented** | None. This is not in the master specification. | Product decisions first: speech provider, Kannada voice support, and whether an external LLM is allowed. |
| 9 | Production | **Not ready** | Compose file exists. Not tested. | PostgreSQL migration test, secrets handling, HTTPS, backups, health checks, and a deployment run. |

---

## 2. What changed in this pass

1. **Fixed the five failing Playwright tests.** All five run the same test body, at five
   viewport sizes. The cause was `getByText('₹3,650')`, which matched three elements.
   The locator is now scoped to the price card (`getByRole('article')`).
   *Not yet re-run:* a Playwright browser is needed.
2. **Added the ML forecasting engine** (`backend/app/ml/forecasting.py`). Details in section 4.
3. **Added `numpy` and `scikit-learn`** to `backend/requirements.txt`. The engine needs them,
   and the file did not list them.
4. **Added this status file.**

---

## 3. Blocker: live data.gov.in verification (Phase 2)

The Phase 0 checks are still open:

- The official resource page says the API for resource `9ef84268-d588-465a-a308-a864a43d0070`
  "does not exist" and offers a "Request API" button.
- The page lists data coverage ending 23/04/2025. Today is 28/11/2026.
- The ingestion client hard-codes `filters[state]`, `filters[district]`, and
  `filters[commodity]`. It has **no arrival-date filter**, so three-day history cannot be
  requested by date yet.
- Field names (`state`, `district`, `market`, `commodity`, `arrival_date`, `min_price`,
  `max_price`, `modal_price`) are assumed, not confirmed.

**To close this:** register on data.gov.in, set `DATA_GOV_IN_API_KEY`, and run
`phase0/fetch_mandi_sample.py` (see `DATA_SOURCE_VALIDATION.md`). Send the output. Until
then, Phase 2 must not be called complete, and the three-day history feature is at risk.

---

## 4. ML engine: what it does and what it does not

**Does:**
- Uses only observed prices. Missing days are never filled, and a missing target day never
  becomes a training sample.
- Splits by time (80% train, 20% test). Training targets must all end before the test
  period starts.
- Compares three candidates on the same held-out data: persistence (last price), moving
  average (mean of last 3), and random forest.
- Publishes a forecast only if the best candidate beats persistence. Otherwise it returns
  `insufficient_data`.
- Gives forecasts for the next three calendar days.
- Produces no prediction intervals, because the test window is too small to justify them.

**Does not (yet):**
- Read from or write to the database. A pure converter, `to_prediction_rows`, produces rows
  matching the `price_predictions` columns. A training job is still needed.
- Handle market-to-market or commodity-to-commodity pooling.
- Account for arrivals, seasonality, or day-of-week beyond the target weekday feature.

**Test results (18 tests):** all passed in this environment, using a minimal pytest shim.
This was **not** a real pytest run. Re-run with `pytest backend/tests/test_forecasting.py`
before relying on it.

**Sample check on synthetic data (120 days, noisy around 3000):** random forest MAE 127,
persistence MAE 157, moving average MAE 135. The random forest was chosen. These are test
fixtures, not real prices.

**Thresholds to calibrate on real data:** `MIN_OBSERVATIONS = 40`, `MAX_LAG_SPAN_DAYS = 21`,
`MIN_SPLIT_SAMPLES = 10`, `TRAIN_FRACTION = 0.8`.

---

## 5. Decisions needed from you

1. **Farmer accounts:** phone OTP, Google login (reusing the AgriAI approach), or none for
   the first release?
2. **Voice chatbot:** is it in scope? If yes: which speech service, does it need Kannada
   speech, and may it call an external language model? It is not in the master specification.
3. **Launch states:** which states first? This determines data volume for the forecasting engine.
4. **Hosting:** VPS or managed platform? This affects Phase 9.

---

## 6. How to verify everything locally

```bash
# Backend
cd backend
pip install -r requirements.txt
pytest

# Frontend (on Windows or Linux, with a fresh node_modules)
cd frontend
npm install
npm test
npm run build
npx playwright install chromium
npm run test:e2e
```
