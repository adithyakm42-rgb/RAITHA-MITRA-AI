import hashlib
from datetime import datetime, date, timezone
from sqlalchemy import Column, Integer, String, Float, Date, Boolean, DateTime, UniqueConstraint
from app.core.database import Base
from app.models.base import TimestampMixin


def generate_market_record_hash(
    state: str,
    district: str,
    market: str,
    commodity: str,
    variety: str,
    arrival_date: date | str
) -> str:
    """
    Generates a deterministic SHA-256 hash identifying an agricultural market observation.
    Used for duplicate detection and idempotent upserts.
    """
    date_str = arrival_date.isoformat() if isinstance(arrival_date, date) else str(arrival_date)
    raw_key = f"{state.strip().lower()}:{district.strip().lower()}:{market.strip().lower()}:{commodity.strip().lower()}:{variety.strip().lower()}:{date_str.strip()}"
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


class MarketPrice(Base, TimestampMixin):
    """
    Official table for validated government agricultural market prices.
    Table: market_prices
    """
    __tablename__ = "market_prices"

    id = Column(Integer, primary_key=True, index=True)
    state = Column(String(100), nullable=False, index=True)
    district = Column(String(100), nullable=False, index=True)
    market = Column(String(100), nullable=False, index=True)
    commodity = Column(String(100), nullable=False, index=True)
    variety = Column(String(100), nullable=False, default="Normal")
    
    # Government observation date (NOT our retrieval timestamp)
    arrival_date = Column(Date, nullable=False, index=True)
    
    # Prices in INR per Quintal
    min_price = Column(Float, nullable=False)
    max_price = Column(Float, nullable=False)
    modal_price = Column(Float, nullable=False)
    price_unit = Column(String(50), nullable=False, default="Rs/Quintal")

    # Audit & Traceability: Raw source names preserved untouched
    source_state = Column(String(100), nullable=True)
    source_district = Column(String(100), nullable=True)
    source_market = Column(String(100), nullable=True)
    source_commodity = Column(String(100), nullable=True)
    source_variety = Column(String(100), nullable=True)

    # Unique identification & duplicate prevention
    record_hash = Column(String(64), unique=True, index=True, nullable=False)
    
    # Retrieval timestamp tracking data freshness vs government arrival date
    retrieval_timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Verification and Mock Flagging
    is_verified = Column(Boolean, default=True, nullable=False)
    is_mock = Column(Boolean, default=False, nullable=False)

    @property
    def freshness_status(self) -> str:
        """
        Computed status distinguishing fresh, delayed, and stale market data.
        """
        today = datetime.now(timezone.utc).date()
        days_old = (today - self.arrival_date).days
        if days_old <= 2:
            return "fresh"
        elif days_old <= 4:
            return "delayed"
        return "stale"

    __table_args__ = (
        UniqueConstraint("state", "district", "market", "commodity", "variety", "arrival_date", name="uq_market_price_record"),
    )


class MarketPriceRecord(Base, TimestampMixin):
    """
    Legacy Phase 1 table preserved for backward compatibility and mock test isolation.
    """
    __tablename__ = "market_price_records"

    id = Column(Integer, primary_key=True, index=True)
    commodity_name_en = Column(String(100), nullable=False, index=True)
    commodity_name_kn = Column(String(100), nullable=False, index=True)
    market_center = Column(String(100), nullable=False, index=True)
    district = Column(String(100), nullable=False, index=True)
    min_price = Column(Float, nullable=False)
    max_price = Column(Float, nullable=False)
    modal_price = Column(Float, nullable=False)
    price_date = Column(Date, nullable=False, index=True)
    source = Column(String(100), nullable=False, default="Agmarknet / Karnataka APMC")
    is_verified = Column(Boolean, default=True, nullable=False)
    is_mock = Column(Boolean, default=False, nullable=False)
