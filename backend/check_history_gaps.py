from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice

db = SessionLocal()

markets = ["Shimoga", "CEDA Market 3977", "CEDA Market 783"]

print("\nDATE GAP ANALYSIS:")

try:
    for market in markets:
        rows = (
            db.query(HistoricalMarketPrice.observation_date)
            .filter(
                HistoricalMarketPrice.commodity == "Maize",
                HistoricalMarketPrice.state == "Karnataka",
                HistoricalMarketPrice.market == market,
            )
            .order_by(HistoricalMarketPrice.observation_date)
            .all()
        )

        dates = [row[0] for row in rows]
        gaps = [(dates[i] - dates[i - 1]).days for i in range(1, len(dates))]

        print(
            f"{market}: {len(dates)} records | "
            f"gaps greater than 7 days: {sum(g > 7 for g in gaps)} | "
            f"gaps greater than 21 days: {sum(g > 21 for g in gaps)} | "
            f"largest gap: {max(gaps) if gaps else 0} days"
        )
finally:
    db.close()
