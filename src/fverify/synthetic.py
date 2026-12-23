"""Synthetic station data with a known seasonal cycle, trend and forecast error."""
from __future__ import annotations

import numpy as np


def synthetic_station(years=10, trend_per_decade=0.3, forecast_bias=0.5, forecast_noise=1.2, seed=0):
    """Daily temperatures for a tropical highland station and a forecast with known bias and noise.

    Returns dict with time in years, month (1-12), observed, forecast and persistence (yesterday's observation).
    """
    rng = np.random.default_rng(seed)
    days = np.arange(int(365.25 * years))
    t = days / 365.25
    month = (np.floor((t % 1) * 12) + 1).astype(int)
    seasonal = 1.8 * np.cos(2 * np.pi * (t - 0.15)) + 0.6 * np.cos(4 * np.pi * t)
    weather = np.zeros(days.size)
    for i in range(1, days.size):
        weather[i] = 0.7 * weather[i - 1] + rng.normal(0, 0.9)
    obs = 18.5 + seasonal + trend_per_decade * t / 10 + weather
    fc = obs + forecast_bias + rng.normal(0, forecast_noise, days.size)
    persistence = np.r_[np.nan, obs[:-1]]
    return {"time": t, "month": month, "observed": obs, "forecast": fc, "persistence": persistence}
