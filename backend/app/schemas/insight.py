from datetime import datetime
from typing import Any, Dict, List
from pydantic import BaseModel


class InsightItem(BaseModel):
    type: str  # e.g., 'price_trend_increase', 'price_trend_decrease', 'better_alternate_market', 'below_recent_average', 'outdated_data', 'insufficient_data'
    title: str
    description: str
    severity: str  # 'info', 'positive', 'warning', 'urgent'
    supporting_data: Dict[str, Any]


class MarketInsightsResponse(BaseModel):
    commodity: str
    market: str
    generated_at: datetime
    insights: List[InsightItem]
    disclaimer: str = "Market intelligence indicators are for informational reference only and do not constitute guaranteed financial or selling advice."
