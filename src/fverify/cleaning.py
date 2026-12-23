"""Quality control of station records before verification."""
from __future__ import annotations

import numpy as np


def clean_series(values, missing_codes=(-99.9, -999.0, 9999.0), valid_range=(-40.0, 60.0), max_gap=2):
    """Replace missing codes and out-of-range values with NaN, then fill short gaps by linear interpolation.

    Gaps longer than ``max_gap`` samples stay NaN, because filling them would invent data.
    Returns (cleaned array, report dict).
    """
    x = np.asarray(values, float).copy()
    report = {"missing_codes": 0, "out_of_range": 0, "filled": 0, "left_missing": 0}
    for code in missing_codes:
        hit = np.isclose(x, code)
        report["missing_codes"] += int(hit.sum())
        x[hit] = np.nan
    bad = np.isfinite(x) & ((x < valid_range[0]) | (x > valid_range[1]))
    report["out_of_range"] = int(bad.sum())
    x[bad] = np.nan
    isnan = np.isnan(x)
    i = 0
    while i < x.size:
        if isnan[i]:
            j = i
            while j < x.size and isnan[j]:
                j += 1
            length = j - i
            if 0 < i and j < x.size and length <= max_gap:
                x[i:j] = np.interp(np.arange(i, j), [i - 1, j], [x[i - 1], x[j]])
                report["filled"] += length
            i = j
        else:
            i += 1
    report["left_missing"] = int(np.isnan(x).sum())
    return x, report
