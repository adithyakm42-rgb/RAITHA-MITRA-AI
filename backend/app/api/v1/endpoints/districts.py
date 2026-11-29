from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.market import DistrictItem
from app.services.market_service import get_districts

router = APIRouter()


@router.get("", response_model=APIResponse[List[DistrictItem]], summary="Get Districts")
def list_districts(
    state: Optional[str] = Query(None, description="Filter districts by state name (e.g. Karnataka)"),
    db: Session = Depends(get_db)
):
    """
    Returns distinct districts with market and price record coverage.
    """
    districts = get_districts(db, state=state)
    meta = ResponseMeta(
        source="AGMARKNET",
        total_records=len(districts),
    )
    return APIResponse(success=True, data=districts, meta=meta)
