from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice
from sqlalchemy import func

db = SessionLocal()

try:
    rows = (
        db.query(
            HistoricalMarketPrice.market_id,
            HistoricalMarketPrice.market,
            func.count(HistoricalMarketPrice.id)
        )
        .filter(
            HistoricalMarketPrice.commodity == "Maize",
            HistoricalMarketPrice.district == "Shimoga",
            HistoricalMarketPrice.source == "CEDA"
        )
        .group_by(
            HistoricalMarketPrice.market_id,
            HistoricalMarketPrice.market
        )
        .order_by(HistoricalMarketPrice.market)
        .all()
    )

    print("\nCEDA MARKET AUDIT:")
    for market_id, market, count in rows:
        print(f"ID: {market_id} | Market: {market} | Records: {count}")

finally:
    db.close()
