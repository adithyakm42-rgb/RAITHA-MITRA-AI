from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.models.data_sync import DataSyncLog

router = APIRouter()


@router.get("", summary="Historical Data Sync History")
def get_sync_history(
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100),
):
    """
    Returns the most recent historical data collection executions.
    """
    logs = (
        db.query(DataSyncLog)
        .order_by(desc(DataSyncLog.start_time))
        .limit(limit)
        .all()
    )

    return {
        "success": True,
        "total": len(logs),
        "history": [
            {
                "sync_id": log.sync_id,
                "status": log.status,
                "trigger_type": log.trigger_type,
                "start_time": log.start_time,
                "end_time": log.end_time,
                "records_fetched": log.records_fetched,
                "records_inserted": log.records_inserted,
                "records_updated": log.records_updated,
                "records_rejected": log.records_rejected,
                "records_skipped": log.records_skipped,
                "states_targeted": log.states_targeted,
                "error_details": log.error_details,
            }
            for log in logs
        ],
    }