"""
Tests for app.ml.forecasting.

All series here are SYNTHETIC test fixtures generated for logic checks. They are
never shown to farmers and never written to the database as real prices.
"""

from datetime import date, timedelta

import numpy as np
import pytest

from app.ml import forecasting as fc
from app.ml.forecasting import (
    MAX_LAG_SPAN_DAYS,
    MIN_OBSERVATIONS,
    STATUS_ACTIVE,
    STATUS_INSUFFICIENT,
    Observation,
    build_samples,
    chronological_split,
    describe_evaluation,
    generate_forecast,
    to_prediction_rows,
    validate_observations,
)

START = date(2026, 1, 1)


def daily_series(prices, start=START, skip=()):
    """Consecutive daily observations; days in `skip` (offsets) are left out entirely."""
    out = []
    for i, p in enumerate(prices):
        if i in skip:
            continue
        out.append(Observation(day=start + timedelta(days=i), price=float(p)))
    return out


def noisy_flat_series(n=120, seed=0):
    rng = np.random.default_rng(seed)
    return daily_series(3000 + rng.normal(0, 150, n))


# ---------- validation ----------

def test_rejects_duplicate_days():
    obs = [Observation(START, 100.0), Observation(START, 110.0)]
    with pytest.raises(ValueError, match="duplicate"):
        validate_observations(obs)


def test_rejects_non_positive_and_non_finite_prices():
    for bad in (0.0, -5.0, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="invalid modal price"):
            validate_observations([Observation(START, bad)])


def test_sorts_unordered_input():
    obs = [Observation(START + timedelta(days=2), 3.0), Observation(START, 1.0)]
    ordered = validate_observations(obs)
    assert [o.day for o in ordered] == [START, START + timedelta(days=2)]


# ---------- readiness ----------

def test_insufficient_when_too_few_observations():
    result = generate_forecast(daily_series(np.full(MIN_OBSERVATIONS - 1, 3000.0)))
    assert result.status == STATUS_INSUFFICIENT
    assert result.forecasts == []
    assert "required" in result.reason


# ---------- gaps are never filled ----------

def test_missing_target_day_never_becomes_a_sample():
    prices = np.full(60, 3000.0)
    obs = daily_series(prices, skip={30})  # day 30 was never reported
    missing_day = START + timedelta(days=30)
    samples = build_samples(obs)
    assert samples, "expected samples from a 60-day series"
    assert all(s.target_day != missing_day for s in samples)


def test_lag_window_spanning_a_long_gap_is_skipped():
    prices = np.linspace(3000, 3100, 120)
    obs = daily_series(prices, skip=set(range(20, 50)))  # 30-day hole in the middle
    for s in build_samples(obs):
        assert (s.base_day - s.window_start).days <= MAX_LAG_SPAN_DAYS


# ---------- leakage ----------

def test_chronological_split_has_no_leakage():
    samples = build_samples(noisy_flat_series(120))
    train, test, test_start = chronological_split(samples)
    assert train and test
    assert all(s.target_day < test_start for s in train), "a training target reaches into the test period"
    assert all(s.base_day >= test_start for s in test)
    assert max(s.base_day for s in train) < test_start


def test_no_training_on_future_targets_when_forecasting():
    # Time order is what matters: the test window must come after every training base.
    samples = build_samples(noisy_flat_series(120))
    train, test, _ = chronological_split(samples)
    assert max(s.target_day for s in train) < min(s.base_day for s in test)


# ---------- metric arithmetic (hand-computed) ----------

def test_metrics_match_hand_computation():
    actual = np.array([100.0, 110.0])
    predicted = np.array([90.0, 120.0])
    last = np.array([100.0, 100.0])
    m = fc._metrics(actual, predicted, last)
    assert m.mae == pytest.approx(10.0)
    assert m.rmse == pytest.approx(10.0)
    assert m.mape == pytest.approx((10 / 100 + 10 / 110) / 2 * 100)
    # Day 1: no change, skipped. Day 2: actual up, predicted up -> correct.
    assert m.directional_accuracy == pytest.approx(100.0)
    assert m.n_test == 2


def test_persistence_never_gets_direction_right():
    # Persistence predicts zero change, which can never match a non-zero actual change.
    actual = np.array([100.0, 120.0, 90.0])
    last = np.array([100.0, 100.0, 120.0])
    m = fc._metrics(actual, last.copy(), last)
    assert m.directional_accuracy == pytest.approx(0.0)


# ---------- baseline gating ----------

def test_constant_series_is_insufficient_because_nothing_beats_persistence():
    # Persistence is perfect on a constant price, so no model can strictly beat it.
    result = generate_forecast(daily_series(np.full(120, 3000.0)))
    assert result.status == STATUS_INSUFFICIENT
    assert "persistence" in result.reason
    assert result.forecasts == []


def test_noisy_series_produces_active_forecast_that_beats_baseline():
    result = generate_forecast(noisy_flat_series(120))
    assert result.status == STATUS_ACTIVE
    assert result.model_name in fc.CANDIDATE_MODELS
    chosen = result.evaluation[result.model_name].mae
    assert chosen < result.evaluation["persistence"].mae


def test_forecast_dates_are_the_next_three_calendar_days():
    obs = noisy_flat_series(120)
    result = generate_forecast(obs)
    assert result.status == STATUS_ACTIVE
    base = obs[-1].day
    assert result.base_observation_date == base
    assert [p.predicted_date for p in result.forecasts] == [base + timedelta(days=h) for h in (1, 2, 3)]


def test_forecasts_are_finite_and_positive():
    result = generate_forecast(noisy_flat_series(120))
    assert result.status == STATUS_ACTIVE
    for p in result.forecasts:
        assert np.isfinite(p.predicted_modal_price)
        assert p.predicted_modal_price > 0


def test_same_input_gives_same_forecast():
    a = generate_forecast(noisy_flat_series(120))
    b = generate_forecast(noisy_flat_series(120))
    assert [p.predicted_modal_price for p in a.forecasts] == [p.predicted_modal_price for p in b.forecasts]


# ---------- persistence adapter ----------

def test_no_prediction_rows_for_insufficient_result():
    result = generate_forecast(daily_series(np.full(120, 3000.0)))
    rows = to_prediction_rows(result, commodity="Ragi", market="Mandya", district="Mandya", state="Karnataka")
    assert rows == []


def test_prediction_rows_match_price_predictions_columns():
    result = generate_forecast(noisy_flat_series(120))
    rows = to_prediction_rows(result, commodity="Ragi", market="Mandya", district="Mandya", state="Karnataka")
    assert len(rows) == 3
    expected_keys = {
        "commodity", "market", "district", "state", "base_observation_date",
        "predicted_date", "predicted_modal_price", "lower_bound", "upper_bound",
        "confidence_score", "model_name", "model_evaluation_info", "status",
    }
    for row in rows:
        assert set(row) == expected_keys
        assert row["lower_bound"] is None and row["upper_bound"] is None  # no unjustified intervals
        assert row["status"] == STATUS_ACTIVE


def test_evaluation_string_fits_column_limit():
    result = generate_forecast(noisy_flat_series(120))
    assert len(describe_evaluation(result)) <= 255
