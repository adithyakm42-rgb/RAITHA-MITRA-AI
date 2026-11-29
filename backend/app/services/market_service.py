from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.models.market_price import MarketPrice
from app.schemas.market import StateItem, DistrictItem, MarketItem


def get_states(db: Session) -> List[StateItem]:
    """
    Returns distinct states from stored verified government market data with metrics.
    """
    query = (
        db.query(
            MarketPrice.state.label("name"),
            func.count(MarketPrice.id).label("record_count"),
            func.count(func.distinct(MarketPrice.market)).label("market_count"),
        )
        .group_by(MarketPrice.state)
        .order_by(MarketPrice.state.asc())
    )

    results = query.all()
    return [
        StateItem(
            name=row.name,
            record_count=row.record_count,
            market_count=row.market_count,
        )
        for row in results
    ]


def get_districts(db: Session, state: Optional[str] = None) -> List[DistrictItem]:
    """
    Returns distinct districts from stored market data, optionally filtered by state.
    """
    query = (
        db.query(
            MarketPrice.state.label("state"),
            MarketPrice.district.label("name"),
            func.count(MarketPrice.id).label("record_count"),
            func.count(func.distinct(MarketPrice.market)).label("market_count"),
        )
        .group_by(MarketPrice.state, MarketPrice.district)
        .order_by(MarketPrice.state.asc(), MarketPrice.district.asc())
    )

    if state:
        query = query.filter(MarketPrice.state.ilike(f"%{state.strip()}%"))

    results = query.all()
    return [
        DistrictItem(
            state=row.state,
            name=row.name,
            record_count=row.record_count,
            market_count=row.market_count,
        )
        for row in results
    ]


def get_markets(
    db: Session,
    state: Optional[str] = None,
    district: Optional[str] = None
) -> List[MarketItem]:
    """
    Returns distinct APMC markets available in the database.
    """
    query = (
        db.query(
            MarketPrice.market.label("name"),
            MarketPrice.district.label("district"),
            MarketPrice.state.label("state"),
            func.count(MarketPrice.id).label("record_count"),
            func.max(MarketPrice.arrival_date).label("latest_date"),
        )
        .group_by(MarketPrice.market, MarketPrice.district, MarketPrice.state)
        .order_by(MarketPrice.market.asc())
    )

    if state:
        query = query.filter(MarketPrice.state.ilike(f"%{state.strip()}%"))
    if district:
        query = query.filter(MarketPrice.district.ilike(f"%{district.strip()}%"))

    results = query.all()
    return [
        MarketItem(
            name=row.name,
            district=row.district,
            state=row.state,
            record_count=row.record_count,
            latest_observation_date=str(row.latest_date) if row.latest_date else None,
        )
        for row in results
    ]
