# PHASE 2: GOVERNMENT AGRICULTURAL MARKET DATA INGESTION PIPELINE
## RAITHA MITRA AI – Technical Implementation Report

---

## 1. Executive Summary & Data Verification Gate Status

In Phase 2, we engineered the **Government Agricultural Market Data Ingestion Pipeline** for **RAITHA MITRA AI**.

### Gatekeeper Verification Summary
1. **Target Official Resource:** `https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070`
   - *Catalog:* Current Daily Price of Various Commodities from Various Markets (Mandi)
   - *Authority:* Directorate of Marketing & Inspection (DMI), Ministry of Agriculture & Farmers Welfare
2. **Verification Gate Finding:**
   - As documented in `DATA_SOURCE_VALIDATION.md`, public unauthenticated requests to `data.gov.in` time out or return HTTP 403 Forbidden because data.gov.in requires registered API keys.
   - **Zero Fake Live Integration Rule:** No fabricated prices or fake live queries are performed.
   - **Production Readiness:** The pipeline architecture conforms to the exact response schema, rate-limit headers (`X-RateLimit-Limit`, `X-RateLimit-Remaining`), and query filters (`filters[state]`, `filters[district]`, `filters[commodity]`).
   - Automated testing is completely isolated via structured JSON fixtures (`sample_data_gov_response.json` and `sample_invalid_prices.json`).

---

## 2. Architecture & Pipeline Sequence

```
                               ┌────────────────────────────────┐
                               │  data.gov.in API (Agmarknet)   │
                               └───────────────┬────────────────┘
                                               │
                                               ▼
                              ┌──────────────────────────────────┐
                              │    DataGovClient (Integrations)  │
                              │  - Auth masking & headers        │
                              │  - Exponential backoff retry     │
                              │  - HTTP 401/403/404/429/5xx      │
                              └────────────────┬─────────────────┘
                                               │
                                               ▼
                              ┌──────────────────────────────────┐
                              │  fetch_prices.py (Data Fetching) │
                              │  - Multi-state pagination        │
                              │  - Partial failure handling      │
                              │  - Sanitized raw debug logging   │
                              └────────────────┬─────────────────┘
                                               │
                                               ▼
                              ┌──────────────────────────────────┐
                              │ validate_prices.py (Validation)  │
                              │  - Price positivity & range      │
                              │  - min <= modal <= max           │
                              │  - Date parsing & required fields│
                              └───────┬──────────────────┬───────┘
                                      │                  │
                           Valid      │                  │ Invalid
                                      ▼                  ▼
                    ┌────────────────────────┐  ┌────────────────────────┐
                    │  normalize_prices.py   │  │   rejected_records     │
                    │  - State/District maps │  │  (Table in PostgreSQL) │
                    │  - APMC market aliases │  │  - Raw record intact   │
                    │  - Commodity & variety │  │  - Rejection diagnosis │
                    │  - Unit conversion     │  └────────────────────────┘
                    │  - SHA-256 record hash │
                    └───────────┬────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │      market_prices     │
                    │  (Table in PostgreSQL) │
                    │  - Idempotent upsert   │
                    │  - Duplicate skip      │
                    │  - Traceability source │
                    │  - Freshness tracking  │
                    └───────────┬────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │     data_sync_logs     │
                    │  (Table in PostgreSQL) │
                    │  - Status & metrics    │
                    │  - Auditable history   │
                    └────────────────────────┘
```

---

## 3. Database Models & Schema Specification

1. **`market_prices`**:
   - `id`: Integer primary key
   - `state`, `district`, `market`, `commodity`, `variety`: Standardized names
   - `arrival_date`: Government observation date (`date`)
   - `min_price`, `max_price`, `modal_price`: In ₹/Quintal
   - `price_unit`: Standardized unit (`Rs/Quintal`)
   - `source_state`, `source_district`, `source_market`, `source_commodity`, `source_variety`: Original raw strings for 100% auditability
   - `record_hash`: Deterministic SHA-256 hash preventing duplicate rows
   - `retrieval_timestamp`: Timestamp when RAITHA MITRA AI retrieved the data
   - `freshness_status`: Dynamic status (`fresh`, `delayed`, `stale`) based on `arrival_date` vs current date

2. **`data_sync_logs`**:
   - `sync_id`: UUID tracking each ingestion job
   - `start_time`, `end_time`: Execution window
   - `status`: `running`, `success`, `partial`, `failed`
   - `records_fetched`, `records_inserted`, `records_updated`, `records_rejected`, `records_skipped`
   - `states_targeted`: Target state list (e.g. `Karnataka,Maharashtra`)
   - `trigger_type`: `manual`, `scheduler`, or `api`
   - `error_details`: Error traceback or failure details

3. **`rejected_records`**:
   - `sync_log_id`: Foreign key linked to `data_sync_logs`
   - `raw_record`: Untouched raw source JSON string
   - `rejection_reason`: Root cause (e.g., `negative_or_zero_price`, `min_price_exceeds_max_price`, `modal_price_out_of_range`, `unparseable_date_format`, `missing_required_field_*`)
   - `rejection_field`: Specific problematic column
   - `rejection_timestamp`: Timestamp of rejection

---

## 4. Automatic Scheduler Worker (`APScheduler`)

- Worker module: `backend/app/workers/scheduler.py`
- Controlled single-process execution enforced by `scheduler.lock` to prevent duplicate concurrent instances.
- Configurable interval: `DATA_SYNC_INTERVAL_MINUTES` (defaults to 360 min / 6 hours).
- Overlap prevention: `max_instances=1`, `coalesce=True`, `misfire_grace_time=300`.
- Graceful shutdown upon `SIGINT` / `SIGTERM` signals.

---

## 5. Verification Test Suite Results

All **35 backend tests** and **6 frontend tests** passed:
- `tests/test_data_gov_client.py`: 8 tests passed (Auth failure, 404, 429, timeouts, retry backoff, secret masking, JSON validation)
- `tests/test_validate_prices.py`: 5 tests passed (Positivity, min<=max, modal bounds, date formats, missing fields)
- `tests/test_normalize_prices.py`: 7 tests passed (State/district maps, APMC aliases, commodity standardization, variety rule, unit conversions, record hash)
- `tests/test_sync_prices.py`: 5 tests passed (Full lifecycle, duplicate prevention, price revision updates, rejected records persistence, partial state failure)
- `tests/test_scheduler.py`: 1 test passed (Process locking & duplicate prevention)
- `tests/test_api.py`: 3 tests passed (Crop catalog, Phase 2 government market prices, legacy mock isolation)
- `tests/test_database.py`: 3 tests passed (Farmer, Crop, MarketPriceRecord)
- `tests/test_health.py`: 4 tests passed (Health, readiness, liveness probes)
