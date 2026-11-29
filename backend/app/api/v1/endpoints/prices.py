from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.price import (
    TodayPriceItem,
    HistoricalPriceResponse,
    MarketComparisonItem,
)
from app.services.price_service import (
    get_today_prices,
    get_price_history,
    compare_market_prices,
)

router = APIRouter()


@router.get("/today", response_model=APIResponse[List[TodayPriceItem]], summary="Today's Latest Mandi Prices")
def today_prices(
    state: Optional[str] = Query(None, description="Filter by State (e.g. Karnataka, Maharashtra)"),
    district: Optional[str] = Query(None, description="Filter by District (e.g. Mandya, Pune)"),
    market: Optional[str] = Query(None, description="Filter by APMC Market name"),
    commodity: Optional[str] = Query(None, description="Filter by Commodity (e.g. Ragi, Onion)"),
    variety: Optional[str] = Query(None, description="Filter by Variety (e.g. Local, Hybrid)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
    db: Session = Depends(get_db)
):
    """
    Retrieves the latest available actual government market observation.
    Never assumes today's calendar date equals the latest market observation date.
    Never returns an undated price.
    """
    items, meta = get_today_prices(
        db=db,
        state=state,
        district=district,
        market=market,
        commodity=commodity,
        variety=variety,
        page=page,
        page_size=page_size
    )
    return APIResponse(success=True, data=items, meta=meta)


@router.get("/history", response_model=APIResponse[HistoricalPriceResponse], summary="Historical Mandi Prices")
def price_history(
    commodity: str = Query(..., description="Commodity name (e.g. Ragi, Onion)"),
    market: str = Query(..., description="APMC Market name (e.g. Mandya, Lasalgaon)"),
    days: int = Query(3, ge=1, le=90, description="Observation days requested (default 3)"),
    db: Session = Depends(get_db)
):
    """
    Retrieves actual historical records in chronological order.
    Preserves missing days without fabricating missing prices.
    Returns status='insufficient_history' if fewer than 2 observations exist.
    """
    history_resp = get_price_history(
        db=db,
        commodity=commodity,
        market=market,
        days=days
    )
    meta = ResponseMeta(
        source="AGMARKNET",
        total_records=history_resp.records_found
    )
    return APIResponse(success=True, data=history_resp, meta=meta)


@router.get("/compare", response_model=APIResponse[List[MarketComparisonItem]], summary="Cross-Market Price Comparison")
def compare_prices(
    commodity: str = Query(..., description="Commodity to compare across markets (e.g. Ragi, Onion)"),
    state: Optional[str] = Query(None, description="Filter markets by state"),
    district: Optional[str] = Query(None, description="Filter markets by district"),
    variety: Optional[str] = Query(None, description="Filter by compatible variety"),
    sort_by: str = Query("modal_price", description="Sort by 'modal_price', 'min_price', 'max_price', or 'market'"),
    order: str = Query("desc", description="Sort order 'asc' or 'desc'"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Compares the same commodity across markets.
    Clearly identifies individual observation dates for every compared mandi.
    """
    # Coerce FastAPI Query(...) objects when called directly as Python functions in unit tests
    state_val = state if isinstance(state, str) else None
    district_val = district if isinstance(district, str) else None
    variety_val = variety if isinstance(variety, str) else None
    sort_by_val = sort_by if isinstance(sort_by, str) else "modal_price"
    order_val = order if isinstance(order, str) else "desc"
    page_val = page if isinstance(page, int) else 1
    page_size_val = page_size if isinstance(page_size, int) else 20

    if sort_by_val not in ("modal_price", "min_price", "max_price", "market"):
        sort_by_val = "modal_price"
    if order_val.lower() not in ("asc", "desc"):
        order_val = "desc"

    items, meta = compare_market_prices(
        db=db,
        commodity=commodity,
        state=state_val,
        district=district_val,
        variety=variety_val,
        sort_by=sort_by_val,
        order=order_val,
        page=page_val,
        page_size=page_size_val
    )
    return APIResponse(success=True, data=items, meta=meta)
