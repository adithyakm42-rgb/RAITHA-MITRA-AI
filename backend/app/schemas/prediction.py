from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class PredictedDay(BaseModel):
    predicted_date: date
    predicted_modal_price: Optional[float] = None
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None


class ThreeDayPredictionResponse(BaseModel):
    commodity: str
    market: str
    district: Optional[str] = None
    state: Optional[str] = None
    base_observation_date: Optional[date] = None
    model_name: Optional[str] = None
    model_evaluation_info: Optional[str] = None
    prediction_created_at: Optional[datetime] = None
    status: str = "active"  # 'active' or 'insufficient_data'
    forecasts: List[PredictedDay] = []

    model_config = ConfigDict(from_attributes=True)
