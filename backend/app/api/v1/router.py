
from fastapi import APIRouter

from app.api.v1.endpoints import (
    health,
    states,
    districts,
    markets,
    commodities,
    prices,
    predictions,
    insights,
    data_status,
    sources,
    market,
    crops,
    historical_sync,
    sync_history,
    pipeline_dashboard,
)

api_router = APIRouter()

# Historical Data Collection Management
api_router.include_router(
    historical_sync.router,
    prefix="/historical-sync",
    tags=["Historical Data Collection"],
)

# Historical Data Sync History
api_router.include_router(
    sync_history.router,
    prefix="/historical-sync/history",
    tags=["Historical Data Collection"],
)

# Pipeline Dashboard
api_router.include_router(
    pipeline_dashboard.router,
    prefix="/pipeline/dashboard",
    tags=["Pipeline Dashboard"],
)

# Phase 3 Agricultural Intelligence Endpoints
api_router.include_router(health.router, prefix="/health", tags=["System Health"])
api_router.include_router(states.router, prefix="/states", tags=["States"])
api_router.include_router(districts.router, prefix="/districts", tags=["Districts"])
api_router.include_router(markets.router, prefix="/markets", tags=["APMC Markets"])
api_router.include_router(commodities.router, prefix="/commodities", tags=["Commodities"])
api_router.include_router(prices.router, prefix="/prices", tags=["Market Prices"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["Price Predictions"])
api_router.include_router(insights.router, prefix="/insights", tags=["Marketing Insights"])
api_router.include_router(data_status.router, prefix="/data-status", tags=["Data Freshness & Sync Health"])
api_router.include_router(sources.router, prefix="/sources", tags=["Data Sources"])

# Phase 1/2 Backward Compatibility Endpoints
api_router.include_router(market.router, prefix="/market", tags=["Mandi Feed Management"])
api_router.include_router(crops.router, prefix="/crops", tags=["Crop Information"])
