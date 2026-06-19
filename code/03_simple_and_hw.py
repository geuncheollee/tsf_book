"""
03_simple_and_hw.py — 단순법 + 지수평활(SES, Holt, HW additive/multiplicative).

저장: results/model_naive*.json, model_ses.json, model_holt.json, model_hw_add.json, model_hw_mul.json
그림: figures/fig_04_simple.png, fig_05_hw.png
"""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from common import (load_data, split, metrics, save_result, FIG, RES, M)

df = load_data()
full, train, valid = split(df, "consumption")
h = len(valid)
print(f"train: {train.index.min().date()} -> {train.index.max().date()} (n={len(train)})")
print(f"valid: {valid.index.min().date()} -> {valid.index.max().date()} (n={len(valid)})")

# ---- 단순법 ----
print("\n[Naive methods]")
fcs = {}

# Mean
fc = pd.Series(train.mean(), index=valid.index)
fcs["Mean"] = fc; save_result("model_mean", {"forecast": fc.tolist(),
                                              "dates": [str(d.date()) for d in fc.index],
                                              **metrics(valid, fc)})

# Naive
fc = pd.Series(train.iloc[-1], index=valid.index)
fcs["Naive"] = fc; save_result("model_naive", {"forecast": fc.tolist(),
                                                "dates": [str(d.date()) for d in fc.index],
                                                **metrics(valid, fc)})

# Drift
slope = (train.iloc[-1] - train.iloc[0]) / (len(train) - 1)
fc = pd.Series([train.iloc[-1] + (i+1)*slope for i in range(h)], index=valid.index)
fcs["Drift"] = fc; save_result("model_drift", {"forecast": fc.tolist(),
                                                "dates": [str(d.date()) for d in fc.index],
                                                **metrics(valid, fc)})

# Seasonal naive
last_year = train.iloc[-M:]
fc = pd.Series([last_year.iloc[i % M] for i in range(h)], index=valid.index)
fcs["Seasonal Naive"] = fc; save_result("model_snaive", {"forecast": fc.tolist(),
                                                          "dates": [str(d.date()) for d in fc.index],
                                                          **metrics(valid, fc)})

for n, f in fcs.items():
    print(f"  {n:>16s}: MAPE={metrics(valid, f)['MAPE']:.2f}%, MAE={metrics(valid, f)['MAE']:.1f}")

# 단순법 그림
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(train.iloc[-24:].index, train.iloc[-24:].values, color="#2c3e50", lw=1.2, label="학습 (최근 2년)")
ax.plot(valid.index, valid.values, color="black", lw=2, label="실제 (검증)")
colors = {"Mean": "#3498db", "Naive": "#e67e22", "Drift": "#27ae60", "Seasonal Naive": "#e74c3c"}
for n, f in fcs.items():
    ax.plot(f.index, f.values, color=colors[n], lw=1.6, ls="--", label=n)
ax.set_title("단순법 4종의 24개월 예측 (2022-2023)")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left", fontsize=9, ncol=3)
ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_04_01_simple.png"); plt.close()

# ---- 지수평활 ----
print("\n[Exponential smoothing]")
# SES
ses = ExponentialSmoothing(train, trend=None, seasonal=None).fit(optimized=True)
fc = ses.forecast(h); fc.index = valid.index
save_result("model_ses", {"forecast": fc.tolist(),
                          "dates": [str(d.date()) for d in fc.index],
                          "alpha": float(ses.params["smoothing_level"]),
                          **metrics(valid, fc)})
fcs["SES"] = fc
print(f"  {'SES':>20s}: MAPE={metrics(valid, fc)['MAPE']:.2f}%")

# Holt
holt = ExponentialSmoothing(train, trend="add", seasonal=None).fit(optimized=True)
fc = holt.forecast(h); fc.index = valid.index
save_result("model_holt", {"forecast": fc.tolist(),
                            "dates": [str(d.date()) for d in fc.index],
                            "alpha": float(holt.params["smoothing_level"]),
                            "beta":  float(holt.params["smoothing_trend"]),
                            **metrics(valid, fc)})
fcs["Holt"] = fc
print(f"  {'Holt':>20s}: MAPE={metrics(valid, fc)['MAPE']:.2f}%")

# Holt-Winters additive
hw_add = ExponentialSmoothing(train, trend="add", seasonal="add",
                               seasonal_periods=M).fit(optimized=True)
fc = hw_add.forecast(h); fc.index = valid.index
save_result("model_hw_add", {"forecast": fc.tolist(),
                              "dates": [str(d.date()) for d in fc.index],
                              "alpha": float(hw_add.params["smoothing_level"]),
                              "beta":  float(hw_add.params["smoothing_trend"]),
                              "gamma": float(hw_add.params["smoothing_seasonal"]),
                              **metrics(valid, fc)})
fcs["HW additive"] = fc
print(f"  {'HW additive':>20s}: MAPE={metrics(valid, fc)['MAPE']:.2f}%")

# Holt-Winters multiplicative
hw_mul = ExponentialSmoothing(train, trend="add", seasonal="mul",
                               seasonal_periods=M).fit(optimized=True)
fc = hw_mul.forecast(h); fc.index = valid.index
save_result("model_hw_mul", {"forecast": fc.tolist(),
                              "dates": [str(d.date()) for d in fc.index],
                              "alpha": float(hw_mul.params["smoothing_level"]),
                              "beta":  float(hw_mul.params["smoothing_trend"]),
                              "gamma": float(hw_mul.params["smoothing_seasonal"]),
                              **metrics(valid, fc)})
fcs["HW multiplicative"] = fc
print(f"  {'HW multiplicative':>20s}: MAPE={metrics(valid, fc)['MAPE']:.2f}%")

# HW 비교 그림
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(train.iloc[-24:].index, train.iloc[-24:].values, color="#2c3e50", lw=1.2, alpha=0.7, label="학습 (최근 2년)")
ax.plot(valid.index, valid.values, color="black", lw=2, label="실제")
ax.plot(fcs["SES"].index, fcs["SES"].values, color="#bdc3c7", lw=1.4, ls="--", label="SES")
ax.plot(fcs["Holt"].index, fcs["Holt"].values, color="#3498db", lw=1.4, ls="--", label="Holt")
ax.plot(fcs["HW additive"].index, fcs["HW additive"].values, color="#27ae60", lw=2.0, label="HW (가법)")
ax.plot(fcs["HW multiplicative"].index, fcs["HW multiplicative"].values, color="#e74c3c", lw=2.0, label="HW (승법)")
ax.set_title("지수평활: SES → Holt → Holt-Winters 24개월 예측")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left", fontsize=9, ncol=3)
ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_05_01_hw.png"); plt.close()
print("\nSaved figures: fig_04_01_simple.png, fig_05_01_hw.png")
