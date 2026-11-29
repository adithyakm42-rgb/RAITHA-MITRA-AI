from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.insight import MarketInsightsResponse
from app.services.insight_service import generate_market_insights

router = APIRouter()


@router.get("", response_model=APIResponse[MarketInsightsResponse], summary="Actionable Market Intelligence Insights")
def market_insights(
    commodity: str = Query(..., description="Commodity name (e.g. Ragi, Onion)"),
    market: str = Query(..., description="APMC Market name (e.g. Mandya, Lasalgaon)"),
    db: Session = Depends(get_db)
):
    """
    Generates actionable insights from verified historical prices.
    Includes supporting observation dates, price diffs, and alternate market advantages.
    Does not provide guaranteed financial advice.
    """
    insights_data = generate_market_insights(db, commodity=commodity, market=market)
    meta = ResponseMeta(
        source="AGMARKNET_INTELLIGENCE",
        total_records=len(insights_data.insights)
    )
    return APIResponse(success=True, data=insights_data, meta=meta)
