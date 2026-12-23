import numpy as np
import pytest

from fverify import (
    clean_series,
    contingency_scores,
    continuous_scores,
    monthly_climatology,
    skill_score,
    synthetic_station,
    trend_per_decade,
)


def test_continuous_scores_by_hand():
    s = continuous_scores([2, 4, 6], [1, 4, 8])
    assert s["bias"] == pytest.approx(-1 / 3)
    assert s["mae"] == pytest.approx(1.0)
    assert s["rmse"] == pytest.approx(np.sqrt(5 / 3))


def test_nan_pairs_are_ignored():
    s = continuous_scores([1, np.nan, 3, 5], [1, 2, np.nan, 4])
    assert s["n"] == 2


def test_contingency_table_by_hand():
    f = [1] * 50 + [1] * 20 + [0] * 10 + [0] * 120
    o = [1] * 50 + [0] * 20 + [1] * 10 + [0] * 120
    s = contingency_scores(f, o)
    assert (s["hits"], s["false_alarms"], s["misses"], s["correct_negatives"]) == (50, 20, 10, 120)
    assert s["pod"] == pytest.approx(50 / 60) and s["far"] == pytest.approx(20 / 70)
    assert s["csi"] == pytest.approx(50 / 80)
    a_r = 70 * 60 / 200
    assert s["ets"] == pytest.approx((50 - a_r) / (80 - a_r))


def test_perfect_and_random_skill():
    o = np.sin(np.linspace(0, 10, 200))
    ref = np.zeros_like(o)
    assert skill_score(o, ref, o) == pytest.approx(1.0)
    assert skill_score(ref, ref, o) == pytest.approx(0.0)


def test_cleaning_codes_range_and_gaps():
    x = [20, 21, -99.9, 23, 24, 75, 26, -99.9, -99.9, -99.9, 30]
    y, rep = clean_series(x, max_gap=2)
    assert rep["missing_codes"] == 4 and rep["out_of_range"] == 1
    assert y[2] == pytest.approx(22) and y[5] == pytest.approx(25)
    assert np.all(np.isnan(y[7:10]))  # a 3-sample gap is too long to fill


def test_synthetic_station_scores_recover_known_errors():
    d = synthetic_station(years=10, forecast_bias=0.5, forecast_noise=1.2)
    s = continuous_scores(d["forecast"], d["observed"])
    assert s["bias"] == pytest.approx(0.5, abs=0.05)
    assert s["rmse"] == pytest.approx(np.hypot(0.5, 1.2), rel=0.03)


def test_trend_recovered_after_removing_seasonal_cycle():
    d = synthetic_station(years=30, trend_per_decade=0.3, seed=3)
    _, anomaly = monthly_climatology(d["month"], d["observed"])
    trend, se = trend_per_decade(d["time"], anomaly)
    assert abs(trend - 0.3) < 3 * se


def test_climatology_has_twelve_months():
    d = synthetic_station(years=2)
    clim, anomaly = monthly_climatology(d["month"], d["observed"])
    assert clim.shape == (12,) and np.isfinite(clim).all()
    assert np.nanmean(anomaly) == pytest.approx(0, abs=0.2)
