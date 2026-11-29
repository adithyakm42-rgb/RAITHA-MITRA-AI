import math
from datetime import date, datetime, timedelta, timezone
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc

from app.models.market_price import MarketPrice
from app.schemas.price import (
    TodayPriceItem,
    HistoricalPricePoint,
    HistoricalPriceResponse,
    MarketComparisonItem,
)
from app.schemas.common import ResponseMeta


def get_today_prices(
    db: Session,
    state: Optional[str] = None,
    district: Optional[str] = None,
    market: Optional[str] = None,
    commodity: Optional[str] = None,
    variety: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
) -> Tuple[List[TodayPriceItem], ResponseMeta]:
    """
    Retrieves the latest available actual government observations.
    Does NOT assume today's calendar date equals the latest market observation date.
    Never returns an undated price.
    """
    base_query = db.query(MarketPrice)

    if state:
        base_query = base_query.filter(MarketPrice.state.ilike(f"%{state.strip()}%"))
    if district:
        base_query = base_query.filter(MarketPrice.district.ilike(f"%{district.strip()}%"))
    if market:
        base_query = base_query.filter(MarketPrice.market.ilike(f"%{market.strip()}%"))
    if commodity:
        base_query = base_query.filter(MarketPrice.commodity.ilike(f"%{commodity.strip()}%"))
    if variety:
        base_query = base_query.filter(MarketPrice.variety.ilike(f"%{variety.strip()}%"))

    # Determine the latest actual observation date available in the filtered dataset
    latest_date = base_query.with_entities(func.max(MarketPrice.arrival_date)).scalar()

    if not latest_date:
        meta = ResponseMeta(
            source="AGMARKNET",
            data_as_of=None,
            retrieved_at=datetime.now(timezone.utc),
            page=page,
            page_size=page_size,
            total_records=0,
            total_pages=0,
        )
        return [], meta

    # Fetch records for that latest available observation date
    date_query = base_query.filter(MarketPrice.arrival_date == latest_date)
    total_records = date_query.count()
    total_pages = math.ceil(total_records / page_size) if total_records > 0 else 0

    offset = (page - 1) * page_size
    records = date_query.order_by(MarketPrice.market.asc()).offset(offset).limit(page_size).all()

    items = [
        TodayPriceItem(
            state=r.state,
            district=r.district,
            market=r.market,
            commodity=r.commodity,
            variety=r.variety,
            arrival_date=r.arrival_date,
            min_price=r.min_price,
            max_price=r.max_price,
            modal_price=r.modal_price,
            price_unit=r.price_unit,
            source="AGMARKNET",
            retrieval_timestamp=r.retrieval_timestamp,
            freshness_status=r.freshness_status,
        )
        for r in records
    ]

    latest_retrieval = max((r.retrieval_timestamp for r in records), default=datetime.now(timezone.utc))

    meta = ResponseMeta(
        source="AGMARKNET",
        data_as_of=latest_date,
        retrieved_at=latest_retrieval,
        page=page,
        page_size=page_size,
        total_records=total_records,
        total_pages=total_pages,
    )
    return items, meta


def get_price_history(
    db: Session,
    commodity: str,
    market: str,
    days: int = 3,
) -> HistoricalPriceResponse:
    """
    Retrieves actual historical observations in chronological order.
    Preserves missing days without fabricating missing prices.
    Returns an insufficient_history status when records are sparse.
    """
    # Fetch actual records sorted by arrival_date desc
    records = (
        db.query(MarketPrice)
        .filter(
            MarketPrice.commodity.ilike(f"%{commodity.strip()}%"),
            MarketPrice.market.ilike(f"%{market.strip()}%"),
        )
        .order_by(desc(MarketPrice.arrival_date))
        .limit(days * 2)  # Buffer to allow for market holidays/weekends
        .all()
    )

    if not records or len(records) < 2:
        history_points = [
            HistoricalPricePoint(
                observation_date=r.arrival_date,
                modal_price=r.modal_price,
                min_price=r.min_price,
                max_price=r.max_price,
                status="recorded",
            )
            for r in reversed(records)
        ]
        return HistoricalPriceResponse(
            commodity=commodity,
            market=market,
            days_requested=days,
            records_found=len(records),
            status="insufficient_history",
            history=history_points,
        )

    # Slice the last N requested observation days
    selected_records = records[:days]
    selected_records.sort(key=lambda r: r.arrival_date)  # Chronological order

    start_date = selected_records[0].arrival_date
    end_date = selected_records[-1].arrival_date

    date_record_map = {r.arrival_date: r for r in selected_records}
    history_points: List[HistoricalPricePoint] = []

    # Iterate through each calendar day in the observation window
    current_date = start_date
    while current_date <= end_date:
        if current_date in date_record_map:
            rec = date_record_map[current_date]
            history_points.append(
                HistoricalPricePoint(
                    observation_date=current_date,
                    modal_price=rec.modal_price,
                    min_price=rec.min_price,
                    max_price=rec.max_price,
                    status="recorded",
                )
            )
        else:
            # Preserved missing calendar day — Never fabricate prices!
            history_points.append(
                HistoricalPricePoint(
                    observation_date=current_date,
                    modal_price=None,
                    min_price=None,
                    max_price=None,
                    status="missing_day",
                )
            )
        current_date += timedelta(days=1)

    return HistoricalPriceResponse(
        commodity=commodity,
        market=market,
        days_requested=days,
        records_found=len(selected_records),
        status="complete",
        history=history_points,
    )


def compare_market_prices(
    db: Session,
    commodity: str,
    state: Optional[str] = None,
    district: Optional[str] = None,
    variety: Optional[str] = None,
    sort_by: str = "modal_price",
    order: str = "desc",
    page: int = 1,
    page_size: int = 20,
) -> Tuple[List[MarketComparisonItem], ResponseMeta]:
    """
    Compares the same commodity across markets.
    Explicitly identifies observation dates for every compared market.
    Supports sorting by modal price.
    """
    # Find latest observation per market for this commodity using subquery
    subquery = (
        db.query(
            MarketPrice.market,
            func.max(MarketPrice.arrival_date).label("max_date")
        )
        .filter(MarketPrice.commodity.ilike(f"%{commodity.strip()}%"))
        .group_by(MarketPrice.market)
        .subquery()
    )

    query = (
        db.query(MarketPrice)
        .join(
            subquery,
            (MarketPrice.market == subquery.c.market) &
            (MarketPrice.arrival_date == subquery.c.max_date)
        )
        .filter(MarketPrice.commodity.ilike(f"%{commodity.strip()}%"))
    )

    if state:
        query = query.filter(MarketPrice.state.ilike(f"%{state.strip()}%"))
    if district:
        district_name = district.strip()

        district_aliases = {
            "shimavogga": "shivamogga",
            "shimoga": "shivamogga",
            "shiva mogga": "shivamogga",
        }

        normalized_district = district_aliases.get(
            district_name.lower(),
            district_name,
        )

        query = query.filter(
            MarketPrice.district.ilike(f"%{normalized_district}%")
        )
    if variety:
        query = query.filter(MarketPrice.variety.ilike(f"%{variety.strip()}%"))

    # Sorting
    sort_column = MarketPrice.modal_price
    if sort_by == "min_price":
        sort_column = MarketPrice.min_price
    elif sort_by == "max_price":
        sort_column = MarketPrice.max_price
    elif sort_by == "market":
        sort_column = MarketPrice.market

    if order.lower() == "asc":
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    total_records = query.count()
    total_pages = math.ceil(total_records / page_size) if total_records > 0 else 0

    offset = (page - 1) * page_size
    records = query.offset(offset).limit(page_size).all()

    items = [
        MarketComparisonItem(
            market=r.market,
            district=r.district,
            state=r.state,
            commodity=r.commodity,
            variety=r.variety,
            min_price=r.min_price,
            max_price=r.max_price,
            modal_price=r.modal_price,
            observation_date=r.arrival_date,
            price_unit=r.price_unit,
            freshness_status=r.freshness_status,
        )
        for r in records
    ]

    latest_date = max((r.arrival_date for r in records), default=None)
    meta = ResponseMeta(
        source="AGMARKNET",
        data_as_of=latest_date,
        retrieved_at=datetime.now(timezone.utc),
        page=page,
        page_size=page_size,
        total_records=total_records,
        total_pages=total_pages,
    )
    return items, meta
