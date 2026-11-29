import json
import logging
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.data_sync import DataSyncLog, RejectedRecord
from app.models.market_price import MarketPrice
from app.integrations.data_gov_client import DataGovClient
from app.pipelines.fetch_prices import fetch_configured_prices, DEFAULT_FOCUS_STATES
from app.pipelines.validate_prices import validate_records
from app.pipelines.normalize_prices import normalize_records, NormalizedPriceRecord

logger = logging.getLogger("raitha_mitra.sync_prices")


def save_normalized_records(
    db: Session,
    records: List[NormalizedPriceRecord],
    retrieval_time: datetime
) -> tuple[int, int, int]:
    """
    Saves normalized records into market_prices with duplicate detection and idempotent upsert.
    Returns: (inserted_count, updated_count, skipped_count)
    """
    if not records:
        return 0, 0, 0

    inserted_count = 0
    updated_count = 0
    skipped_count = 0

    # Query all existing records matching these hashes in a single query
    hashes = [r.record_hash for r in records]
    existing_records = {
        rec.record_hash: rec
        for rec in db.query(MarketPrice).filter(MarketPrice.record_hash.in_(hashes)).all()
    }

    # Dedup within the current batch itself
    processed_in_batch = set()

    for item in records:
        if item.record_hash in processed_in_batch:
            skipped_count += 1
            continue
        processed_in_batch.add(item.record_hash)

        existing = existing_records.get(item.record_hash)

        if existing:
            # Check if prices changed (official government revision)
            if (
                existing.min_price == item.min_price and
                existing.max_price == item.max_price and
                existing.modal_price == item.modal_price
            ):
                # Identical record already ingested -> Skip duplicate
                skipped_count += 1
            else:
                # Price revision for the observation date
                existing.min_price = item.min_price
                existing.max_price = item.max_price
                existing.modal_price = item.modal_price
                existing.retrieval_timestamp = retrieval_time
                existing.updated_at = datetime.now(timezone.utc)
                updated_count += 1
        else:
            # New market record
            new_record = MarketPrice(
                state=item.state,
                district=item.district,
                market=item.market,
                commodity=item.commodity,
                variety=item.variety,
                arrival_date=item.arrival_date,
                min_price=item.min_price,
                max_price=item.max_price,
                modal_price=item.modal_price,
                price_unit=item.price_unit,
                source_state=item.source_state,
                source_district=item.source_district,
                source_market=item.source_market,
                source_commodity=item.source_commodity,
                source_variety=item.source_variety,
                record_hash=item.record_hash,
                retrieval_timestamp=retrieval_time,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc)
            )
            db.add(new_record)
            inserted_count += 1

    db.flush()
    return inserted_count, updated_count, skipped_count


def run_market_data_sync(
    db: Optional[Session] = None,
    client: Optional[DataGovClient] = None,
    states: Optional[List[str]] = None,
    commodity: Optional[str] = None,
    trigger_type: str = "manual"
) -> DataSyncLog:
    """
    Executes the 10-step synchronization sequence:
    1. Start synchronization
    2. Create a sync log
    3. Fetch government records
    4. Validate records
    5. Normalize valid records
    6. Detect duplicates
    7. Save valid records
    8. Save rejected records
    9. Update synchronization statistics
    10. Finish the sync log
    """
    should_close_db = False
    if db is None:
        db = SessionLocal()
        should_close_db = True

    target_states = states if states is not None else DEFAULT_FOCUS_STATES
    start_time = datetime.now(timezone.utc)

    # 1 & 2. Create sync log in running state
    sync_log = DataSyncLog(
        start_time=start_time,
        status="running",
        states_targeted=",".join(target_states),
        trigger_type=trigger_type,
    )
    db.add(sync_log)
    db.commit()
    db.refresh(sync_log)

    logger.info(f"Starting agricultural market data sync id={sync_log.sync_id} states={target_states}")

    try:
        # 3. Fetch government records
        fetch_result = fetch_configured_prices(
            client=client,
            states=target_states,
            commodity=commodity
        )
        sync_log.records_fetched = fetch_result.total_fetched

        # 4. Validate records
        val_summary = validate_records(fetch_result.records)
        sync_log.records_rejected = val_summary.total_rejected

        # 5. Normalize valid records
        normalized_items = normalize_records(val_summary.valid_records)

        # 6 & 7. Deduplicate & Save valid records
        inserted, updated, skipped = save_normalized_records(
            db=db,
            records=normalized_items,
            retrieval_time=fetch_result.fetch_timestamp
        )
        sync_log.records_inserted = inserted
        sync_log.records_updated = updated
        sync_log.records_skipped = skipped

        # 8. Save rejected records
        for rej in val_summary.rejected_records:
            rej_db = RejectedRecord(
                sync_log_id=sync_log.id,
                raw_record=json.dumps(rej.raw_record, ensure_ascii=False),
                rejection_reason=rej.rejection_reason,
                rejection_field=rej.rejection_field,
                rejection_timestamp=rej.timestamp,
                created_at=datetime.now(timezone.utc)
            )
            db.add(rej_db)

        # 9 & 10. Update synchronization statistics & finish
        sync_log.end_time = datetime.now(timezone.utc)

        # Compute status: success, partial, or failed
        if fetch_result.failed_states:
            if sync_log.records_inserted > 0 or sync_log.records_updated > 0 or sync_log.records_skipped > 0:
                sync_log.status = "partial"
                sync_log.error_details = f"Partial state failures: {json.dumps(fetch_result.failed_states)}"
            else:
                sync_log.status = "failed"
                sync_log.error_details = f"All state fetches failed: {json.dumps(fetch_result.failed_states)}"
        else:
            sync_log.status = "success"

        db.commit()
        db.refresh(sync_log)

        logger.info(
            f"Market sync complete: status={sync_log.status}, fetched={sync_log.records_fetched}, "
            f"inserted={sync_log.records_inserted}, updated={sync_log.records_updated}, "
            f"skipped={sync_log.records_skipped}, rejected={sync_log.records_rejected}"
        )
        return sync_log

    except Exception as exc:
        logger.exception(f"Fatal error during market data sync: {exc}")
        db.rollback()
        sync_log.end_time = datetime.now(timezone.utc)
        sync_log.status = "failed"
        sync_log.error_details = str(exc)
        db.commit()
        db.refresh(sync_log)
        return sync_log

    finally:
        if should_close_db:
            db.close()
