from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.data_status import DataStatusResponse
from app.services.data_status_service import get_data_status

router = APIRouter()


@router.get("", response_model=APIResponse[DataStatusResponse], summary="Data Freshness & Sync Health Status")
def data_status(db: Session = Depends(get_db)):
    """
    Returns platform-wide data synchronization status and data freshness.
    Clearly distinguishes government observation date from system retrieval timestamp.
    """
    status_data = get_data_status(db)
    meta = ResponseMeta(
        source="AGMARKNET",
        data_as_of=status_data.latest_observation_date,
        retrieved_at=status_data.retrieval_timestamp
    )
    return APIResponse(success=True, data=status_data, meta=meta)
