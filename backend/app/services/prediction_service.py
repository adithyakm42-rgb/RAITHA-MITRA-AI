import logging
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.prediction import PricePrediction
from app.schemas.prediction import ThreeDayPredictionResponse, PredictedDay

logger = logging.getLogger("raitha_mitra.prediction_service")


def get_three_day_prediction(
    db: Session,
    commodity: str,
    market: str
) -> ThreeDayPredictionResponse:
    """
    Retrieves stored model predictions from the database.
    If no pre-computed trustworthy prediction exists, returns status='insufficient_data'.
    Never fabricates predictions inside the API request.
    """
    # Query the latest pre-computed prediction batch for this commodity & market
    query = (
        db.query(PricePrediction)
        .filter(
            PricePrediction.commodity.ilike(f"%{commodity.strip()}%"),
            PricePrediction.market.ilike(f"%{market.strip()}%"),
            PricePrediction.status == "active",
        )
        .order_by(desc(PricePrediction.base_observation_date), PricePrediction.predicted_date.asc())
    )

    records = query.all()

    if not records:
        logger.info(f"No active predictions found in database for commodity='{commodity}', market='{market}'")
        return ThreeDayPredictionResponse(
            commodity=commodity,
            market=market,
            status="insufficient_data",
            forecasts=[],
        )

    # Group by the most recent base observation date batch
    latest_base_date = records[0].base_observation_date
    batch = [r for r in records if r.base_observation_date == latest_base_date]

    first = batch[0]
    forecast_days = [
        PredictedDay(
            predicted_date=r.predicted_date,
            predicted_modal_price=r.predicted_modal_price,
            lower_bound=r.lower_bound,
            upper_bound=r.upper_bound,
        )
        for r in batch
    ]

    return ThreeDayPredictionResponse(
        commodity=first.commodity,
        market=first.market,
        district=first.district,
        state=first.state,
        base_observation_date=first.base_observation_date,
        model_name=first.model_name,
        model_evaluation_info=first.model_evaluation_info,
        prediction_created_at=first.created_at,
        status="active",
        forecasts=forecast_days,
    )
