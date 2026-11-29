from datetime import date
from app.api.v1.endpoints.crops import create_crop, get_crops
from app.api.v1.endpoints.market import (
    create_market_price,
    get_market_prices,
    create_legacy_price,
    get_legacy_market_prices,
    get_sync_logs,
)
from app.schemas.crop import CropCreate
from app.schemas.market import MarketPriceCreate


def test_crops_endpoint_workflow(db_session):
    # 1. Register crop
    crop_in = CropCreate(
        name_en="Finger Millet (Ragi)",
        name_kn="ರಾಗಿ",
        category="Millet",
        season="Kharif",
        ideal_soil="Red sandy loam"
    )
    created_crop = create_crop(crop_in=crop_in, db=db_session)
    assert created_crop.id is not None
    assert created_crop.name_kn == "ರಾಗಿ"

    # 2. Query crops
    all_crops = get_crops(category=None, db=db_session)
    assert len(all_crops) >= 1
    assert any(c.name_en == "Finger Millet (Ragi)" for c in all_crops)

    # 3. Filter by category
    millet_crops = get_crops(category="Millet", db=db_session)
    assert len(millet_crops) >= 1
    assert all(c.category == "Millet" for c in millet_crops)


def test_phase2_government_market_prices_endpoint(db_session):
    # Create validated government price
    today = date.today()
    price_in = MarketPriceCreate(
        state="Karnataka",
        district="Mandya",
        market="Mandya",
        commodity="Ragi (Finger Millet)",
        variety="Local",
        arrival_date=today,
        min_price=3300.0,
        max_price=3800.0,
        modal_price=3600.0,
        price_unit="Rs/Quintal"
    )
    created = create_market_price(record_in=price_in, db=db_session)
    assert created.id is not None
    assert created.record_hash is not None
    assert created.commodity == "Ragi (Finger Millet)"
    assert created.freshness_status == "fresh"

    # Query with state and commodity filters
    res = get_market_prices(
        state="Karnataka",
        district="Mandya",
        commodity="Ragi",
        market=None,
        db=db_session
    )
    assert len(res) == 1
    assert res[0].market == "Mandya"
    assert res[0].modal_price == 3600.0

    # Query sync logs endpoint
    logs = get_sync_logs(db=db_session)
    assert isinstance(logs, list)


def test_market_price_strict_mock_isolation(db_session):
    # Strict compliance test: Real prices vs clearly marked mock prices
    today = date.today()

    # Create real verified market record
    real_payload = {
        "commodity_name_en": "Ragi",
        "commodity_name_kn": "ರಾಗಿ",
        "market_center": "APMC Mandya",
        "district": "Mandya",
        "min_price": 3300.0,
        "max_price": 3800.0,
        "modal_price": 3550.0,
        "price_date": today,
        "source": "Agmarknet / Karnataka APMC",
        "is_verified": True,
        "is_mock": False
    }
    create_legacy_price(record_in=real_payload, db=db_session)

    # Create synthetic mock record (for UI dev testing only)
    mock_payload = {
        "commodity_name_en": "Mock Paddy",
        "commodity_name_kn": "ಅಣಕು ಭತ್ತ",
        "market_center": "Mock Mandi",
        "district": "Virtual District",
        "min_price": 1500.0,
        "max_price": 1700.0,
        "modal_price": 1600.0,
        "price_date": today,
        "source": "DEV_UI_MOCK",
        "is_verified": False,
        "is_mock": True
    }
    create_legacy_price(record_in=mock_payload, db=db_session)

    # Default query: strictly verified real prices only
    default_prices = get_legacy_market_prices(
        district=None,
        commodity=None,
        only_verified=True,
        include_mock=False,
        db=db_session
    )
    assert len(default_prices) == 1
    assert default_prices[0].is_mock is False
    assert default_prices[0].commodity_name_en == "Ragi"
    assert default_prices[0].is_verified is True

    # District filter query
    mandya_prices = get_legacy_market_prices(
        district="Mandya",
        commodity=None,
        only_verified=True,
        include_mock=False,
        db=db_session
    )
    assert len(mandya_prices) == 1
    assert mandya_prices[0].district == "Mandya"

    # Query with include_mock=True (UI dev mode only)
    dev_prices = get_legacy_market_prices(
        district=None,
        commodity=None,
        only_verified=False,
        include_mock=True,
        db=db_session
    )
    assert len(dev_prices) == 2
    assert any(p.is_mock is True for p in dev_prices)
