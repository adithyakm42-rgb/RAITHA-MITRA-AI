from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice

db = SessionLocal()

try:
    for market_id in [3977, 783, 510]:
        rows = (
            db.query(HistoricalMarketPrice)
            .filter(
                HistoricalMarketPrice.market_id == market_id,
                HistoricalMarketPrice.commodity == "Maize",
                HistoricalMarketPrice.district == "Shimoga",
                HistoricalMarketPrice.source == "CEDA",
            )
            .order_by(HistoricalMarketPrice.observation_date)
            .all()
        )

        print(f"\nMARKET ID: {market_id} | RECORDS: {len(rows)}")
        for r in rows[:5]:
            print(
                r.observation_date,
                r.market,
                r.modal_price,
                r.min_price,
                r.max_price
            )

        if len(rows) > 5:
            print("...")

finally:
    db.close()
