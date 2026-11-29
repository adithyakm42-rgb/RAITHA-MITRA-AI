import duckdb
import hashlib
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy import func

from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice

SOURCE_FILE = "data/historical/karnataka_db_ready.parquet"
BATCH_SIZE = 500
SOURCE_NAME = "HuggingFace AGMARKNET"

def make_hash(state, district, market, commodity, date):
    key = "|".join([
        str(state), str(district), str(market),
        str(commodity), str(date)
    ])
    return hashlib.sha256(key.encode("utf-8")).hexdigest()

con = duckdb.connect()
reader = con.execute("""
    SELECT state, district, market, commodity,
           observation_date, min_price, max_price, modal_price
    FROM read_parquet(?)
    ORDER BY observation_date
""", [SOURCE_FILE])

session = SessionLocal()

try:
    before = session.query(func.count(HistoricalMarketPrice.id)).scalar()
    print("Existing historical records:", before)

    inserted_total = 0
    skipped_total = 0
    batch = []

    while True:
        rows = reader.fetchmany(BATCH_SIZE)

        if not rows:
            break

        for row in rows:
            state, district, market, commodity, date, min_p, max_p, modal_p = row

            if modal_p is None or modal_p <= 0:
                skipped_total += 1
                continue

            batch.append({
                "state": state,
                "district": district,
                "market": market,
                "commodity": commodity,
                "observation_date": date,
                "min_price": min_p if min_p is not None and min_p > 0 else None,
                "max_price": max_p if max_p is not None and max_p > 0 else None,
                "modal_price": modal_p,
                "price_unit": "Rs/Quintal",
                "source": SOURCE_NAME,
                "record_hash": make_hash(
                    state, district, market, commodity, date
                ),
            })

        if len(batch) >= BATCH_SIZE:
            stmt = insert(HistoricalMarketPrice).values(batch)
            stmt = stmt.on_conflict_do_nothing()
            result = session.execute(stmt)
            inserted_total += result.rowcount if result.rowcount > 0 else 0
            skipped_total += len(batch) - (result.rowcount if result.rowcount > 0 else 0)
            session.commit()
            print("Processed:", inserted_total + skipped_total)
            batch = []

    if batch:
        stmt = insert(HistoricalMarketPrice).values(batch)
        stmt = stmt.on_conflict_do_nothing()
        result = session.execute(stmt)
        inserted_total += result.rowcount if result.rowcount > 0 else 0
        skipped_total += len(batch) - (result.rowcount if result.rowcount > 0 else 0)
        session.commit()

    after = session.query(func.count(HistoricalMarketPrice.id)).scalar()

    print("\n========== IMPORT COMPLETE ==========")
    print("Inserted during this run:", inserted_total)
    print("Skipped (existing/conflicts):", skipped_total)
    print("Database records before:", before)
    print("Database records after:", after)
    print("====================================")

except Exception:
    session.rollback()
    raise

finally:
    session.close()
    con.close()
