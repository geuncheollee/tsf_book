"""
04_regression.py — 회귀 모형 M1(추세) → M2(계절) → M3(자기상관) → M4(기온·일수·휴일) → M5(공장·코로나·상호작용).

저장: results/model_reg_m{1..5}.json
그림: figures/fig_06_*.png
"""
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt

from common import (load_data, split, metrics, save_result, FIG, M)

df = load_data()
full, train, valid = split(df, "consumption")

# 보조 데이터 준비 (외생변수 포함)
wide = df.copy()
wide["t"] = np.arange(len(wide))
wide["y_lag12"] = wide["consumption"].shift(12)
wide["month_cat"] = wide.index.month.astype(str)

train_df = wide.loc["2012-01-01":"2021-12-01"].copy()
valid_df = wide.loc["2022-01-01":"2023-12-01"].copy()

# y_lag12 결측치 점검 (2012-01부터는 2011-01 lag-12 가능해야 함)
print("y_lag12 missing in train:", train_df["y_lag12"].isna().sum())

# ---- M1: 추세만 ----
m1 = smf.ols("consumption ~ t", data=train_df).fit()
fc = m1.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(m1.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_m1", res)
print(f"M1 (추세):                      MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- M2: 추세 + 월 더미 ----
m2 = smf.ols("consumption ~ t + C(month_cat)", data=train_df).fit()
fc = m2.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(m2.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_m2", res)
print(f"M2 (+ 월 더미):                 MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- M3: + y_lag12 ----
m3 = smf.ols("consumption ~ t + C(month_cat) + y_lag12", data=train_df).fit()
fc = m3.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(m3.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_m3", res)
print(f"M3 (+ 전년 동월 y_lag12):       MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- M4: + 기온, 일수, 평일휴일 ----
formula_m4 = ("consumption ~ t + C(month_cat) + y_lag12 + "
              "avg_temp + days_in_month + holidays_weekday")
m4 = smf.ols(formula_m4, data=train_df).fit()
fc = m4.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(m4.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_m4", res)
print(f"M4 (+ 기온/일수/휴일):          MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- M5: + 공장 수, 코로나, 공장×월 상호작용 ----
formula_m5 = ("consumption ~ C(month_cat) + y_lag12 + "
              "avg_temp + days_in_month + holidays_weekday + "
              "n_factories + C(month_cat):n_factories + log_covid")
m5 = smf.ols(formula_m5, data=train_df).fit()
fc = m5.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(m5.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_m5", res)
print(f"M5 (+ 공장수·코로나·상호작용):  MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# M1~M5 누적 비교 차트
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(train.iloc[-24:].index, train.iloc[-24:].values, color="#2c3e50", lw=1.0, alpha=0.5, label="학습 (최근 2년)")
ax.plot(valid.index, valid.values, color="black", lw=2.5, label="실제")
colors = ["#bdc3c7", "#95a5a6", "#3498db", "#27ae60", "#e74c3c"]
labels = ["M1: 추세만", "M2: + 월 더미", "M3: + lag-12", "M4: + 기온/일수/휴일", "M5: + 공장·코로나·상호작용"]
forecasts = [m1, m2, m3, m4, m5]
for c, lab, m in zip(colors, labels, forecasts):
    fc = m.predict(valid_df)
    ax.plot(fc.index, fc.values, color=c, lw=1.7, label=lab)
ax.set_title("회귀 모형의 단계별 누적 적합 (2022-2023)")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left", fontsize=8, ncol=3)
ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_06_01_reg_progression.png"); plt.close()

# MAPE 막대 그래프
mapes = [metrics(valid_df["consumption"], m.predict(valid_df))["MAPE"]
         for m in forecasts]
fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.bar(range(5), mapes, color=colors)
ax.set_xticks(range(5))
ax.set_xticklabels(["M1\n추세", "M2\n+계절", "M3\n+자기상관", "M4\n+기온외", "M5\n+공장·코로나"], fontsize=10)
ax.set_ylabel("MAPE (%)")
ax.set_title("회귀 모형 단계별 검증 MAPE")
for i, v in enumerate(mapes):
    ax.text(i, v+0.1, f"{v:.2f}%", ha="center", fontsize=10, fontweight="bold")
ax.grid(alpha=0.3, axis="y")
plt.savefig(FIG/"fig_06_02_reg_mape_bars.png"); plt.close()
print("\nFigures: fig_06_01_reg_progression.png, fig_06_02_reg_mape_bars.png")
