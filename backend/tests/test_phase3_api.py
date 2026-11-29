
from datetime import date, datetime, timedelta, timezone
import pytest

from app.models.market_price import MarketPrice, generate_market_record_hash
from app.models.data_sync import DataSyncLog
from app.models.prediction import PricePrediction
from app.api.v1.endpoints.states import list_states
from app.api.v1.endpoints.districts import list_districts
from app.api.v1.endpoints.markets import list_markets
from app.api.v1.endpoints.commodities import list_commodities
from app.api.v1.endpoints.prices import today_prices, price_history, compare_prices
from app.api.v1.endpoints.predictions import three_day_prediction
from app.api.v1.endpoints.insights import market_insights
from app.api.v1.endpoints.data_status import data_status
from app.api.v1.endpoints.sources import list_sources
from app.api.v1.endpoints.health import health_check


@pytest.fixture
def seed_market_data(db_session):
    """Seeds verified market prices spanning multiple days, states, and markets."""
    now = datetime.now(timezone.utc)
    day1 = now.date() - timedelta(days=2)
    day2 = now.date() - timedelta(days=1)
    day3 = now.date()

    records = [
        # Mandya Ragi: 3 historical days
        MarketPrice(
            state="Karnataka", district="Mandya", market="Mandya", commodity="Ragi (Finger Millet)",
            variety="Local", arrival_date=day1, min_price=3200, max_price=3600, modal_price=3400,
            price_unit="Rs/Quintal", record_hash=generate_market_record_hash("Karnataka", "Mandya", "Mandya", "Ragi (Finger Millet)", "Local", day1),
            retrieval_timestamp=now
        ),
        MarketPrice(
            state="Karnataka", district="Mandya", market="Mandya", commodity="Ragi (Finger Millet)",
            variety="Local", arrival_date=day2, min_price=3300, max_price=3700, modal_price=3500,
            price_unit="Rs/Quintal", record_hash=generate_market_record_hash("Karnataka", "Mandya", "Mandya", "Ragi (Finger Millet)", "Local", day2),
            retrieval_timestamp=now
        ),
        MarketPrice(
            state="Karnataka", district="Mandya", market="Mandya", commodity="Ragi (Finger Millet)",
            variety="Local", arrival_date=day3, min_price=3400, max_price=3850, modal_price=3650,
            price_unit="Rs/Quintal", record_hash=generate_market_record_hash("Karnataka", "Mandya", "Mandya", "Ragi (Finger Millet)", "Local", day3),
            retrieval_timestamp=now
        ),
        # Mysuru Ragi on day3: higher price (for comparison & insights)
        MarketPrice(
            state="Karnataka", district="Mysuru", market="Mysuru (Bandipalya)", commodity="Ragi (Finger Millet)",
            variety="Local", arrival_date=day3, min_price=3600, max_price=4100, modal_price=3900,
            price_unit="Rs/Quintal", record_hash=generate_market_record_hash("Karnataka", "Mysuru", "Mysuru (Bandipalya)", "Ragi (Finger Millet)", "Local", day3),
            retrieval_timestamp=now
        ),
        # Maharashtra Onion: Lasalgaon
        MarketPrice(
            state="Maharashtra", district="Nashik", market="Lasalgaon", commodity="Onion",
            variety="Red", arrival_date=day3, min_price=2800, max_price=3600, modal_price=3200,
            price_unit="Rs/Quintal", record_hash=generate_market_record_hash("Maharashtra", "Nashik", "Lasalgaon", "Onion", "Red", day3),
            retrieval_timestamp=now
        ),
        # Pune Onion on day3
        MarketPrice(
            state="Maharashtra", district="Pune", market="Pune", commodity="Onion",
            variety="Red", arrival_date=day3, min_price=2700, max_price=3400, modal_price=3100,
            price_unit="Rs/Quintal", record_hash=generate_market_record_hash("Maharashtra", "Pune", "Pune", "Onion", "Red", day3),
            retrieval_timestamp=now
        ),
    ]

    sync_log = DataSyncLog(
        start_time=now - timedelta(hours=1),
        end_time=now - timedelta(minutes=50),
        status="success",
        records_fetched=len(records),
        records_inserted=len(records),
        trigger_type="manual"
    )

    db_session.add_all(records)
    db_session.add(sync_log)
    db_session.commit()
    return {"day1": day1, "day2": day2, "day3": day3}


def test_states_endpoint(db_session, seed_market_data):
    res = list_states(db=db_session)
    assert res.success is True
    assert len(res.data) == 2
    state_names = [s.name for s in res.data]
    assert "Karnataka" in state_names
    assert "Maharashtra" in state_names

    kar = next(s for s in res.data if s.name == "Karnataka")
    assert kar.record_count == 4
    assert kar.market_count == 2


def test_districts_endpoint(db_session, seed_market_data):
    # All districts
    res_all = list_districts(state=None, db=db_session)
    assert res_all.success is True
    assert len(res_all.data) >= 3

    # Filtered by Karnataka
    res_kar = list_districts(state="Karnataka", db=db_session)
    assert res_kar.success is True
    assert all(d.state == "Karnataka" for d in res_kar.data)
    d_names = [d.name for d in res_kar.data]
    assert "Mandya" in d_names
    assert "Mysuru" in d_names


def test_markets_endpoint(db_session, seed_market_data):
    # Filter by district
    res_mandya = list_markets(state="Karnataka", district="Mandya", db=db_session)
    assert res_mandya.success is True
    assert len(res_mandya.data) == 1
    assert res_mandya.data[0].name == "Mandya"
    assert res_mandya.data[0].district == "Mandya"


def test_commodities_endpoint(db_session, seed_market_data):
    res = list_commodities(category=None, state=None, db=db_session)
    assert res.success is True
    assert len(res.data) == 2
    c_names = [c.name for c in res.data]
    assert "Ragi (Finger Millet)" in c_names
    assert "Onion" in c_names


def test_prices_today_endpoint(db_session, seed_market_data):
    # Retrieve latest observation
    res = today_prices(
        state="Karnataka",
        district=None,
        market=None,
        commodity="Ragi",
        variety=None,
        page=1,
        page_size=20,
        db=db_session
    )
    assert res.success is True
    assert len(res.data) == 2  # Mandya & Mysuru on day3
    assert res.meta.data_as_of == seed_market_data["day3"]
    assert res.meta.source == "AGMARKNET"

    for item in res.data:
        assert item.arrival_date == seed_market_data["day3"]
        assert item.modal_price > 0
        assert item.freshness_status == "fresh"


def test_prices_history_endpoint(db_session, seed_market_data):
    # History for Mandya Ragi (3 days seeded)
    res = price_history(
        commodity="Ragi (Finger Millet)",
        market="Mandya",
        days=3,
        db=db_session
    )
    assert res.success is True
    data = res.data
    assert data.status == "complete"
    assert data.records_found == 3
    assert len(data.history) == 3

    # Verify chronological order
    assert data.history[0].observation_date < data.history[-1].observation_date
    assert data.history[0].modal_price == 3400.0
    assert data.history[-1].modal_price == 3650.0


def test_prices_history_missing_days_preservation(db_session):
    # Seed 2 dates with a gap day in between
    d1 = date(2026, 11, 25)
    d3 = date(2026, 11, 27)  # 26th is missing

    db_session.add_all([
        MarketPrice(
            state="Karnataka", district="Mandya", market="Maddur", commodity="Maize",
            variety="Common", arrival_date=d1, min_price=2000, max_price=2200, modal_price=2100,
            record_hash=generate_market_record_hash("Karnataka", "Mandya", "Maddur", "Maize", "Common", d1),
            retrieval_timestamp=datetime.now(timezone.utc)
        ),
        MarketPrice(
            state="Karnataka", district="Mandya", market="Maddur", commodity="Maize",
            variety="Common", arrival_date=d3, min_price=2100, max_price=2300, modal_price=2200,
            record_hash=generate_market_record_hash("Karnataka", "Mandya", "Maddur", "Maize", "Common", d3),
            retrieval_timestamp=datetime.now(timezone.utc)
        ),
    ])
    db_session.commit()

    res = price_history(commodity="Maize", market="Maddur", days=2, db=db_session)
    assert res.success is True
    history = res.data.history
    assert len(history) == 3  # d1, d2 (missing), d3
    assert history[0].status == "recorded"
    assert history[1].status == "missing_day"
    assert history[1].modal_price is None  # Never fabricated!
    assert history[2].status == "recorded"


def test_prices_history_insufficient_records(db_session):
    # Only 1 record exists
    d = date(2026, 11, 28)
    db_session.add(
        MarketPrice(
            state="Karnataka", district="Kolar", market="Kolar", commodity="Garlic",
            variety="Local", arrival_date=d, min_price=8000, max_price=9000, modal_price=8500,
            record_hash=generate_market_record_hash("Karnataka", "Kolar", "Kolar", "Garlic", "Local", d),
            retrieval_timestamp=datetime.now(timezone.utc)
        )
    )
    db_session.commit()

    res = price_history(commodity="Garlic", market="Kolar", days=3, db=db_session)
    assert res.success is True
    assert res.data.status == "insufficient_history"


def test_prices_compare_endpoint(db_session, seed_market_data):
    # Compare Ragi across Mandya and Mysuru
    res = compare_prices(
        commodity="Ragi (Finger Millet)",
        sort_by="modal_price",
        order="desc",
        db=db_session
    )
    assert res.success is True
    assert len(res.data) == 2
    # Mysuru (3900) should appear before Mandya (3650)
    assert res.data[0].market == "Mysuru (Bandipalya)"
    assert res.data[0].modal_price == 3900.0
    assert res.data[1].market == "Mandya"
    assert res.data[1].modal_price == 3650.0

    # Ensure individual dates are clearly stated
    assert res.data[0].observation_date == seed_market_data["day3"]
    assert res.data[1].observation_date == seed_market_data["day3"]


def test_predictions_endpoint(db_session):
    today = date.today()
    target_d1 = today + timedelta(days=1)
    target_d2 = today + timedelta(days=2)
    target_d3 = today + timedelta(days=3)

    db_session.add_all([
        PricePrediction(
            commodity="Ragi (Finger Millet)", market="Mandya", district="Mandya", state="Karnataka",
            base_observation_date=today, predicted_date=target_d1, predicted_modal_price=3680,
            lower_bound=3550, upper_bound=3800, model_name="ARIMA-Agri-v1", model_evaluation_info="MAPE: 2.8%"
        ),
        PricePrediction(
            commodity="Ragi (Finger Millet)", market="Mandya", district="Mandya", state="Karnataka",
            base_observation_date=today, predicted_date=target_d2, predicted_modal_price=3710,
            lower_bound=3580, upper_bound=3840, model_name="ARIMA-Agri-v1", model_evaluation_info="MAPE: 2.8%"
        ),
        PricePrediction(
            commodity="Ragi (Finger Millet)", market="Mandya", district="Mandya", state="Karnataka",
            base_observation_date=today, predicted_date=target_d3, predicted_modal_price=3740,
            lower_bound=3600, upper_bound=3880, model_name="ARIMA-Agri-v1", model_evaluation_info="MAPE: 2.8%"
        ),
    ])
    db_session.commit()

    # Query prediction
    res = three_day_prediction(commodity="Ragi (Finger Millet)", market="Mandya", db=db_session)
    assert res.success is True
    data = res.data
    assert data.status == "active"
    assert data.model_name == "ARIMA-Agri-v1"
    assert len(data.forecasts) == 3
    assert data.forecasts[0].predicted_modal_price == 3680.0


def test_predictions_insufficient_data(db_session):
    # Request prediction for crop with no stored forecast
    res = three_day_prediction(commodity="NonExistentCrop", market="UnknownMandi", db=db_session)
    assert res.success is True
    assert res.data.status == "insufficient_data"
    assert len(res.data.forecasts) == 0


def test_insights_endpoint(db_session, seed_market_data):
    res = market_insights(commodity="Ragi (Finger Millet)", market="Mandya", db=db_session)
    assert res.success is True
    insights_list = res.data.insights
    assert len(insights_list) > 0

    types = [i.type for i in insights_list]
    # Price increased from 3400 to 3650
    assert "price_trend_increase" in types
    # Better alternative market in Mysuru (Bandipalya) at 3900 vs 3650
    assert "better_alternate_market" in types

    # Check supporting data numbers
    trend_ins = next(i for i in insights_list if i.type == "price_trend_increase")
    assert trend_ins.supporting_data["absolute_change"] == 250.0

    alt_ins = next(i for i in insights_list if i.type == "better_alternate_market")
    assert alt_ins.supporting_data["price_advantage"] == 250.0

    # Ensure financial advice disclaimer is present
    assert "do not constitute guaranteed financial or selling advice" in res.data.disclaimer.lower()


def test_data_status_endpoint(db_session, seed_market_data):
    res = data_status(db=db_session)
    assert res.success is True
    status_info = res.data
    assert status_info.total_records_ingested == 6
    assert status_info.latest_observation_date == seed_market_data["day3"]
    assert status_info.data_freshness == "fresh"
    assert status_info.source_status == "operational"


def test_sources_endpoint():
    res = list_sources()
    assert res.success is True
    assert len(res.data) >= 1
    agmarknet = res.data[0]
    assert "Agmarknet" in agmarknet.name
    assert agmarknet.is_real_time is False
    assert "periodic" in agmarknet.update_cadence.lower()


def test_health_check_database_resilience(db_session):
    # Normal health check
    res = health_check(db=db_session)
    assert res.status == "healthy"
    assert res.database["status"] == "connected"


def test_health_check_database_failure():
    # Simulate database connection failure
    class BrokenSession:
        bind = type("Bind", (), {"dialect": type("Dialect", (), {"name": "postgresql"})()})()
        def execute(self, *args, **kwargs):
            raise RuntimeError("Database connection refused")

    res = health_check(db=BrokenSession())
    assert res.status == "degraded"
    assert res.database["status"] == "error"
    assert res.database["connection"] == "failed"
    assert "Database connection refused" in res.database["error"]


def test_invalid_query_parameters_handling(db_session, seed_market_data):
    # Invalid sort_by / order gracefully falls back to modal_price / desc
    res = compare_prices(
        commodity="Ragi (Finger Millet)",
        state=None,
        district=None,
        variety=None,
        sort_by="invalid_column",
        order="invalid_order",
        page=1,
        page_size=20,
        db=db_session
    )
    assert res.success is True
    assert len(res.data) == 2
    assert res.data[0].modal_price >= res.data[1].modal_price
