import hashlib
from datetime import datetime, timezone

from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice
from app.integrations.data_gov_client import DataGovClient
from app.pipelines.fetch_prices import fetch_state_market_prices
from app.pipelines.validate_prices import validate_records
from app.pipelines.normalize_prices import normalize_records


def historical_hash(record):
    key = (
        f"{record.state.lower()}|{record.district.lower()}|"
        f"{record.market.lower()}|{record.commodity.lower()}|"
        f"{record.arrival_date.isoformat()}"
    )
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def main():
    client = DataGovClient(timeout=30, max_retries=3)
    db = SessionLocal()

    inserted = 0
    rejected = 0
    fetched = 0

    try:
        print("Fetching Karnataka market history...")
        records = fetch_state_market_prices(
            client=client,
            state="Karnataka",
            page_size=100,
        )

        fetched = len(records)
        print("FETCHED:", fetched)

        validation = validate_records(records)
        rejected = validation.total_rejected
        normalized = normalize_records(validation.valid_records)

        print("VALID:", len(normalized))
        print("REJECTED:", rejected)

        for item in normalized:
            record_hash = historical_hash(item)

            exists = db.query(HistoricalMarketPrice.id).filter(
                HistoricalMarketPrice.record_hash == record_hash
            ).first()

            if exists:
                continue

            db.add(HistoricalMarketPrice(
                state=item.state,
                district=item.district,
                market=item.market,
                commodity=item.commodity,
                observation_date=item.arrival_date,
                min_price=item.min_price,
                max_price=item.max_price,
                modal_price=item.modal_price,
                price_unit=item.price_unit,
                source="data.gov.in",
                record_hash=record_hash,
                retrieval_timestamp=datetime.now(timezone.utc),
            ))

            inserted += 1

        db.commit()

        print("\nBACKFILL COMPLETED")
        print("FETCHED:", fetched)
        print("INSERTED:", inserted)
        print("REJECTED:", rejected)
        print("DUPLICATES/SKIPPED:", len(normalized) - inserted)

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
