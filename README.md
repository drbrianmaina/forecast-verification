# Forecast Verification

[![tests](https://github.com/dr-davismunene/forecast-verification/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-davismunene/forecast-verification/actions/workflows/tests.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24863407.svg)](https://doi.org/10.5281/zenodo.24863407)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Lint: ruff](https://img.shields.io/badge/lint-ruff-informational)

Quality control of station records and verification of weather-model forecasts: continuous scores, skill against a reference forecast, yes/no event scores, monthly climatology and trends.

**Origin.** This is an open reference implementation of the methods I used as a graduate intern at the Kenya Meteorological Department (August–December 2017), where I cleaned historical station records and validated forecasts against observations. It was written in 2026 and uses **synthetic data only**; it contains no Department data.

![Forecast against observation and the seasonal cycle](docs/forecast_demo.png)

## What it does

- `clean_series`: replaces missing-value codes and physically impossible values with NaN, then fills only short gaps by interpolation and reports what it changed.
- `continuous_scores`: bias, MAE, RMSE and correlation over valid pairs.
- `skill_score`: MSE skill against a reference such as persistence or climatology.
- `contingency_scores`: POD, FAR, CSI, frequency bias and equitable threat score for events such as rain above a threshold.
- `monthly_climatology`, `trend_per_decade`: seasonal cycle, anomalies, and a linear trend with its standard error.
- `synthetic_station`: daily data with a known seasonal cycle, trend and forecast error, for testing.

## What the tests check

| Test | Expectation |
|---|---|
| Continuous scores | Match hand-computed bias, MAE and RMSE; NaN pairs ignored |
| Event scores | Match a hand-worked 2×2 table, including ETS |
| Skill | 1 for a perfect forecast, 0 for the reference itself |
| Cleaning | Flags codes and impossible values; fills a 1-sample gap; leaves a 3-sample gap missing |
| Known errors | Recovers the injected bias (±0.05 °C) and RMSE (±3 %) |
| Trend | Recovers the injected trend within three standard errors after removing the seasonal cycle |

## Installation

```bash
git clone https://github.com/dr-davismunene/forecast-verification.git
cd forecast-verification
pip install -e ".[dev]"      # package plus test and plotting tools
```

## Run it

```bash
pytest -q                     # run the test suite
ruff check .                  # lint
python examples/demo.py       # regenerate the figure in docs/
```

## Example

```python
from fverify import clean_series, continuous_scores

observed, report = clean_series(raw_observed, missing_codes=(-99.9,), valid_range=(-10, 45))
print(report)
print(continuous_scores(forecast, observed))
```

## Project structure

```
forecast-verification/
├── src/fverify/cleaning.py    quality control and gap filling
├── src/fverify/metrics.py     continuous, skill and event scores
├── src/fverify/seasonal.py    climatology, anomalies and trend
├── src/fverify/synthetic.py   synthetic station data for tests
├── tests/                     hand-worked and known-answer tests
├── examples/demo.py           regenerates docs/forecast_demo.png
└── .github/workflows/         lint and tests on every push
```

## Scope and limitations

- The trend standard error assumes independent residuals; daily weather is autocorrelated, so the true uncertainty is larger. Use annual means or block methods for formal trend claims.
- Gap filling is linear and only for short gaps; it is not suitable for rainfall.
- Event scores depend on the threshold chosen; report the threshold with the scores.
- No spatial verification or ensemble scores (CRPS, reliability diagrams).

## Citation

If this code helps your work, please cite it using the metadata in [`CITATION.cff`](CITATION.cff), or use GitHub's **Cite this repository** button.

## Author

Dr. Davis Munene, PhD Physicist and Computational Researcher
[Portfolio](https://dr-davismunene.github.io) · [LinkedIn](https://www.linkedin.com/in/dr-davis-munene-449544447/)

Licence: MIT
