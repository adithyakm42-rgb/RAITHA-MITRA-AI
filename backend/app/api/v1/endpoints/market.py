from typing import List, Optional
from fastapi import APIRouter, Depends, Query, BackgroundTasks, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.models.market_price import MarketPrice, MarketPriceRecord, generate_market_record_hash
from app.models.data_sync import DataSyncLog
from app.schemas.market import (
    MarketPriceResponse,
    MarketPriceCreate,
    LegacyMarketPriceResponse,
    SyncLogResponse,
)
from app.pipelines.sync_prices import run_market_data_sync

router = APIRouter()


@router.get("", response_model=List[MarketPriceResponse], summary="Get Ingested Government Market Prices")
def get_market_prices(
    state: Optional[str] = Query(None, description="Filter by State (e.g., Karnataka, Maharashtra)"),
    district: Optional[str] = Query(None, description="Filter by District (e.g., Mandya, Pune)"),
    commodity: Optional[str] = Query(None, description="Filter by Commodity (e.g., Ragi, Onion)"),
    market: Optional[str] = Query(None, description="Filter by APMC Market name"),
    include_mock: bool = Query(False, description="Flag for UI testing mock prices"),
    only_verified: bool = Query(True, description="Strictly verified prices"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Returns verified government agricultural market prices.
    Freshness is computed dynamically from the government arrival date vs current date.
    """
    query = db.query(MarketPrice)

    if state:
        query = query.filter(MarketPrice.state.ilike(f"%{state}%"))
    if district:
        query = query.filter(MarketPrice.district.ilike(f"%{district}%"))
    if commodity:
        query = query.filter(MarketPrice.commodity.ilike(f"%{commodity}%"))
    if market:
        query = query.filter(MarketPrice.market.ilike(f"%{market}%"))

    # Coerce limit and offset if invoked directly as Python function without FastAPI injection
    limit_int = limit if isinstance(limit, int) else 100
    offset_int = offset if isinstance(offset, int) else 0

    records = query.order_by(desc(MarketPrice.arrival_date)).offset(offset_int).limit(limit_int).all()
    
    # If no records exist in market_prices (e.g. before initial ingestion), check legacy/mock fallback if requested
    if not records and include_mock:
        legacy_query = db.query(MarketPriceRecord)
        if district:
            legacy_query = legacy_query.filter(MarketPriceRecord.district.ilike(f"%{district}%"))
        return legacy_query.all()

    return records


@router.post("", response_model=MarketPriceResponse, status_code=status.HTTP_201_CREATED, summary="Create Market Price")
def create_market_price(
    record_in: MarketPriceCreate,
    db: Session = Depends(get_db)
):
    """Creates a validated market price record."""
    data = record_in.model_dump()
    if not data.get("record_hash"):
        data["record_hash"] = generate_market_record_hash(
            state=data["state"],
            district=data["district"],
            market=data["market"],
            commodity=data["commodity"],
            variety=data.get("variety", "Normal"),
            arrival_date=data["arrival_date"]
        )
    record = MarketPrice(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/legacy", response_model=List[LegacyMarketPriceResponse], summary="Legacy Phase 1 Endpoint")
def get_legacy_market_prices(
    district: Optional[str] = Query(None),
    commodity: Optional[str] = Query(None),
    only_verified: bool = Query(True),
    include_mock: bool = Query(False),
    db: Session = Depends(get_db)
):
    """Backward compatibility endpoint for Phase 1 tests."""
    query = db.query(MarketPriceRecord)
    if only_verified and not include_mock:
        query = query.filter(MarketPriceRecord.is_verified == True, MarketPriceRecord.is_mock == False)
    elif not include_mock:
        query = query.filter(MarketPriceRecord.is_mock == False)
    if district:
        query = query.filter(MarketPriceRecord.district.ilike(f"%{district}%"))
    if commodity:
        query = query.filter(
            (MarketPriceRecord.commodity_name_en.ilike(f"%{commodity}%")) |
            (MarketPriceRecord.commodity_name_kn.ilike(f"%{commodity}%"))
        )
    return query.order_by(desc(MarketPriceRecord.price_date)).all()


@router.post("/legacy", response_model=LegacyMarketPriceResponse, status_code=status.HTTP_201_CREATED)
def create_legacy_price(record_in: dict, db: Session = Depends(get_db)):
    record = MarketPriceRecord(**record_in)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/sync-logs", response_model=List[SyncLogResponse], summary="List Government Ingestion Logs")
def get_sync_logs(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Returns execution history of government market price ingestions."""
    limit_int = limit if isinstance(limit, int) else 20
    return db.query(DataSyncLog).order_by(desc(DataSyncLog.start_time)).limit(limit_int).all()


@router.post("/sync", status_code=status.HTTP_202_ACCEPTED, summary="Trigger Government Market Price Sync")
def trigger_market_sync(
    background_tasks: BackgroundTasks,
    states: Optional[List[str]] = Query(None, description="States to synchronize"),
    db: Session = Depends(get_db)
):
    """Triggers an asynchronous background synchronization run."""
    background_tasks.add_task(run_market_data_sync, states=states, trigger_type="api")
    return {"message": "Government market price synchronization initiated in background"}
