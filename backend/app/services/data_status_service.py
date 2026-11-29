from datetime import datetime, timezone
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.models.data_sync import DataSyncLog, RejectedRecord
from app.models.market_price import MarketPrice
from app.schemas.data_status import DataStatusResponse
from app.schemas.source import DataSourceInfo
from app.core.config import settings


def get_data_status(db: Session) -> DataStatusResponse:
    """
    Returns platform-wide data ingestion health and freshness statistics.
    Maintains strict separation between government observation dates and system retrieval timestamps.
    """
    now = datetime.now(timezone.utc)
    today = now.date()

    # Query last successful sync
    last_success_sync = (
        db.query(DataSyncLog)
        .filter(DataSyncLog.status == "success")
        .order_by(desc(DataSyncLog.start_time))
        .first()
    )

    last_sync_time = last_success_sync.end_time or last_success_sync.start_time if last_success_sync else None

    # Latest observation date in database
    latest_obs_date = db.query(func.max(MarketPrice.arrival_date)).scalar()

    # Total counts
    total_records = db.query(MarketPrice).count()
    total_rejected = db.query(RejectedRecord).count()

    # Determine data freshness based on observation date
    if latest_obs_date:
        days_lag = (today - latest_obs_date).days
        if days_lag <= 2:
            freshness = "fresh"
        elif days_lag <= 4:
            freshness = "delayed"
        else:
            freshness = "stale"
    else:
        freshness = "missing_data"

    # Source operational status
    recent_sync = db.query(DataSyncLog).order_by(desc(DataSyncLog.start_time)).first()
    if recent_sync and recent_sync.status == "failed":
        source_status = "error"
    elif freshness == "stale":
        source_status = "delayed"
    else:
        source_status = "operational"

    return DataStatusResponse(
        last_sync_timestamp=last_sync_time,
        latest_observation_date=latest_obs_date,
        source_status=source_status,
        total_records_ingested=total_records,
        total_records_rejected=total_rejected,
        data_freshness=freshness,
        retrieval_timestamp=now,
        active_sources=1,
    )


def get_sources_info() -> List[DataSourceInfo]:
    """
    Returns metadata regarding official government agricultural data sources.
    Transparently discloses that data is published periodically and not real-time.
    """
    return [
        DataSourceInfo(
            name="Agmarknet (Open Government Data Portal)",
            description=(
                "Daily mandi market prices and arrivals submitted by APMC market secretaries across India. "
                "Maintained by the Directorate of Marketing & Inspection (DMI)."
            ),
            publisher="Ministry of Agriculture and Farmers Welfare, Government of India",
            catalog_id=settings.DATA_API_RESOURCE_ID,
            endpoint_url=f"{settings.DATA_API_BASE_URL}/{settings.DATA_API_RESOURCE_ID}",
            update_cadence="Periodic daily updates following APMC evening auction reconciliation",
            is_real_time=False,
            disclaimer=(
                "Government mandi prices reflect reported auction closing values for recorded observation dates. "
                "Data is periodic and subject to local APMC publishing schedules. RAITHA MITRA AI does not "
                "fabricate real-time prices during market holidays or transmission delays."
            ),
        )
    ]
