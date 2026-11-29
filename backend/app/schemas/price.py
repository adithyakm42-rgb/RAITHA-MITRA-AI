from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class TodayPriceItem(BaseModel):
    state: str
    district: str
    market: str
    commodity: str
    variety: str
    arrival_date: date  # Government observation date
    min_price: float
    max_price: float
    modal_price: float
    price_unit: str = "Rs/Quintal"
    source: str = "AGMARKNET"
    retrieval_timestamp: datetime
    freshness_status: str  # 'fresh', 'delayed', 'stale'

    model_config = ConfigDict(from_attributes=True)


class HistoricalPricePoint(BaseModel):
    observation_date: date
    modal_price: Optional[float] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    status: str = "recorded"  # 'recorded' or 'missing_day'


class HistoricalPriceResponse(BaseModel):
    commodity: str
    market: str
    days_requested: int
    records_found: int
    status: str  # 'complete' or 'insufficient_history'
    history: List[HistoricalPricePoint]


class MarketComparisonItem(BaseModel):
    market: str
    district: str
    state: str
    commodity: str
    variety: str
    min_price: float
    max_price: float
    modal_price: float
    observation_date: date  # Explicit observation date
    price_unit: str = "Rs/Quintal"
    freshness_status: str

    model_config = ConfigDict(from_attributes=True)
