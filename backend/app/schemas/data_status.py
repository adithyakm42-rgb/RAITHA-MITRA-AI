from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class DataStatusResponse(BaseModel):
    last_sync_timestamp: Optional[datetime] = None
    latest_observation_date: Optional[date] = None
    source_status: str  # 'operational', 'delayed', 'error'
    total_records_ingested: int
    total_records_rejected: int
    data_freshness: str  # 'fresh', 'delayed', 'stale'
    retrieval_timestamp: datetime
    active_sources: int = 1
