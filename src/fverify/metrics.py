"""Verification scores for continuous and yes/no (event) forecasts."""
from __future__ import annotations

import numpy as np


def _paired(forecast, observed):
    f = np.asarray(forecast, float)
    o = np.asarray(observed, float)
    ok = np.isfinite(f) & np.isfinite(o)
    if ok.sum() < 2:
        raise ValueError("need at least two paired values")
    return f[ok], o[ok]


def continuous_scores(forecast, observed):
    """Bias, MAE, RMSE and Pearson correlation over finite pairs."""
    f, o = _paired(forecast, observed)
    err = f - o
    return {"n": int(f.size), "bias": float(err.mean()), "mae": float(np.abs(err).mean()),
            "rmse": float(np.sqrt((err**2).mean())), "corr": float(np.corrcoef(f, o)[0, 1])}


def skill_score(forecast, reference, observed):
    """MSE skill score: 1 - MSE(forecast) / MSE(reference). 1 is perfect, 0 is no better than the reference."""
    f, o = _paired(forecast, observed)
    r, o2 = _paired(reference, observed)
    if f.size != r.size:
        raise ValueError("forecast and reference must have the same valid pairs")
    return float(1 - np.mean((f - o) ** 2) / np.mean((r - o2) ** 2))


def contingency_scores(forecast_event, observed_event):
    """Scores from the 2x2 table for a yes/no event such as rain above a threshold.

    Returns hits, false alarms, misses, correct negatives, POD, FAR, CSI, frequency bias and ETS.
    """
    f = np.asarray(forecast_event, bool)
    o = np.asarray(observed_event, bool)
    a = int(np.sum(f & o))
    b = int(np.sum(f & ~o))
    c = int(np.sum(~f & o))
    d = int(np.sum(~f & ~o))
    n = a + b + c + d
    a_random = (a + b) * (a + c) / n
    return {"hits": a, "false_alarms": b, "misses": c, "correct_negatives": d,
            "pod": a / (a + c) if a + c else float("nan"),
            "far": b / (a + b) if a + b else float("nan"),
            "csi": a / (a + b + c) if a + b + c else float("nan"),
            "freq_bias": (a + b) / (a + c) if a + c else float("nan"),
            "ets": (a - a_random) / (a + b + c - a_random) if (a + b + c - a_random) else float("nan")}
