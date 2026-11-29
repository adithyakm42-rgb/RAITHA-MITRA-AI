from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.commodity import CommodityItem
from app.services.commodity_service import get_commodities

router = APIRouter()


@router.get("", response_model=APIResponse[List[CommodityItem]], summary="Get Available Commodities")
def list_commodities(
    category: Optional[str] = Query(None, description="Filter by category (e.g., Millet, Cash Crop, Pulse)"),
    state: Optional[str] = Query(None, description="Filter by state name"),
    db: Session = Depends(get_db)
):
    """
    Returns distinct agricultural commodities with market metrics and bilingual mappings.
    """
    commodities = get_commodities(db, category=category, state=state)
    meta = ResponseMeta(
        source="AGMARKNET",
        total_records=len(commodities),
    )
    return APIResponse(success=True, data=commodities, meta=meta)
