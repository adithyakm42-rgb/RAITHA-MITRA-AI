from datetime import date
from app.pipelines.validate_prices import ValidatedPriceRecord
from app.pipelines.normalize_prices import (
    normalize_single_record,
    normalize_records,
    normalize_state_name,
    normalize_district_name,
    normalize_market_name,
    normalize_commodity_name,
    normalize_variety_name,
    normalize_unit_and_prices,
)


def test_state_name_normalization():
    assert normalize_state_name("karnataka") == "Karnataka"
    assert normalize_state_name("KARNATAKA") == "Karnataka"
    assert normalize_state_name("karnatka") == "Karnataka"
    assert normalize_state_name("maharashtra") == "Maharashtra"
    assert normalize_state_name("mh") == "Maharashtra"
    assert normalize_state_name("punjab") == "Punjab"


def test_district_name_normalization():
    assert normalize_district_name("mysore") == "Mysuru"
    assert normalize_district_name("poona") == "Pune"
    assert normalize_district_name("nasik") == "Nashik"
    assert normalize_district_name("belgaum") == "Belagavi"
    assert normalize_district_name("gulbarga") == "Kalaburagi"
    assert normalize_district_name("shimoga") == "Shivamogga"


def test_market_aliases_normalization():
    assert normalize_market_name("apmc mandya") == "Mandya"
    assert normalize_market_name("mandya(main)") == "Mandya"
    assert normalize_market_name("lasalgaon(niphad)") == "Lasalgaon"
    assert normalize_market_name("kolar mandi") == "Kolar"


def test_commodity_normalization():
    assert normalize_commodity_name("ragi") == "Ragi (Finger Millet)"
    assert normalize_commodity_name("paddy(dhan)(common)") == "Paddy (Common)"
    assert normalize_commodity_name("pyaz") == "Onion"
    assert normalize_commodity_name("tamatar") == "Tomato"


def test_variety_preservation_rule():
    # Varieties must never be merged without explicit domain distinction
    assert normalize_variety_name("Local") == "Local"
    assert normalize_variety_name("Hybrid") == "Hybrid"
    assert normalize_variety_name("Sona Masuri") == "Sona Masuri"
    assert normalize_variety_name("other") == "Normal"
    assert normalize_variety_name(None) == "Normal"


def test_unit_and_price_conversion():
    # Standard Quintal
    min_p, max_p, modal_p, unit = normalize_unit_and_prices(3000, 3500, 3200, "Rs/Quintal")
    assert min_p == 3000.0
    assert max_p == 3500.0
    assert modal_p == 3200.0
    assert unit == "Rs/Quintal"

    # Per Kg mathematically converted to Quintal (1 Quintal = 100 Kg)
    min_k, max_k, modal_k, unit_k = normalize_unit_and_prices(30, 35, 32, "Rs/Kg")
    assert min_k == 3000.0
    assert max_k == 3500.0
    assert modal_k == 3200.0
    assert unit_k == "Rs/Quintal"


def test_normalize_single_record_with_audit_trail():
    raw_source = {
        "state": "karnataka",
        "district": "mysore",
        "market": "Mysore (Bandipalya)",
        "commodity": "ragi",
        "variety": "Local",
        "arrival_date": "28/11/2026",
        "min_price": 3200,
        "max_price": 3600,
        "modal_price": 3400
    }
    validated = ValidatedPriceRecord(
        state="karnataka",
        district="mysore",
        market="Mysore (Bandipalya)",
        commodity="ragi",
        variety="Local",
        arrival_date=date(2026, 11, 28),
        min_price=3200.0,
        max_price=3600.0,
        modal_price=3400.0,
        price_unit="Rs/Quintal",
        raw_source=raw_source
    )

    norm = normalize_single_record(validated)

    # Normalized fields
    assert norm.state == "Karnataka"
    assert norm.district == "Mysuru"
    assert norm.commodity == "Ragi (Finger Millet)"
    assert norm.market == "Mysuru (Bandipalya)"
    assert norm.variety == "Local"

    # Audit traceability: original source values kept untouched
    assert norm.source_state == "karnataka"
    assert norm.source_district == "mysore"
    assert norm.source_commodity == "ragi"

    # Hash presence
    assert len(norm.record_hash) == 64
