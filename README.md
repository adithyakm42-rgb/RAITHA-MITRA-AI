[![Backend Tests](https://github.com/adithyakm42-rgb/RAITHA-MITRA-AI/actions/workflows/backend-tests.yml/badge.svg)](https://github.com/adithyakm42-rgb/RAITHA-MITRA-AI/actions/workflows/backend-tests.yml)


# 🌾 RAITHA MITRA AI

### AI-Powered Agricultural Market Intelligence & Price Analytics Platform

RAITHA MITRA AI is an agricultural market intelligence platform designed to help users explore historical mandi prices, understand market trends, and build data-driven insights into agricultural commodity markets.

The platform uses historical market price data and a data pipeline to organize, validate, store, and analyze agricultural market information.

## 🚀 Project Features

- **Historical Market Data:** Access and manage millions of historical agricultural market price records.
- **Data Pipeline:** Data ingestion, validation, normalization, and duplicate detection.
- **Market Coverage:** Karnataka market data covering districts, markets, and commodities.
- **Pipeline Dashboard:** Monitor dataset statistics and data synchronization activities.
- **Synchronization Logging:** Track manual and scheduled data synchronization.
- **REST API:** Backend API built using FastAPI.
- **Scheduled Sync:** Automated data synchronization using APScheduler.
- **Database Storage:** Structured storage using SQLAlchemy and SQLite.
- **AI/Data Science Foundation:** Historical datasets prepared for future analytics and forecasting applications.

## 📊 Dataset Overview

| Metric | Value |
|---|---:|
| Historical Records | 3,369,761 |
| State | Karnataka |
| Districts | 28 |
| Markets | 320 |
| Commodities | 209 |
| Data Start Date | 10 January 2001 |
| Latest Data Date | 29 November 2026 |

## 🏗️ Architecture

```text
Agricultural Data Source
        |
        v
Data Ingestion Pipeline
        |
        v
Data Validation & Normalization
        |
        v
Duplicate Detection
        |
        v
Database Storage
        |
        v
FastAPI Backend
        |
        v
Frontend Dashboard
        |
        v
Market Intelligence & Analytics
```

## 🛠️ Tech Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- APScheduler

### Frontend
- React
- Vite
- TypeScript

### Data Engineering
- Historical Data Processing
- Data Validation
- Data Normalization
- Duplicate Detection
- Scheduled Data Synchronization

### Development Tools
- Git
- GitHub
- VS Code

## 📡 API Endpoints

| Endpoint | Purpose |
|---|---|
| `/health` | Backend health check |
| `/api/v1/pipeline/dashboard` | Pipeline and historical dataset statistics |
| `/api/v1/historical-sync/run` | Trigger historical synchronization |
| `/api/v1/historical-sync/history` | View synchronization history |

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/adithyakm42-rgb/RAITHA-MITRA-AI.git
cd RAITHA-MITRA-AI
```

### 2. Setup Backend

```bash
cd backend
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Run the Backend

```bash
python -m uvicorn app.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

API Documentation:

`http://127.0.0.1:8000/docs`

## 🧪 Run Backend Tests

From the backend directory:

```powershell
$env:PYTHONPATH="."
python -m pytest -q
```

## 📈 Data Pipeline Monitoring

The pipeline dashboard provides:

- Total historical record count
- Date range of historical data
- State, district, market, and commodity coverage
- Synchronization history
- Successful, failed, and partial synchronization statistics
- Latest synchronization information

## 🔄 Data Synchronization

The project supports:

- Manual synchronization
- Scheduled synchronization
- Data validation
- Duplicate detection
- Sync logging and monitoring

## 🎯 Project Goals

- Improve accessibility to agricultural market price information.
- Organize historical mandi price data for analytics.
- Build a foundation for agricultural market intelligence.
- Enable future AI-based price prediction and decision-support features.

## 👨‍💻 Developer

**Adithya K M**

Engineering Student | Data Science | AI & Machine Learning

GitHub: https://github.com/adithyakm42-rgb

---

⭐ If you find this project interesting, consider exploring the repository.
