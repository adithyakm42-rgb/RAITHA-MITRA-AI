"""
Three-day price forecasting engine.

This module is pure computation. It takes validated, observed modal prices and
returns a ForecastResult. It does not touch the database or the network; the
caller decides how to persist the result (see to_prediction_rows).

Rules enforced here, matching the project specification:

- Only observed prices are used. Missing days are never filled or interpolated,
  and a missing target day never becomes a training sample.
- Splitting is chronological. Training targets must all fall before the first
  test base date, so no test information leaks into training.
- A model is published only if it beats the persistence baseline (predict the
  last observed price) on held-out data.
- If no model qualifies, the status is 'insufficient_data'. No fallback forecast
  is invented.
- Prediction intervals are not produced. The held-out window is too small to
  justify them statistically, so lower_bound/upper_bound stay empty.

Thresholds are starting values. They must be calibrated against real
data.gov.in history before production use.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Iterable

import numpy as np
from sklearn.ensemble import RandomForestRegressor

HORIZONS: tuple[int, ...] = (1, 2, 3)
N_LAGS = 7                  # observed prices in each feature window
MA_WINDOW = 3               # moving-average baseline window
MAX_LAG_SPAN_DAYS = 21      # a window must cover at most this many calendar days
MIN_OBSERVATIONS = 40       # readiness threshold: observed days required
MIN_SPLIT_SAMPLES = 10      # minimum training and test samples
TRAIN_FRACTION = 0.8
RANDOM_STATE = 42

STATUS_ACTIVE = "active"
STATUS_INSUFFICIENT = "insufficient_data"

BASELINE_NAME = "persistence"
CANDIDATE_MODELS = ("random_forest", "moving_average")


@dataclass(frozen=True)
class Observation:
    """One observed modal price. The price is Rs/Quintal as published by the source."""

    day: date
    price: float


@dataclass(frozen=True)
class Metrics:
    mae: float
    rmse: float
    mape: float | None                 # percent; None if undefined
    directional_accuracy: float | None  # percent of days where direction was right
    n_test: int


@dataclass(frozen=True)
class ForecastPoint:
    predicted_date: date
    predicted_modal_price: float


@dataclass(frozen=True)
class _Sample:
    base_day: date
    window_start: date
    horizon: int
    target_day: date
    features: tuple[float, ...]
    target: float
    persistence: float
    moving_average: float


@dataclass
class ForecastResult:
    status: str
    reason: str
    base_observation_date: date | None = None
    model_name: str | None = None
    forecasts: list[ForecastPoint] = field(default_factory=list)
    evaluation: dict[str, Metrics] = field(default_factory=dict)


def validate_observations(observations: Iterable[Observation]) -> list[Observation]:
    """Sort by date and reject data that would silently corrupt the model."""
    ordered = sorted(observations, key=lambda o: o.day)
    seen: set[date] = set()
    for o in ordered:
        if not isinstance(o.day, date) or isinstance(o.day, datetime):
            raise ValueError(f"observation day must be a date, got {type(o.day).__name__}")
        if o.day in seen:
            raise ValueError(f"duplicate observation for {o.day.isoformat()}")
        seen.add(o.day)
        if o.price is None or not math.isfinite(o.price) or o.price <= 0:
            raise ValueError(f"invalid modal price on {o.day.isoformat()}: {o.price!r}")
    return ordered


def _window(obs: list[Observation], i: int) -> tuple[list[float], float, float, date] | None:
    """
    Features ending at observation i, built from the N_LAGS observations up to and
    including i. Returns None if the window is too short or spans too many days.
    """
    if i < N_LAGS - 1:
        return None
    window = obs[i - N_LAGS + 1 : i + 1]
    span = (window[-1].day - window[0].day).days
    if span > MAX_LAG_SPAN_DAYS:
        return None
    recent = [o.price for o in reversed(window)]  # most recent first
    ma = float(np.mean(recent[:MA_WINDOW]))
    mean_all = float(np.mean(recent))
    return recent, ma, mean_all, window[0].day


def _feature_vector(recent: list[float], ma: float, mean_all: float, horizon: int, target_day: date) -> tuple[float, ...]:
    return tuple(recent) + (ma, mean_all, float(horizon), float(target_day.weekday()))


def build_samples(obs: list[Observation]) -> list[_Sample]:
    """One sample per (base day, horizon) where the target day was actually observed."""
    price_by_day = {o.day: o.price for o in obs}
    samples: list[_Sample] = []
    for i, base in enumerate(obs):
        win = _window(obs, i)
        if win is None:
            continue
        recent, ma, mean_all, window_start = win
        for h in HORIZONS:
            target_day = base.day + timedelta(days=h)
            if target_day not in price_by_day:
                continue  # never invent a target
            samples.append(
                _Sample(
                    base_day=base.day,
                    window_start=window_start,
                    horizon=h,
                    target_day=target_day,
                    features=_feature_vector(recent, ma, mean_all, h, target_day),
                    target=price_by_day[target_day],
                    persistence=recent[0],
                    moving_average=ma,
                )
            )
    return samples


def chronological_split(samples: list[_Sample]) -> tuple[list[_Sample], list[_Sample], date | None]:
    """
    Split by base date. Training keeps only samples whose target falls before the
    test period starts, so no training target overlaps the test window.
    """
    base_days = sorted({s.base_day for s in samples})
    if not base_days:
        return [], [], None
    test_start = base_days[int(len(base_days) * TRAIN_FRACTION)]
    train = [s for s in samples if s.target_day < test_start]
    test = [s for s in samples if s.base_day >= test_start]
    return train, test, test_start


def _metrics(actual: np.ndarray, predicted: np.ndarray, last: np.ndarray) -> Metrics:
    err = predicted - actual
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mape = float(np.mean(np.abs(err) / actual) * 100)  # prices are validated > 0

    actual_change = actual - last
    pred_change = predicted - last
    moving = actual_change != 0
    if moving.any():
        da = float(np.mean(np.sign(actual_change[moving]) == np.sign(pred_change[moving])) * 100)
    else:
        da = None
    return Metrics(mae=mae, rmse=rmse, mape=mape, directional_accuracy=da, n_test=int(len(actual)))


def _insufficient(reason: str, evaluation: dict[str, Metrics] | None = None) -> ForecastResult:
    return ForecastResult(status=STATUS_INSUFFICIENT, reason=reason, evaluation=evaluation or {})


def _new_model() -> RandomForestRegressor:
    return RandomForestRegressor(n_estimators=200, min_samples_leaf=2, random_state=RANDOM_STATE)


def generate_forecast(observations: Iterable[Observation]) -> ForecastResult:
    """Evaluate candidates on held-out data and return a forecast only if one beats the baseline."""
    obs = validate_observations(observations)
    if len(obs) < MIN_OBSERVATIONS:
        return _insufficient(f"only {len(obs)} observed days; {MIN_OBSERVATIONS} required")

    samples = build_samples(obs)
    train, test, _ = chronological_split(samples)
    if len(train) < MIN_SPLIT_SAMPLES or len(test) < MIN_SPLIT_SAMPLES:
        return _insufficient(
            f"not enough usable samples (train={len(train)}, test={len(test)}; "
            f"{MIN_SPLIT_SAMPLES} each required)"
        )

    actual = np.array([s.target for s in test])
    last = np.array([s.persistence for s in test])

    evaluation: dict[str, Metrics] = {
        BASELINE_NAME: _metrics(actual, last, last),
        "moving_average": _metrics(actual, np.array([s.moving_average for s in test]), last),
    }

    model = _new_model()
    model.fit(
        np.array([s.features for s in train]),
        np.array([s.target for s in train]),
    )
    rf_pred = model.predict(np.array([s.features for s in test]))
    evaluation["random_forest"] = _metrics(actual, rf_pred, last)

    best = min(CANDIDATE_MODELS, key=lambda name: evaluation[name].mae)
    if not evaluation[best].mae < evaluation[BASELINE_NAME].mae:
        return _insufficient(
            "no model beat the persistence baseline on held-out data",
            evaluation=evaluation,
        )

    latest_index = len(obs) - 1
    win = _window(obs, latest_index)
    if win is None:
        return _insufficient("latest observation window is too sparse to forecast", evaluation=evaluation)
    recent, ma, mean_all, _ = win
    latest = obs[latest_index]

    if best == "random_forest":
        # Refit on every usable sample, then predict from the latest observed window.
        model = _new_model()
        model.fit(
            np.array([s.features for s in samples]),
            np.array([s.target for s in samples]),
        )

    forecasts: list[ForecastPoint] = []
    for h in HORIZONS:
        target_day = latest.day + timedelta(days=h)
        if best == "random_forest":
            x = np.array([_feature_vector(recent, ma, mean_all, h, target_day)])
            value = float(model.predict(x)[0])
        else:
            value = ma  # moving-average forecast is flat across the horizon
        forecasts.append(ForecastPoint(predicted_date=target_day, predicted_modal_price=round(value, 2)))

    return ForecastResult(
        status=STATUS_ACTIVE,
        reason="ok",
        base_observation_date=latest.day,
        model_name=best,
        forecasts=forecasts,
        evaluation=evaluation,
    )


def describe_evaluation(result: ForecastResult) -> str:
    """Short evaluation string for model_evaluation_info (column limit is 255 chars)."""
    if result.model_name is None or result.model_name not in result.evaluation:
        return ""
    best = result.evaluation[result.model_name]
    base = result.evaluation[BASELINE_NAME]
    text = (
        f"{result.model_name}: MAE {best.mae:.1f} vs persistence {base.mae:.1f} Rs/Quintal "
        f"on {best.n_test} held-out forecasts"
    )
    return text[:255]


def to_prediction_rows(
    result: ForecastResult,
    *,
    commodity: str,
    market: str,
    district: str,
    state: str,
) -> list[dict]:
    """
    Convert a result into rows matching the price_predictions table columns.
    Returns no rows unless the forecast is active, so nothing is stored
    for insufficient data.
    """
    if result.status != STATUS_ACTIVE or result.base_observation_date is None:
        return []
    info = describe_evaluation(result)
    model_label = f"agri-forecast/{result.model_name}"
    return [
        {
            "commodity": commodity,
            "market": market,
            "district": district,
            "state": state,
            "base_observation_date": result.base_observation_date,
            "predicted_date": point.predicted_date,
            "predicted_modal_price": point.predicted_modal_price,
            "lower_bound": None,
            "upper_bound": None,
            "confidence_score": None,
            "model_name": model_label,
            "model_evaluation_info": info,
            "status": STATUS_ACTIVE,
        }
        for point in result.forecasts
    ]
