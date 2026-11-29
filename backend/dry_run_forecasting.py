from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice
from app.ml.forecasting import Observation, generate_forecast

db = SessionLocal()

markets = ["Shimoga", "CEDA Market 3977"]

try:
    for market in markets:
        print("\n" + "=" * 60)
        print(f"DRY RUN: MAIZE - {market}")
        print("=" * 60)

        rows = (
            db.query(
                HistoricalMarketPrice.observation_date,
                HistoricalMarketPrice.modal_price,
            )
            .filter(
                HistoricalMarketPrice.commodity == "Maize",
                HistoricalMarketPrice.state == "Karnataka",
                HistoricalMarketPrice.market == market,
            )
            .order_by(HistoricalMarketPrice.observation_date)
            .all()
        )

        observations = [
            Observation(day=row[0], price=float(row[1]))
            for row in rows
            if row[1] is not None and float(row[1]) > 0
        ]

        print(f"Usable observations: {len(observations)}")

        if not observations:
            print("No usable observations.")
            continue

        result = generate_forecast(observations)

        print(f"Status: {result.status}")
        print(f"Reason: {result.reason}")
        print(f"Base date: {result.base_observation_date}")
        print(f"Model: {result.model_name}")

        if result.evaluation:
            print("\nMODEL EVALUATION:")
            for name, metrics in result.evaluation.items():
                print(
                    f"{name}: MAE={metrics.mae:.2f}, "
                    f"RMSE={metrics.rmse:.2f}, "
                    f"MAPE={metrics.mape}, "
                    f"Directional Accuracy={metrics.directional_accuracy}, "
                    f"Test samples={metrics.n_test}"
                )

        if result.forecasts:
            print("\n3-DAY FORECAST:")
            for point in result.forecasts:
                print(
                    f"{point.predicted_date}: "
                    f"Rs {point.predicted_modal_price:.2f}/quintal"
                )

finally:
    db.close()

print("\nDRY RUN COMPLETE - NO DATABASE WRITES.")
