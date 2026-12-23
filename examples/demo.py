"""Produce docs/forecast_demo.png: forecast vs observation and skill against persistence (synthetic data)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fverify import continuous_scores, monthly_climatology, skill_score, synthetic_station, trend_per_decade

d = synthetic_station(years=30, forecast_bias=0.3, forecast_noise=0.6, seed=2)
s = continuous_scores(d["forecast"], d["observed"])
ss = skill_score(d["forecast"][1:], d["persistence"][1:], d["observed"][1:])
clim, anom = monthly_climatology(d["month"], d["observed"])
years = np.floor(d["time"]).astype(int)
annual = np.array([anom[years == y].mean() for y in np.unique(years)])
trend, se = trend_per_decade(np.unique(years) + 0.5, annual)  # annual means: residuals close to independent

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
ax1.scatter(d["observed"], d["forecast"], s=3, alpha=0.3, color="#2f5fb3")
lim = [d["observed"].min() - 1, d["observed"].max() + 1]
ax1.plot(lim, lim, "k-", lw=0.8)
ax1.set(xlim=lim, ylim=lim, xlabel="observed (°C)", ylabel="forecast (°C)",
        title=f"bias {s['bias']:+.2f} °C, RMSE {s['rmse']:.2f} °C, skill vs persistence {ss:.2f}")
ax2.bar(np.arange(1, 13), clim - np.nanmean(clim), color="#2f5fb3")
ax2.set(xticks=range(1, 13), xlabel="month", ylabel="departure from annual mean (°C)",
        title=f"seasonal cycle; trend {trend:+.2f} ± {se:.2f} °C/decade (true +0.30)")
fig.suptitle("Synthetic station data", fontsize=9, color="#5b6474")
fig.tight_layout()
out = Path(__file__).resolve().parents[1] / "docs" / "forecast_demo.png"
fig.savefig(out, dpi=130)
print("saved", out)
