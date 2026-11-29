from app.core.database import SessionLocal
from app.models.market_price import MarketPrice

db = SessionLocal()

try:
    rows = (
        db.query(
            MarketPrice.state,
            MarketPrice.district,
            MarketPrice.market,
            MarketPrice.commodity,
            MarketPrice.arrival_date,
            MarketPrice.modal_price,
        )
        .filter(
            MarketPrice.commodity.ilike("%Maize%"),
            MarketPrice.modal_price.isnot(None),
        )
        .order_by(MarketPrice.arrival_date.desc())
        .limit(15)
        .all()
    )

    print("\nLATEST LIVE MAIZE RECORDS:")
    for row in rows:
        print(row)

finally:
    db.close()
