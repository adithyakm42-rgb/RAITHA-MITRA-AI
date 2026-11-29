
import hashlib
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    DateTime,
    UniqueConstraint,
)
from datetime import datetime, timezone

from app.core.database import Base
from app.models.base import TimestampMixin


class HistoricalMarketPrice(Base, TimestampMixin):
    """
    Historical agricultural market prices retrieved from CEDA.
    Separate from the live AGMARKNET market_prices table.
    """

    __tablename__ = "historical_market_prices"

    id = Column(Integer, primary_key=True, index=True)

    # Location and commodity information
    state = Column(String(100), nullable=False, index=True)
    district = Column(String(100), nullable=False, index=True)
    market = Column(String(100), nullable=False, index=True)
    commodity = Column(String(100), nullable=False, index=True)

    # Original CEDA identifiers
    state_id = Column(Integer, nullable=True)
    district_id = Column(Integer, nullable=True)
    market_id = Column(Integer, nullable=True)
    commodity_id = Column(Integer, nullable=True)

    # Actual government observation date
    observation_date = Column(Date, nullable=False, index=True)

    # Zero or missing CEDA min/max values will be stored as NULL
    min_price = Column(Float, nullable=True)
    max_price = Column(Float, nullable=True)
    modal_price = Column(Float, nullable=True)

    price_unit = Column(String(50), nullable=False, default="Rs/Quintal")
    source = Column(String(50), nullable=False, default="CEDA")

    # Prevent duplicate historical observations
    record_hash = Column(String(64), unique=True, nullable=False, index=True)

    retrieval_timestamp = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "state",
            "district",
            "market",
            "commodity",
            "observation_date",
            name="uq_historical_market_price",
        ),
    )
