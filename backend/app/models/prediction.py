from datetime import datetime, date, timezone
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, UniqueConstraint
from app.core.database import Base
from app.models.base import TimestampMixin


class PricePrediction(Base, TimestampMixin):
    """
    Stores pre-computed model forecasts for agricultural commodities.
    Table: price_predictions
    """
    __tablename__ = "price_predictions"

    id = Column(Integer, primary_key=True, index=True)
    commodity = Column(String(100), nullable=False, index=True)
    market = Column(String(100), nullable=False, index=True)
    district = Column(String(100), nullable=False, index=True)
    state = Column(String(100), nullable=False, index=True)

    # Base date of the actual market observation used for training/inference
    base_observation_date = Column(Date, nullable=False, index=True)

    # Future date being forecast
    predicted_date = Column(Date, nullable=False, index=True)

    # Forecast values
    predicted_modal_price = Column(Float, nullable=False)
    lower_bound = Column(Float, nullable=True)
    upper_bound = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)

    # Model metadata
    model_name = Column(String(100), nullable=False, default="Agri-Forecast-v1")
    model_evaluation_info = Column(String(255), nullable=True)
    
    # Status: 'active', 'insufficient_data', 'expired'
    status = Column(String(50), default="active", nullable=False, index=True)

    __table_args__ = (
        UniqueConstraint(
            "commodity", "market", "base_observation_date", "predicted_date",
            name="uq_price_prediction"
        ),
    )
