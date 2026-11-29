from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.market import MarketItem
from app.services.market_service import get_markets

router = APIRouter()


@router.get("", response_model=APIResponse[List[MarketItem]], summary="Get APMC Markets")
def list_markets(
    state: Optional[str] = Query(None, description="Filter by state name"),
    district: Optional[str] = Query(None, description="Filter by district name"),
    db: Session = Depends(get_db)
):
    """
    Returns distinct APMC Mandi markets available in the database.
    """
    markets = get_markets(db, state=state, district=district)
    meta = ResponseMeta(
        source="AGMARKNET",
        total_records=len(markets),
    )
    return APIResponse(success=True, data=markets, meta=meta)
