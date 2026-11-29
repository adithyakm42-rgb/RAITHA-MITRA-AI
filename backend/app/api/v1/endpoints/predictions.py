from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import APIResponse, ResponseMeta
from app.schemas.prediction import ThreeDayPredictionResponse
from app.services.prediction_service import get_three_day_prediction
from app.services.forecast_generation_service import generate_and_store_forecast

router = APIRouter()


@router.get(
    "/three-day",
    response_model=APIResponse[ThreeDayPredictionResponse],
    summary="Three-Day Price Predictions",
)
def three_day_prediction(
    commodity: str = Query(..., description="Commodity name"),
    market: str = Query(..., description="APMC market name"),
    db: Session = Depends(get_db),
):
    prediction = get_three_day_prediction(db, commodity=commodity, market=market)

    meta = ResponseMeta(
        source="RAITHA_MITRA_PREDICTIVE_MODELS",
        data_as_of=prediction.base_observation_date,
    )

    return APIResponse(success=True, data=prediction, meta=meta)


@router.post(
    "/generate",
    response_model=APIResponse[ThreeDayPredictionResponse],
    summary="Generate and Store Three-Day Forecast",
)
def generate_prediction(
    commodity: str = Query(..., description="Commodity name"),
    market: str = Query(..., description="APMC market name"),
    district: str | None = Query(None, description="District name"),
    state: str | None = Query(None, description="State name"),
    db: Session = Depends(get_db),
):
    prediction = generate_and_store_forecast(
        db,
        commodity=commodity,
        market=market,
        district=district,
        state=state,
    )

    meta = ResponseMeta(
        source="RAITHA_MITRA_HISTORICAL_ML",
        data_as_of=prediction.base_observation_date,
    )

    return APIResponse(
        success=prediction.status == "active",
        data=prediction,
        meta=meta,
        error=None if prediction.status == "active" else prediction.model_evaluation_info,
    )
