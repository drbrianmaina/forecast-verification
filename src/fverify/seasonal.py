"""Seasonal summaries: monthly climatology, anomalies and trend."""
from __future__ import annotations

import numpy as np


def monthly_climatology(months, values):
    """Mean per calendar month (1-12) and the anomaly of each value from its month's mean."""
    m = np.asarray(months, int)
    v = np.asarray(values, float)
    clim = np.array([np.nanmean(v[m == k]) if np.any(m == k) else np.nan for k in range(1, 13)])
    return clim, v - clim[m - 1]


def trend_per_decade(time_years, values):
    """Least-squares linear trend in units per decade, with its standard error."""
    t = np.asarray(time_years, float)
    y = np.asarray(values, float)
    ok = np.isfinite(y)
    t, y = t[ok], y[ok]
    design = np.column_stack([np.ones_like(t), t - t.mean()])
    coef, res, *_ = np.linalg.lstsq(design, y, rcond=None)
    dof = t.size - 2
    sigma2 = float(res[0]) / dof if res.size else float(np.sum((y - design @ coef) ** 2)) / dof
    se = np.sqrt(sigma2 / np.sum((t - t.mean()) ** 2))
    return float(coef[1] * 10), float(se * 10)
