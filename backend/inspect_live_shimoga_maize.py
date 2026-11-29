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
        )
        .filter(
            MarketPrice.state.ilike("%Karnataka%"),
            MarketPrice.district.ilike("%Shimoga%"),
            MarketPrice.commodity.ilike("%Maize%"),
        )
        .order_by(MarketPrice.arrival_date.desc())
        .all()
    )

    print("\nLIVE AGMARKNET SHIMOGA MAIZE RECORDS")
    print("=" * 60)

    for row in rows:
        print(row)

    print("\nTOTAL:", len(rows))

finally:
    db.close()
