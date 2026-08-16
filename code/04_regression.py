"""
04_regression.py — 회귀 모형 R1(추세) → R2(계절) → R3(자기상관) → R4(외생변수 5개) → R5(공장 수×월 상호작용).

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

# ---- R1: 추세만 ----
r1 = smf.ols("consumption ~ t", data=train_df).fit()
fc = r1.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(r1.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_r1", res)
print(f"R1 (추세):                      MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- R2: 추세 + 월 더미 ----
r2 = smf.ols("consumption ~ t + C(month_cat)", data=train_df).fit()
fc = r2.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(r2.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_r2", res)
print(f"R2 (+ 월 더미):                 MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- R3: + y_lag12 ----
r3 = smf.ols("consumption ~ t + C(month_cat) + y_lag12", data=train_df).fit()
fc = r3.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(r3.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_r3", res)
print(f"R3 (+ 전년 동월 y_lag12):       MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- R4: + 외생변수 5개의 1차항 ----
formula_r4 = ("consumption ~ t + C(month_cat) + y_lag12 + "
              "avg_temp + days_in_month + holidays_weekday + "
              "n_factories + log_covid")
r4 = smf.ols(formula_r4, data=train_df).fit()
fc = r4.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(r4.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_r4", res)
print(f"R4 (+ 외생변수 5개):             MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# ---- R5: R4에서 시간 추세를 제거하고 공장×월 상호작용 추가 ----
formula_r5 = ("consumption ~ C(month_cat) + y_lag12 + "
              "avg_temp + days_in_month + holidays_weekday + "
              "n_factories + C(month_cat):n_factories + log_covid")
r5 = smf.ols(formula_r5, data=train_df).fit()
fc = r5.predict(valid_df)
res = {"forecast": fc.tolist(), "dates": [str(d.date()) for d in fc.index],
       "r2_train": float(r5.rsquared), **metrics(valid_df["consumption"], fc)}
save_result("model_reg_r5", res)
print(f"R5 (+ 공장수×월 상호작용):       MAPE={res['MAPE']:.2f}%, R²={res['r2_train']:.3f}")

# R1~R5 누적 비교 차트
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(train.iloc[-24:].index, train.iloc[-24:].values, color="#2c3e50", lw=1.0, alpha=0.5, label="학습 (최근 2년)")
ax.plot(valid.index, valid.values, color="black", lw=2.5, label="실제")
colors = ["#bdc3c7", "#95a5a6", "#3498db", "#27ae60", "#e74c3c"]
labels = ["R1: 추세만", "R2: + 월 더미", "R3: + lag-12", "R4: + 외생변수 5개", "R5: + 공장수×월"]
forecasts = [r1, r2, r3, r4, r5]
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
ax.set_xticklabels(["R1\n추세", "R2\n+계절", "R3\n+자기상관", "R4\n+외생변수", "R5\n+상호작용"], fontsize=10)
ax.set_ylabel("MAPE (%)")
ax.set_title("회귀 모형 단계별 검증 MAPE")
for i, v in enumerate(mapes):
    ax.text(i, v+0.1, f"{v:.2f}%", ha="center", fontsize=10, fontweight="bold")
ax.grid(alpha=0.3, axis="y")
plt.savefig(FIG/"fig_06_02_reg_mape_bars.png"); plt.close()
print("\nFigures: fig_06_01_reg_progression.png, fig_06_02_reg_mape_bars.png")
