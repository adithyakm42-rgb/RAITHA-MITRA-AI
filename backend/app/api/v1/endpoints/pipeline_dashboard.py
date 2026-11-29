from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.core.database import get_db
from app.models.data_sync import DataSyncLog
from app.models.historical_market_price import HistoricalMarketPrice

router = APIRouter()


@router.get("", summary="Pipeline Dashboard Overview")
def get_pipeline_dashboard(db: Session = Depends(get_db)):

    # Total historical records
    total_records = db.query(HistoricalMarketPrice).count()

    # Historical date range
    oldest_date = db.query(
        func.min(HistoricalMarketPrice.observation_date)
    ).scalar()

    newest_date = db.query(
        func.max(HistoricalMarketPrice.observation_date)
    ).scalar()

    # Unique states
    total_states = db.query(
        func.count(func.distinct(HistoricalMarketPrice.state))
    ).scalar()

    # Unique districts
    total_districts = db.query(
        func.count(func.distinct(HistoricalMarketPrice.district))
    ).scalar()

    # Unique markets
    total_markets = db.query(
        func.count(func.distinct(HistoricalMarketPrice.market))
    ).scalar()

    # Unique commodities
    total_commodities = db.query(
        func.count(func.distinct(HistoricalMarketPrice.commodity))
    ).scalar()

    # State-wise record distribution
    state_statistics = (
        db.query(
            HistoricalMarketPrice.state,
            func.count(HistoricalMarketPrice.id).label("records"),
        )
        .group_by(HistoricalMarketPrice.state)
        .order_by(desc("records"))
        .all()
    )

    state_data = [
        {
            "state": state,
            "records": records,
        }
        for state, records in state_statistics
    ]

    # Total sync executions
    total_syncs = db.query(DataSyncLog).count()

    # Sync status counts
    successful_syncs = (
        db.query(DataSyncLog)
        .filter(DataSyncLog.status == "success")
        .count()
    )

    failed_syncs = (
        db.query(DataSyncLog)
        .filter(DataSyncLog.status == "failed")
        .count()
    )

    partial_syncs = (
        db.query(DataSyncLog)
        .filter(DataSyncLog.status == "partial")
        .count()
    )

    running_syncs = (
        db.query(DataSyncLog)
        .filter(DataSyncLog.status == "running")
        .count()
    )

    # Latest sync execution
    latest_sync = (
        db.query(DataSyncLog)
        .order_by(desc(DataSyncLog.start_time))
        .first()
    )

    latest_sync_data = None

    if latest_sync:
        latest_sync_data = {
            "sync_id": latest_sync.sync_id,
            "status": latest_sync.status,
            "trigger_type": latest_sync.trigger_type,
            "start_time": latest_sync.start_time,
            "end_time": latest_sync.end_time,
            "records_fetched": latest_sync.records_fetched,
            "records_inserted": latest_sync.records_inserted,
            "records_updated": latest_sync.records_updated,
            "records_rejected": latest_sync.records_rejected,
            "records_skipped": latest_sync.records_skipped,
            "states_targeted": latest_sync.states_targeted,
            "error_details": latest_sync.error_details,
        }

    # Pipeline health
    if failed_syncs > 0 and successful_syncs == 0:
        pipeline_status = "error"
    elif running_syncs > 0:
        pipeline_status = "running"
    else:
        pipeline_status = "operational"

    return {
        "success": True,
        "pipeline_status": pipeline_status,

        # Dataset statistics
        "dataset_statistics": {
            "total_historical_records": total_records,
            "oldest_observation_date": oldest_date,
            "newest_observation_date": newest_date,
            "total_states": total_states,
            "total_districts": total_districts,
            "total_markets": total_markets,
            "total_commodities": total_commodities,
        },

        # State-wise data distribution
        "state_statistics": state_data,

        # Sync monitoring
        "sync_statistics": {
            "total_sync_runs": total_syncs,
            "successful_syncs": successful_syncs,
            "failed_syncs": failed_syncs,
            "partial_syncs": partial_syncs,
            "running_syncs": running_syncs,
        },

        # Latest execution
        "latest_sync": latest_sync_data,
    }