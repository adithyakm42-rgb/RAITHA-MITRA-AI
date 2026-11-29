# RAITHA MITRA AI (ರೈತ ಮಿತ್ರ) 🌾

> **Karnataka & All-India Farmer Market Intelligence Platform**  
> *Phase 1 Foundation: Monorepo Architecture, Emerald Design System, Bilingual Localization, FastAPI, PostgreSQL/SQLAlchemy, and Docker Compose.*  
> *Phase 2 Data Engine: Government Agricultural Market Data Ingestion Pipeline (data.gov.in Agmarknet), Schema Migrations, Validation, Normalization, and APScheduler Worker.*

---

## 🏛️ Monorepo Architecture

```
RAITHA MITRA/
├── backend/
│   ├── alembic/                         # Database migration scripts & history
│   │   └── versions/                    # Schema versions (001 initial, 002 Phase 2 ingestion)
│   ├── app/
│   │   ├── api/v1/endpoints/            # API endpoints: health, market prices, sync logs, crops
│   │   ├── core/                        # Configuration (Pydantic Settings), database, exceptions
│   │   ├── integrations/                # Government API client (data_gov_client.py)
│   │   ├── models/                      # MarketPrice, DataSyncLog, RejectedRecord, Farmer, Crop
│   │   ├── pipelines/                   # Ingestion pipelines
│   │   │   ├── fetch_prices.py          # Multi-state pagination & debug logging
│   │   │   ├── validate_prices.py       # Strict price, range, and date validation
│   │   │   ├── normalize_prices.py      # State, district, market aliases, units, hashes
│   │   │   └── sync_prices.py           # 10-step synchronization service
│   │   ├── schemas/                     # Pydantic validation & computed freshness schemas
│   │   └── workers/
│   │       └── scheduler.py             # APScheduler background sync worker with process lock
│   ├── tests/                           # 35 comprehensive automated tests
│   │   └── fixtures/                    # Verified authentic data.gov.in JSON fixtures
│   ├── requirements.txt                 # Backend dependencies
│   └── Dockerfile
├── frontend/                            # React + Vite + TypeScript + Tailwind
├── docker-compose.yml                   # PostgreSQL 16 + FastAPI + React
├── DATA_SOURCE_VALIDATION.md            # Data source verification gate report
├── PHASE_2_IMPLEMENTATION.md            # Phase 2 engineering and verification report
├── .env.example                         # Environment configuration template
└── README.md                            # Operational guide
```

---

## 🚀 How to Run Locally on Windows (PowerShell)

### Prerequisites
- Python 3.11+
- Node.js 20+

---

### Step 1: Database Setup & Migrations

```powershell
cd "c:\Users\ADITYA\OneDrive\Desktop\RAITHA MITRA\backend"

# Apply all Alembic migrations (including Phase 2 ingestion tables)
python -m alembic upgrade head
```

---

### Step 2: Run Tests

```powershell
# Run backend pytest suite (35 tests verifying client, validation, normalization, sync, scheduler)
python -m pytest tests/ -v

# Run frontend vitest suite
cd "c:\Users\ADITYA\OneDrive\Desktop\RAITHA MITRA\frontend"
npm test
```

---

### Step 3: Run the Services

Open separate Windows PowerShell windows:

#### Window 1: Backend API Server
```powershell
cd "c:\Users\ADITYA\OneDrive\Desktop\RAITHA MITRA\backend"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- Swagger Docs: http://127.0.0.1:8000/docs
- Health Status: http://127.0.0.1:8000/health
- Market Prices: http://127.0.0.1:8000/api/v1/market
- Sync Logs: http://127.0.0.1:8000/api/v1/market/sync-logs

#### Window 2: Background Data Ingestion Scheduler
```powershell
cd "c:\Users\ADITYA\OneDrive\Desktop\RAITHA MITRA\backend"

# Start the automatic scheduler worker (runs every 360 min by default, with single-instance lock)
python -m app.workers.scheduler

# To trigger an immediate synchronization on startup before waiting:
python -m app.workers.scheduler --now
```

#### Window 3: Frontend Farmer Dashboard
```powershell
cd "c:\Users\ADITYA\OneDrive\Desktop\RAITHA MITRA\frontend"
npm run dev
```
- Farmer Dashboard: http://localhost:5173
