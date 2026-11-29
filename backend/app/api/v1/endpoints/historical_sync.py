from fastapi import APIRouter, HTTPException
import logging

from app.pipelines.sync_historical_prices import run_historical_sync

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/run")
def trigger_historical_sync():
    """
    Manually trigger historical mandi price collection for Karnataka.
    """
    try:
        result = run_historical_sync(
            states=["Karnataka"],
            trigger_type="api",
            page_size=100,
            max_pages_per_state=10,
        )

        return {
            "message": "Historical data sync completed",
            "result": result,
        }

    except Exception as exc:
        logger.exception("Manual historical sync failed")
        raise HTTPException(
            status_code=500,
            detail="Historical data sync failed",
        ) from exc