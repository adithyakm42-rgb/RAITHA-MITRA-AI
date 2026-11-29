from datetime import datetime, timezone, date
from sqlalchemy.orm import Session

from app.models.historical_market_price import HistoricalMarketPrice
from app.models.prediction import PricePrediction
from app.ml.forecasting import (
    Observation,
    generate_forecast,
    to_prediction_rows,
)
from app.schemas.prediction import ThreeDayPredictionResponse, PredictedDay

MAX_DATA_AGE_DAYS = 7


def generate_and_store_forecast(
    db: Session,
    *,
    commodity: str,
    market: str,
    district: str | None = None,
    state: str | None = None,
) -> ThreeDayPredictionResponse:

    query = db.query(HistoricalMarketPrice).filter(
        HistoricalMarketPrice.commodity.ilike(commodity.strip()),
        HistoricalMarketPrice.market.ilike(market.strip()),
        HistoricalMarketPrice.modal_price.isnot(None),
        HistoricalMarketPrice.modal_price > 0,
    )

    if district:
        query = query.filter(HistoricalMarketPrice.district.ilike(district.strip()))

    if state:
        query = query.filter(HistoricalMarketPrice.state.ilike(state.strip()))

    records = query.order_by(HistoricalMarketPrice.observation_date.asc()).all()

    if not records:
        return ThreeDayPredictionResponse(
            commodity=commodity,
            market=market,
            district=district,
            state=state,
            status="insufficient_data",
            forecasts=[],
            model_evaluation_info="No usable historical price records found.",
        )

    latest_record = records[-1]
    district_value = district or latest_record.district
    state_value = state or latest_record.state

    # Prevent old historical observations from being presented as current forecasts.
    data_age_days = (date.today() - latest_record.observation_date).days

    if data_age_days > MAX_DATA_AGE_DAYS:
        # Expire previously stored forecasts for this market to prevent stale results.
        db.query(PricePrediction).filter(
            PricePrediction.commodity.ilike(commodity.strip()),
            PricePrediction.market.ilike(market.strip()),
            PricePrediction.district.ilike(district_value),
            PricePrediction.state.ilike(state_value),
            PricePrediction.status == "active",
        ).update(
            {PricePrediction.status: "expired"},
            synchronize_session=False,
        )
        db.commit()

        return ThreeDayPredictionResponse(
            commodity=commodity,
            market=market,
            district=district_value,
            state=state_value,
            base_observation_date=latest_record.observation_date,
            status="insufficient_data",
            forecasts=[],
            model_evaluation_info=(
                f"Historical data is {data_age_days} days old. "
                f"Maximum allowed age is {MAX_DATA_AGE_DAYS} days."
            )[:255],
        )

    observations = [
        Observation(day=row.observation_date, price=float(row.modal_price))
        for row in records
    ]

    result = generate_forecast(observations)

    if result.status != "active":
        return ThreeDayPredictionResponse(
            commodity=commodity,
            market=market,
            district=district_value,
            state=state_value,
            base_observation_date=latest_record.observation_date,
            status="insufficient_data",
            forecasts=[],
            model_evaluation_info=result.reason[:255],
        )

    rows = to_prediction_rows(
        result,
        commodity=commodity,
        market=market,
        district=district_value,
        state=state_value,
    )

    if not rows:
        return ThreeDayPredictionResponse(
            commodity=commodity,
            market=market,
            district=district_value,
            state=state_value,
            base_observation_date=result.base_observation_date,
            model_name=result.model_name,
            status="insufficient_data",
            forecasts=[],
            model_evaluation_info="Forecast engine returned no forecast rows.",
        )

    existing = db.query(PricePrediction).filter(
        PricePrediction.commodity.ilike(commodity.strip()),
        PricePrediction.market.ilike(market.strip()),
        PricePrediction.district.ilike(district_value),
        PricePrediction.state.ilike(state_value),
        PricePrediction.status == "active",
    )

    existing.update(
        {PricePrediction.status: "expired"},
        synchronize_session=False,
    )

    db.query(PricePrediction).filter(
        PricePrediction.commodity.ilike(commodity.strip()),
        PricePrediction.market.ilike(market.strip()),
        PricePrediction.district.ilike(district_value),
        PricePrediction.state.ilike(state_value),
        PricePrediction.base_observation_date == result.base_observation_date,
    ).delete(synchronize_session=False)

    db.add_all([PricePrediction(**row) for row in rows])
    db.commit()

    return ThreeDayPredictionResponse(
        commodity=commodity,
        market=market,
        district=district_value,
        state=state_value,
        base_observation_date=result.base_observation_date,
        model_name=f"agri-forecast/{result.model_name}",
        model_evaluation_info=rows[0].get("model_evaluation_info"),
        prediction_created_at=datetime.now(timezone.utc),
        status="active",
        forecasts=[
            PredictedDay(
                predicted_date=row["predicted_date"],
                predicted_modal_price=row["predicted_modal_price"],
                lower_bound=row["lower_bound"],
                upper_bound=row["upper_bound"],
            )
            for row in rows
        ],
    )
