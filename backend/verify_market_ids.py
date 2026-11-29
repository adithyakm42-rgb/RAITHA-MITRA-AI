from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice

db = SessionLocal()

try:
    rows = (
        db.query(
            HistoricalMarketPrice.market_id,
            HistoricalMarketPrice.market,
            HistoricalMarketPrice.district_id,
            HistoricalMarketPrice.state_id
        )
        .filter(
            HistoricalMarketPrice.commodity == "Maize",
            HistoricalMarketPrice.district == "Shimoga",
            HistoricalMarketPrice.source == "CEDA"
        )
        .distinct()
        .all()
    )

    print("\nUNIQUE CEDA MARKET MAPPING:")
    for row in rows:
        print(row)

finally:
    db.close()
