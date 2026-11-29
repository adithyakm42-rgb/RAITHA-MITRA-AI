# PHASE 3: FASTAPI REST API DEVELOPMENT
## RAITHA MITRA AI – API Implementation & Architecture Report

---

## 1. Executive Summary

Phase 3 implements the production-grade **FastAPI REST API** for **RAITHA MITRA AI**, surfacing verified agricultural market data, historical trends, cross-market comparisons, pre-computed forecasts, actionable market insights, and data freshness metrics exclusively from PostgreSQL/SQLAlchemy without making live calls to external government APIs during user-facing requests.

All **52 backend automated tests** and **6 frontend tests** pass.

---

## 2. Implemented REST API Endpoints (`/api/v1`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | System health, database connection check, uptime, and service status |
| `GET` | `/api/v1/states` | Distinct Indian states with market and record counts |
| `GET` | `/api/v1/districts` | Distinct districts filtered by optional `state` |
| `GET` | `/api/v1/markets` | Distinct APMC markets filtered by `state` / `district` |
| `GET` | `/api/v1/commodities` | Available commodities with category & Kannada bilingual mapping |
| `GET` | `/api/v1/prices/today` | Latest actual available market observations (never assumes today = latest date) |
| `GET` | `/api/v1/prices/history` | Chronological historical prices preserving missing auction days |
| `GET` | `/api/v1/prices/compare` | Cross-market comparison with explicit observation dates and sorting |
| `GET` | `/api/v1/predictions/three-day` | Retrieves stored 3-day model predictions (`insufficient_data` if none) |
| `GET` | `/api/v1/insights` | Actionable market insights backed by actual supporting dates and prices |
| `GET` | `/api/v1/data-status` | Synchronization health, latest observation date, and freshness classification |
| `GET` | `/api/v1/sources` | Official Agmarknet / Open Government Data source metadata & disclaimers |

---

## 3. Consistent JSON Response Format

All Phase 3 endpoints return a standardized `APIResponse` envelope:

```json
{
  "success": true,
  "data": [
    {
      "state": "Karnataka",
      "district": "Mandya",
      "market": "Mandya",
      "commodity": "Ragi (Finger Millet)",
      "variety": "Local",
      "arrival_date": "2026-11-28",
      "min_price": 3400.0,
      "max_price": 3850.0,
      "modal_price": 3650.0,
      "price_unit": "Rs/Quintal",
      "source": "AGMARKNET",
      "retrieval_timestamp": "2026-11-28T10:30:00Z",
      "freshness_status": "fresh"
    }
  ],
  "meta": {
    "source": "AGMARKNET",
    "data_as_of": "2026-11-28",
    "retrieved_at": "2026-11-28T10:30:00Z",
    "page": 1,
    "page_size": 20,
    "total_records": 1,
    "total_pages": 1
  },
  "error": null
}
```

---

## 4. Database Query & Integrity Design

1. **Today's Prices (`/prices/today`):**
   - Executes `MAX(arrival_date)` over the filtered `market_prices` query rather than filtering by `CURRENT_DATE`. This guarantees farmers always see the latest verified auction observation even on market holidays or when government publication is delayed.
2. **Historical Prices (`/prices/history`):**
   - Queries `market_prices` ordered by `arrival_date DESC` and reconstructs a chronological timeline. Calendar gaps (e.g., Sundays/holidays) are explicitly returned with `status: "missing_day"` and `modal_price: null`—never fabricated.
3. **Cross-Market Comparison (`/prices/compare`):**
   - Uses a SQLAlchemy subquery (`GROUP BY market` with `MAX(arrival_date)`) joined back to `market_prices` so each market is represented by its latest observation, with its exact `observation_date` explicitly exposed.
4. **Predictions (`/predictions/three-day`):**
   - Queries the `price_predictions` table (`Alembic migration 74ece3cd1739`). Never computes fake predictions on-the-fly; returns `status: "insufficient_data"` if no pre-computed active batch exists.
5. **Insights (`/insights`):**
   - Computes multi-day price deltas, average price comparisons, outdated data warnings, and alternative APMC market advantages with exact supporting numbers and dates, accompanied by a non-advisory disclaimer.

---

## 5. Exact PowerShell Commands to Run Locally on Windows

```powershell
# 1. Navigate to backend and apply all Alembic migrations
cd "c:\Users\ADITYA\OneDrive\Desktop\RAITHA MITRA\backend"
python -m alembic upgrade head

# 2. Run all 52 backend tests
python -m pytest tests/ -v

# 3. Start the FastAPI server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- **Swagger UI Documentation:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc Documentation:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
