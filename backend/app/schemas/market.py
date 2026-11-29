from datetime import date, datetime, timezone
from typing import Optional
from pydantic import BaseModel, ConfigDict, computed_field


class StateItem(BaseModel):
    name: str
    record_count: int
    market_count: int


class DistrictItem(BaseModel):
    state: str
    name: str
    record_count: int
    market_count: int


class MarketItem(BaseModel):
    name: str
    district: str
    state: str
    record_count: int
    latest_observation_date: Optional[str] = None


class MarketPriceBase(BaseModel):
    state: str
    district: str
    market: str
    commodity: str
    variety: str = "Normal"
    arrival_date: date  # Government observation date
    min_price: float
    max_price: float
    modal_price: float
    price_unit: str = "Rs/Quintal"
    source_state: Optional[str] = None
    source_district: Optional[str] = None
    source_market: Optional[str] = None
    source_commodity: Optional[str] = None
    source_variety: Optional[str] = None
    is_verified: bool = True
    is_mock: bool = False


class MarketPriceCreate(MarketPriceBase):
    pass


class MarketPriceResponse(MarketPriceBase):
    id: int
    record_hash: str
    retrieval_timestamp: datetime  # System retrieval timestamp

    @computed_field
    def freshness_status(self) -> str:
        """
        Distinguishes data freshness based on the government observation date:
        - 'fresh': within the last 24-48 hours
        - 'delayed': 2 to 4 days old
        - 'stale': older than 4 days
        """
        today = datetime.now(timezone.utc).date()
        days_old = (today - self.arrival_date).days
        if days_old <= 2:
            return "fresh"
        elif days_old <= 4:
            return "delayed"
        return "stale"

    model_config = ConfigDict(from_attributes=True)


class LegacyMarketPriceResponse(BaseModel):
    id: int
    commodity_name_en: str
    commodity_name_kn: str
    market_center: str
    district: str
    min_price: float
    max_price: float
    modal_price: float
    price_date: date
    source: str = "Agmarknet / Karnataka APMC"
    is_verified: bool = True
    is_mock: bool = False

    model_config = ConfigDict(from_attributes=True)


class SyncLogResponse(BaseModel):
    id: int
    sync_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str
    records_fetched: int
    records_inserted: int
    records_updated: int
    records_rejected: int
    records_skipped: int
    states_targeted: Optional[str] = None
    trigger_type: str
    error_details: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
