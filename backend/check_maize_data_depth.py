from app.core.database import SessionLocal
from app.models.market_price import MarketPrice
from sqlalchemy import func

db = SessionLocal()

try:
    rows = (
        db.query(
            MarketPrice.district,
            MarketPrice.market,
            func.count(MarketPrice.id),
            func.min(MarketPrice.arrival_date),
            func.max(MarketPrice.arrival_date),
        )
        .filter(
            MarketPrice.state.ilike("%Karnataka%"),
            MarketPrice.commodity.ilike("%Maize%"),
        )
        .group_by(MarketPrice.district, MarketPrice.market)
        .order_by(func.count(MarketPrice.id).desc())
        .all()
    )

    print("\nKARNATAKA MAIZE DATA DEPTH:")
    for row in rows:
        print(row)

finally:
    db.close()
