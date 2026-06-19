"""
12_busan_singapore_cases.py — 부산항/싱가포르 SARIMAX 사례 실행.
출력:
  results/case_busan.json, case_changi.json, case_sg_tourism.json
  figures/fig_case_busan_*.png, fig_case_changi_*.png, fig_case_tourism_*.png
"""
import warnings; warnings.filterwarnings("ignore")
import json
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

from common import metrics, FIG, RES, ROOT

DATA = ROOT/"data"
M = 12

def mape(a, f):  return float(np.mean(np.abs((a - f) / a)) * 100)
def mae(a, f):   return float(np.mean(np.abs(a - f)))
def rmse(a, f):  return float(np.sqrt(np.mean((a - f) ** 2)))

def save(name, info):
    with open(RES/f"{name}.json", "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False, default=float)
    print(f"  -> {name}.json")

# ════════════════════════════════════════════════════════════
# 사례 ①. 부산항 컨테이너 (Lee Lee Koo 2023 재현)
# ════════════════════════════════════════════════════════════
print("\n[Case 1] Busan port container throughput")
b = pd.read_csv(DATA/"busan_container.csv", parse_dates=["date"]).set_index("date")
y = b["throughput_teu"]

# 시계열 차트
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(y.index, y.values/1000, color="#2c3e50", lw=1.5)
ax.set_title("부산항 월별 컨테이너 물동량 (2008-2022)")
ax.set_ylabel("물동량 (천 TEU)"); ax.set_xlabel("연월"); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_case_busan_01_series.png", dpi=150, bbox_inches="tight"); plt.close()

# 학습 2011-2020, 검증 2021 (논문과 동일)
train_b = y.loc["2011-01-01":"2020-12-01"]
test_b  = y.loc["2021-01-01":"2021-12-01"]
print(f"  train: {len(train_b)} months, test: {len(test_b)} months")

# 외생변수: WHO 코로나 미국 확진자 (논문 기준). 본 책에서는 단순 lag-12 + 시간 추세로 대체
# 논문 결과를 본 책 자체 실험으로 재현 시도 - 외생변수 없는 SARIMA + lag-12 회귀 비교
exog_train = pd.DataFrame({"t": np.arange(len(train_b))}, index=train_b.index)
exog_test  = pd.DataFrame({"t": np.arange(len(train_b), len(train_b)+len(test_b))},
                           index=test_b.index)

# SARIMA(2,1,1)(0,1,1)_12 — 논문에서 선택된 차수
m = SARIMAX(train_b, order=(2,1,1), seasonal_order=(0,1,1,M),
             enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
fc_sarima = m.forecast(len(test_b)); fc_sarima.index = test_b.index
mape_sa = mape(test_b.values, fc_sarima.values)
print(f"  SARIMA(2,1,1)(0,1,1)_12 MAPE = {mape_sa:.2f}%")
save("case_busan_sarima", {"order":[2,1,1], "sorder":[0,1,1,12],
                            "MAPE": mape_sa, "MAE": mae(test_b.values, fc_sarima.values),
                            "RMSE": rmse(test_b.values, fc_sarima.values),
                            "forecast": fc_sarima.tolist(),
                            "dates": [str(d.date()) for d in fc_sarima.index]})

# Holt-Winters
hw = ExponentialSmoothing(train_b, trend="add", seasonal="mul",
                           seasonal_periods=M).fit(optimized=True)
fc_hw = hw.forecast(len(test_b)); fc_hw.index = test_b.index
mape_hw = mape(test_b.values, fc_hw.values)
print(f"  Holt-Winters MAPE = {mape_hw:.2f}%")
save("case_busan_hw", {"MAPE": mape_hw, "MAE": mae(test_b.values, fc_hw.values),
                        "RMSE": rmse(test_b.values, fc_hw.values),
                        "forecast": fc_hw.tolist()})

# 비교 차트
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(train_b.iloc[-24:].index, train_b.iloc[-24:].values/1000,
        color="#2c3e50", lw=1.0, alpha=0.5, label="학습 (최근 2년)")
ax.plot(test_b.index, test_b.values/1000, color="black", lw=2.5, label="실제 2021")
ax.plot(fc_sarima.index, fc_sarima.values/1000, color="#e74c3c", lw=1.8,
        label=f"SARIMA(2,1,1)(0,1,1)₁₂ ({mape_sa:.2f}%)")
ax.plot(fc_hw.index, fc_hw.values/1000, color="#3498db", lw=1.8,
        label=f"Holt-Winters ({mape_hw:.2f}%)")
ax.set_title("부산항 2021년 월별 물동량 예측 비교")
ax.set_ylabel("천 TEU"); ax.legend(loc="lower right"); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_case_busan_02_forecast.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════
# 사례 ②. Changi 공항 (Lee Lee Koo 2025 재현)
# ════════════════════════════════════════════════════════════
print("\n[Case 2] Changi airport passengers")
sp = pd.read_csv(DATA/"singapore_passengers.csv", parse_dates=["date"]).set_index("date")
y = sp["passengers"].dropna()
# 학습 2010-2022, 검증 2023 (논문 기준)
train_p = y.loc["2010-01-01":"2022-12-01"]
test_p  = y.loc["2023-01-01":"2023-12-01"]
print(f"  train: {len(train_p)} months, test: {len(test_p)} months")

# 시계열 차트 (코로나 함몰 강조)
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(y.loc["2010":"2023"].index, y.loc["2010":"2023"].values/1e6, color="#2c3e50", lw=1.5)
ax.axvspan("2020-03-01", "2022-06-01", color="#fdecea", alpha=0.4, label="코로나 영향")
ax.set_title("Changi 공항 월별 여객 (2010-2023, 코로나 충격)")
ax.set_ylabel("월 여객 (백만)"); ax.legend(); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_case_changi_01_series.png", dpi=150, bbox_inches="tight"); plt.close()

# SARIMA(0,1,2)(1,1,2)_12 — 논문에서 선택
m = SARIMAX(train_p, order=(0,1,2), seasonal_order=(1,1,2,M),
             enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
fc_sarima = m.forecast(len(test_p)); fc_sarima.index = test_p.index
mape_sa = mape(test_p.values, fc_sarima.values)
print(f"  SARIMA(0,1,2)(1,1,2)_12 (외생변수 없음) MAPE = {mape_sa:.2f}%")
save("case_changi_sarima", {"order":[0,1,2], "sorder":[1,1,2,12],
                             "MAPE": mape_sa, "MAE": mae(test_p.values, fc_sarima.values),
                             "RMSE": rmse(test_p.values, fc_sarima.values),
                             "forecast": fc_sarima.tolist()})

# 외생변수: 싱가포르 국제 관광객 수 (visitors)
vis = sp["visitors"].dropna()
exog_train = pd.DataFrame({"visitors": vis.loc[train_p.index].values}, index=train_p.index)
exog_test  = pd.DataFrame({"visitors": vis.loc[test_p.index].values}, index=test_p.index)

m_x = SARIMAX(train_p, exog=exog_train, order=(0,1,2), seasonal_order=(1,1,2,M),
               enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
fc_sarimax = m_x.forecast(len(test_p), exog=exog_test); fc_sarimax.index = test_p.index
mape_sax = mape(test_p.values, fc_sarimax.values)
print(f"  SARIMAX + visitors MAPE = {mape_sax:.2f}%")
save("case_changi_sarimax", {"MAPE": mape_sax,
                              "MAE": mae(test_p.values, fc_sarimax.values),
                              "RMSE": rmse(test_p.values, fc_sarimax.values),
                              "exog_zstat": float(m_x.tvalues["visitors"]),
                              "forecast": fc_sarimax.tolist()})

# Holt-Winters & DES
hw = ExponentialSmoothing(train_p, trend="add", seasonal="mul",
                           seasonal_periods=M).fit(optimized=True)
fc_hw = hw.forecast(len(test_p)); fc_hw.index = test_p.index
mape_hw = mape(test_p.values, fc_hw.values)

des = ExponentialSmoothing(train_p, trend="add", seasonal=None).fit(optimized=True)
fc_des = des.forecast(len(test_p)); fc_des.index = test_p.index
mape_des = mape(test_p.values, fc_des.values)
print(f"  HW MAPE = {mape_hw:.2f}%, DES MAPE = {mape_des:.2f}%")

# 비교 차트
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(train_p.iloc[-24:].index, train_p.iloc[-24:].values/1e6,
        color="#2c3e50", lw=1.0, alpha=0.5)
ax.plot(test_p.index, test_p.values/1e6, color="black", lw=2.5, label="실제 2023")
ax.plot(fc_sarima.index, fc_sarima.values/1e6, color="#bdc3c7", lw=1.6, ls="--",
        label=f"SARIMA (외생X) {mape_sa:.2f}%")
ax.plot(fc_des.index, fc_des.values/1e6, color="#9b59b6", lw=1.6, ls="--",
        label=f"DES {mape_des:.2f}%")
ax.plot(fc_hw.index, fc_hw.values/1e6, color="#3498db", lw=1.6, ls="--",
        label=f"HW {mape_hw:.2f}%")
ax.plot(fc_sarimax.index, fc_sarimax.values/1e6, color="#e74c3c", lw=2.4,
        label=f"SARIMAX + 관광객수 {mape_sax:.2f}%")
ax.set_title("Changi 공항 2023년 월별 여객 예측 비교")
ax.set_ylabel("백만 명"); ax.legend(loc="lower right", fontsize=9); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_case_changi_02_forecast.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════
# 사례 ③. 싱가포르 관광 (Lee 2025 Google Trends)
# ════════════════════════════════════════════════════════════
print("\n[Case 3] Singapore tourism with Google Trends")
sv = pd.read_csv(DATA/"singapore_visitors.csv", parse_dates=["date"]).set_index("date")
y = sv["visitors"].dropna()
train_t = y.loc["2011-01-01":"2022-12-01"]
test_t  = y.loc["2023-01-01":"2024-12-01"]
print(f"  train: {len(train_t)} months, test: {len(test_t)} months")

# Google Trends 외생변수 — Singapore Hotel, Singapore Airport 등
gt_cols = ["Singapore", "Singapore Hotel", "Changi", "Singapore Travel"]
gt_cols = [c for c in gt_cols if c in sv.columns]
print(f"  Google Trends 외생변수: {gt_cols}")

# 결측치 보간
for c in gt_cols:
    sv[c] = sv[c].interpolate()

exog_train = sv.loc[train_t.index, gt_cols].ffill().fillna(0)
exog_test  = sv.loc[test_t.index, gt_cols].ffill().fillna(0)

# SARIMA 단독
m = SARIMAX(train_t, order=(1,1,1), seasonal_order=(1,1,1,M),
             enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
fc_sarima = m.forecast(len(test_t)); fc_sarima.index = test_t.index
mape_sa = mape(test_t.values, fc_sarima.values)

# SARIMAX + Google Trends
m_x = SARIMAX(train_t, exog=exog_train, order=(1,1,1), seasonal_order=(1,1,1,M),
               enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
fc_sarimax = m_x.forecast(len(test_t), exog=exog_test); fc_sarimax.index = test_t.index
mape_sax = mape(test_t.values, fc_sarimax.values)

print(f"  SARIMA MAPE = {mape_sa:.2f}%")
print(f"  SARIMAX + Google Trends MAPE = {mape_sax:.2f}%")

save("case_sg_tourism_sarima",  {"MAPE": mape_sa, "forecast": fc_sarima.tolist()})
save("case_sg_tourism_sarimax", {"MAPE": mape_sax, "exog_cols": gt_cols,
                                  "forecast": fc_sarimax.tolist()})

fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(train_t.iloc[-24:].index, train_t.iloc[-24:].values/1000,
        color="#2c3e50", lw=1.0, alpha=0.5)
ax.plot(test_t.index, test_t.values/1000, color="black", lw=2.4, label="실제")
ax.plot(fc_sarima.index, fc_sarima.values/1000, color="#bdc3c7", lw=1.8, ls="--",
        label=f"SARIMA {mape_sa:.2f}%")
ax.plot(fc_sarimax.index, fc_sarimax.values/1000, color="#16a085", lw=2.2,
        label=f"SARIMAX + Google Trends {mape_sax:.2f}%")
ax.set_title("싱가포르 월별 관광객 예측 비교 (2023-2024)")
ax.set_ylabel("천 명"); ax.legend(); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_case_tourism_01_forecast.png", dpi=150, bbox_inches="tight"); plt.close()

print("\nAll case experiments done.")
