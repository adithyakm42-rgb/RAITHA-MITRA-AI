import json
from pathlib import Path
from datetime import date
import pytest

from app.pipelines.validate_prices import (
    validate_records,
    validate_single_record,
    parse_arrival_date,
    parse_numeric_price,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def valid_records_data():
    with open(FIXTURES_DIR / "sample_data_gov_response.json", "r", encoding="utf-8") as f:
        return json.load(f)["records"]


@pytest.fixture
def invalid_records_data():
    with open(FIXTURES_DIR / "sample_invalid_prices.json", "r", encoding="utf-8") as f:
        return json.load(f)


def test_validate_clean_records(valid_records_data):
    summary = validate_records(valid_records_data)
    assert summary.total_processed == 5
    assert summary.total_valid == 5
    assert summary.total_rejected == 0
    assert len(summary.valid_records) == 5

    first = summary.valid_records[0]
    assert first.state == "Karnataka"
    assert first.min_price == 3300.0
    assert first.max_price == 3800.0
    assert first.modal_price == 3600.0
    assert first.arrival_date == date(2026, 11, 28)


def test_validate_invalid_records_fixture(invalid_records_data):
    summary = validate_records(invalid_records_data)
    assert summary.total_processed == 5
    assert summary.total_valid == 0
    assert summary.total_rejected == 5

    reasons = [r.rejection_reason for r in summary.rejected_records]
    assert any("negative_or_zero_price" in r for r in reasons)
    assert any("min_price_exceeds_max_price" in r for r in reasons)
    assert any("modal_price_out_of_range" in r for r in reasons)
    assert any("unparseable_date_format" in r for r in reasons)
    assert any("missing_required_field_commodity" in r for r in reasons)

    # Verify original source record is preserved completely
    for rejected in summary.rejected_records:
        assert isinstance(rejected.raw_record, dict)
        assert len(rejected.raw_record) > 0


def test_parse_arrival_date():
    parsed, err = parse_arrival_date("28/11/2026")
    assert err is None
    assert parsed == date(2026, 11, 28)

    parsed_iso, err_iso = parse_arrival_date("2026-11-28")
    assert err_iso is None
    assert parsed_iso == date(2026, 11, 28)

    _, bad_err = parse_arrival_date("not-a-date")
    assert bad_err is not None

    _, empty_err = parse_arrival_date("")
    assert empty_err == "empty_date_string"


def test_parse_numeric_price():
    val, err = parse_numeric_price("3500.50")
    assert err is None
    assert val == 3500.50

    val_currency, err_curr = parse_numeric_price("₹ 4,200")
    assert err_curr is None
    assert val_currency == 4200.0

    _, neg_err = parse_numeric_price("-100")
    assert neg_err == "negative_or_zero_price"

    _, zero_err = parse_numeric_price("0")
    assert zero_err == "negative_or_zero_price"

    _, str_err = parse_numeric_price("invalid_number")
    assert "invalid_numeric_value" in str_err
