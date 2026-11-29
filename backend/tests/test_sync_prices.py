import json
from pathlib import Path
from datetime import date
import pytest
import httpx

from app.models.market_price import MarketPrice
from app.models.data_sync import DataSyncLog, RejectedRecord
from app.integrations.data_gov_client import DataGovClient
from app.pipelines.sync_prices import run_market_data_sync

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def mock_client():
    with open(FIXTURES_DIR / "sample_data_gov_response.json", "r", encoding="utf-8") as f:
        payload = json.load(f)

    def mock_handler(request: httpx.Request):
        return httpx.Response(200, json=payload)

    transport = httpx.MockTransport(mock_handler)
    return DataGovClient(api_key="test_api_key", transport=transport)


def test_full_synchronization_lifecycle(db_session, mock_client):
    # Initial synchronization
    sync_log = run_market_data_sync(
        db=db_session,
        client=mock_client,
        states=["Karnataka"],
        trigger_type="manual"
    )

    assert sync_log.status == "success"
    assert sync_log.records_fetched == 5
    assert sync_log.records_inserted == 5
    assert sync_log.records_updated == 0
    assert sync_log.records_skipped == 0
    assert sync_log.records_rejected == 0
    assert sync_log.end_time is not None

    # Verify records in database
    db_prices = db_session.query(MarketPrice).all()
    assert len(db_prices) == 5
    assert any(p.commodity == "Ragi (Finger Millet)" and p.district == "Mandya" for p in db_prices)
    assert any(p.commodity == "Onion" and p.district == "Nashik" for p in db_prices)

    # Verify timestamps: government arrival date vs system retrieval timestamp
    first_record = db_prices[0]
    assert first_record.arrival_date == date(2026, 11, 28)
    assert first_record.retrieval_timestamp is not None
    assert first_record.record_hash is not None


def test_repeated_synchronization_prevents_duplicates(db_session, mock_client):
    # Run 1: First sync
    sync_1 = run_market_data_sync(db=db_session, client=mock_client, states=["Karnataka"])
    assert sync_1.records_inserted == 5
    assert sync_1.records_skipped == 0

    # Run 2: Second sync with identical data
    sync_2 = run_market_data_sync(db=db_session, client=mock_client, states=["Karnataka"])
    assert sync_2.status == "success"
    assert sync_2.records_inserted == 0  # Zero new insertions
    assert sync_2.records_skipped == 5   # All 5 recognized as duplicates and skipped

    # Database count must still be exactly 5 (no duplicates)
    total_count = db_session.query(MarketPrice).count()
    assert total_count == 5


def test_price_revision_updates_without_duplication(db_session):
    # Initial payload
    init_payload = {
        "count": 1, "total": 1,
        "records": [{
            "state": "Karnataka",
            "district": "Mandya",
            "market": "Mandya",
            "commodity": "Ragi",
            "variety": "Local",
            "arrival_date": "28/11/2026",
            "min_price": "3200",
            "max_price": "3600",
            "modal_price": "3400"
        }]
    }

    # Revised payload with updated prices for the same day
    revised_payload = {
        "count": 1, "total": 1,
        "records": [{
            "state": "Karnataka",
            "district": "Mandya",
            "market": "Mandya",
            "commodity": "Ragi",
            "variety": "Local",
            "arrival_date": "28/11/2026",
            "min_price": "3300",
            "max_price": "3750",
            "modal_price": "3550"
        }]
    }

    # Ingest initial
    transport1 = httpx.MockTransport(lambda req: httpx.Response(200, json=init_payload))
    client1 = DataGovClient(api_key="k", transport=transport1)
    sync1 = run_market_data_sync(db=db_session, client=client1, states=["Karnataka"])
    assert sync1.records_inserted == 1

    # Ingest revised
    transport2 = httpx.MockTransport(lambda req: httpx.Response(200, json=revised_payload))
    client2 = DataGovClient(api_key="k", transport=transport2)
    sync2 = run_market_data_sync(db=db_session, client=client2, states=["Karnataka"])
    assert sync2.records_inserted == 0
    assert sync2.records_updated == 1
    assert sync2.records_skipped == 0

    # Ensure total row count is still 1 and prices were updated
    records = db_session.query(MarketPrice).all()
    assert len(records) == 1
    assert records[0].modal_price == 3550.0


def test_rejected_records_persistence_and_logging(db_session):
    with open(FIXTURES_DIR / "sample_invalid_prices.json", "r", encoding="utf-8") as f:
        invalid_list = json.load(f)

    invalid_payload = {
        "count": len(invalid_list),
        "total": len(invalid_list),
        "records": invalid_list
    }

    transport = httpx.MockTransport(lambda req: httpx.Response(200, json=invalid_payload))
    client = DataGovClient(api_key="k", transport=transport)

    sync = run_market_data_sync(db=db_session, client=client, states=["Karnataka"])
    assert sync.records_inserted == 0
    assert sync.records_rejected == 5

    # Check rejected records stored in database
    rejected_in_db = db_session.query(RejectedRecord).filter_by(sync_log_id=sync.id).all()
    assert len(rejected_in_db) == 5
    assert any("negative_or_zero_price" in r.rejection_reason for r in rejected_in_db)
    assert any("min_price_exceeds_max_price" in r.rejection_reason for r in rejected_in_db)


def test_partial_state_synchronization_failure(db_session):
    # State 1 (Karnataka) succeeds, State 2 (Maharashtra) fails
    with open(FIXTURES_DIR / "sample_data_gov_response.json", "r", encoding="utf-8") as f:
        payload = json.load(f)

    def mock_handler(request: httpx.Request):
        if "filters%5Bstate%5D=Maharashtra" in str(request.url):
            return httpx.Response(500, text="Internal Server Error")
        return httpx.Response(200, json=payload)

    transport = httpx.MockTransport(mock_handler)
    client = DataGovClient(api_key="k", max_retries=1, transport=transport)

    sync = run_market_data_sync(
        db=db_session,
        client=client,
        states=["Karnataka", "Maharashtra"]
    )

    assert sync.status == "partial"
    assert sync.records_inserted > 0
    assert "Maharashtra" in sync.error_details
