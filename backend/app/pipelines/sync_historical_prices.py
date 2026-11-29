import json
import logging
import hashlib
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from app.core.database import SessionLocal
from app.models.historical_market_price import HistoricalMarketPrice
from app.models.data_sync import DataSyncLog, RejectedRecord
from app.pipelines.fetch_prices import fetch_configured_prices
from app.pipelines.validate_prices import validate_records
from app.pipelines.normalize_prices import normalize_records

logger = logging.getLogger("raitha_mitra.sync_historical")


def historical_hash(state, district, market, commodity, observation_date):
    key = "|".join([
        state.strip().lower(),
        district.strip().lower(),
        market.strip().lower(),
        commodity.strip().lower(),
        observation_date.isoformat(),
    ])
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def save_historical_records(db, records, source="data.gov.in"):
    inserted = 0
    skipped = 0

    for record in records:
        record_hash = historical_hash(
            record.state,
            record.district,
            record.market,
            record.commodity,
            record.arrival_date,
        )

        values = {
            "state": record.state,
            "district": record.district,
            "market": record.market,
            "commodity": record.commodity,
            "observation_date": record.arrival_date,
            "min_price": record.min_price,
            "max_price": record.max_price,
            "modal_price": record.modal_price,
            "price_unit": record.price_unit,
            "source": source,
            "record_hash": record_hash,
            "retrieval_timestamp": datetime.now(timezone.utc),
        }

        statement = (
            sqlite_insert(HistoricalMarketPrice)
            .values(**values)
            .on_conflict_do_nothing()
        )

        result = db.execute(statement)

        if result.rowcount:
            inserted += 1
        else:
            skipped += 1

    return inserted, skipped


def run_historical_sync(
    states=None,
    trigger_type="manual",
    page_size=100,
    max_pages_per_state=None,
):
    states = states or ["Karnataka"]

    db = SessionLocal()
    sync_log = None

    try:
        sync_log = DataSyncLog(
            status="running",
            start_time=datetime.now(timezone.utc),
            states_targeted=", ".join(states),
            trigger_type=trigger_type,
        )

        db.add(sync_log)
        db.commit()
        db.refresh(sync_log)

        logger.info("Starting historical price sync for %s", states)

        # 1. FETCH
        fetch_result = fetch_configured_prices(
            states=states,
            page_size=page_size,
            max_pages_per_state=max_pages_per_state,
        )

        sync_log.records_fetched = fetch_result.total_fetched

        # 2. VALIDATE
        validation = validate_records(fetch_result.records)

        sync_log.records_rejected = validation.total_rejected

        # Persist rejection details for audit
        for rejected in validation.rejected_records:
            db.add(
                RejectedRecord(
                    sync_log_id=sync_log.id,
                    raw_record=json.dumps(
                        rejected.raw_record,
                        ensure_ascii=False,
                        default=str,
                    ),
                    rejection_reason=rejected.rejection_reason,
                    rejection_field=rejected.rejection_field,
                )
            )

        # 3. NORMALIZE
        normalized = normalize_records(validation.valid_records)

        # 4. SAVE TO HISTORICAL DB
        inserted, skipped = save_historical_records(
            db,
            normalized,
            source="data.gov.in",
        )

        sync_log.records_inserted = inserted
        sync_log.records_skipped = skipped
        sync_log.records_updated = 0

        # 5. DETERMINE SYNC STATUS
        if fetch_result.failed_states:
            sync_log.status = "partial"
            sync_log.error_details = json.dumps(
                fetch_result.failed_states,
                ensure_ascii=False,
            )
        else:
            sync_log.status = "success"

        sync_log.end_time = datetime.now(timezone.utc)

        db.commit()

        result = {
            "sync_id": sync_log.sync_id,
            "status": sync_log.status,
            "states": states,
            "fetched": fetch_result.total_fetched,
            "valid": validation.total_valid,
            "rejected": validation.total_rejected,
            "inserted": inserted,
            "skipped": skipped,
            "failed_states": fetch_result.failed_states,
        }

        logger.info("Historical sync completed: %s", result)

        return result

    except Exception as exc:
        db.rollback()

        logger.exception("Historical sync failed")

        if sync_log is not None:
            try:
                sync_log = db.query(DataSyncLog).filter(
                    DataSyncLog.id == sync_log.id
                ).first()

                if sync_log:
                    sync_log.status = "failed"
                    sync_log.end_time = datetime.now(timezone.utc)
                    sync_log.error_details = str(exc)[:5000]
                    db.commit()
            except Exception:
                db.rollback()

        raise

    finally:
        db.close()