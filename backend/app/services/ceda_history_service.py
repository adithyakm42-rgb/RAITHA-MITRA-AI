import hashlib
from datetime import date, datetime, timezone
from typing import Dict, Any

from sqlalchemy.orm import Session

from app.integrations.ceda_client import CEDAClient
from app.models.historical_market_price import HistoricalMarketPrice


def _make_hash(
    state: str,
    district: str,
    market: str,
    commodity: str,
    observation_date: date,
) -> str:
    raw = (
        f"{state.lower().strip()}|{district.lower().strip()}|"
        f"{market.lower().strip()}|{commodity.lower().strip()}|"
        f"{observation_date.isoformat()}"
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _valid_price(value):
    if value is None:
        return None

    try:
        value = float(value)
    except (ValueError, TypeError):
        return None

    if value <= 0:
        return None

    return value


def ingest_ceda_history(
    db: Session,
    commodity_id: int,
    commodity_name: str,
    state_id: int,
    state_name: str,
    district_id: int,
    district_name: str,
    market_names: Dict[int, str],
    from_date: date,
    to_date: date,
):
    """
    Import historical CEDA observations into historical_market_prices.

    market_names:
        Dictionary mapping CEDA market IDs to market names.
    """

    client = CEDAClient()

    response = client.fetch_prices(
        commodity_id=commodity_id,
        state_id=state_id,
        district_ids=[district_id],
        from_date=from_date,
        to_date=to_date,
        indicator="price",
    )

    # CEDA response is nested under output.data
    output = response.get("output", {})
    records = output.get("data", [])

    if not isinstance(records, list):
        raise ValueError("Unexpected CEDA data format.")

    inserted = 0
    skipped = 0
    missing_min_max = 0

    try:
        for item in records:

            if not isinstance(item, dict):
                skipped += 1
                continue

            modal_price = _valid_price(item.get("modal_price"))

            # A valid modal price is required for a price observation.
            if modal_price is None:
                skipped += 1
                continue

            market_id = item.get("market_id")

            market_name = market_names.get(
                market_id,
                f"CEDA Market {market_id}",
            )

            raw_date = item.get("date")

            if not raw_date:
                skipped += 1
                continue

            observation_date = datetime.fromisoformat(
                raw_date.replace("Z", "+00:00")
            ).date()

            min_price = _valid_price(item.get("min_price"))
            max_price = _valid_price(item.get("max_price"))

            if min_price is None or max_price is None:
                missing_min_max += 1

            record_hash = _make_hash(
                state_name,
                district_name,
                market_name,
                commodity_name,
                observation_date,
            )

            existing = (
                db.query(HistoricalMarketPrice)
                .filter(
                    HistoricalMarketPrice.record_hash == record_hash
                )
                .first()
            )

            if existing:
                skipped += 1
                continue

            historical_record = HistoricalMarketPrice(
                state=state_name,
                district=district_name,
                market=market_name,
                commodity=commodity_name,
                state_id=state_id,
                district_id=district_id,
                market_id=market_id,
                commodity_id=commodity_id,
                observation_date=observation_date,
                min_price=min_price,
                max_price=max_price,
                modal_price=modal_price,
                price_unit="Rs/Quintal",
                source="CEDA",
                record_hash=record_hash,
                retrieval_timestamp=datetime.now(timezone.utc),
            )

            db.add(historical_record)
            inserted += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "source": "CEDA",
        "records_received": len(records),
        "records_inserted": inserted,
        "records_skipped": skipped,
        "records_missing_min_max": missing_min_max,
        "commodity": commodity_name,
        "state": state_name,
        "district": district_name,
        "date_range": {
            "from": from_date.isoformat(),
            "to": to_date.isoformat(),
        },
    }