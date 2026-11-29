from datetime import date
from app.models.farmer import Farmer
from app.models.crop import Crop
from app.models.market_price import MarketPriceRecord


def test_farmer_model_creation(db_session):
    farmer = Farmer(
        phone_number="+919876543210",
        full_name="Kempanna Gowda",
        preferred_language="kn",
        district="Mandya",
        taluk="Maddur",
        village="Shivapura"
    )
    db_session.add(farmer)
    db_session.commit()
    db_session.refresh(farmer)

    assert farmer.id is not None
    assert farmer.full_name == "Kempanna Gowda"
    assert farmer.preferred_language == "kn"
    assert farmer.created_at is not None


def test_crop_model_creation(db_session):
    crop = Crop(
        name_en="Finger Millet (Ragi)",
        name_kn="ರಾಗಿ",
        category="Millet",
        season="Kharif",
        ideal_soil="Red sandy loam"
    )
    db_session.add(crop)
    db_session.commit()
    db_session.refresh(crop)

    assert crop.id is not None
    assert crop.name_kn == "ರಾಗಿ"


def test_market_price_mock_flagging(db_session):
    # Rule: Mock data must be clearly flagged and differentiated from real prices
    real_price = MarketPriceRecord(
        commodity_name_en="Ragi",
        commodity_name_kn="ರಾಗಿ",
        market_center="APMC Mandya",
        district="Mandya",
        min_price=3200.0,
        max_price=3650.0,
        modal_price=3450.0,
        price_date=date.today(),
        source="Karnataka State Agricultural Marketing Board",
        is_verified=True,
        is_mock=False
    )
    mock_price = MarketPriceRecord(
        commodity_name_en="Demo Ragi (Simulated)",
        commodity_name_kn="ಪ್ರಾತ್ಯಕ್ಷಿಕೆ ರಾಗಿ",
        market_center="Simulation APMC",
        district="Demo District",
        min_price=1000.0,
        max_price=1200.0,
        modal_price=1100.0,
        price_date=date.today(),
        source="MOCK_GENERATOR",
        is_verified=False,
        is_mock=True
    )
    db_session.add_all([real_price, mock_price])
    db_session.commit()

    # Query only verified non-mock records
    verified = db_session.query(MarketPriceRecord).filter(
        MarketPriceRecord.is_verified == True,
        MarketPriceRecord.is_mock == False
    ).all()

    assert len(verified) == 1
    assert verified[0].is_mock is False
    assert verified[0].market_center == "APMC Mandya"
