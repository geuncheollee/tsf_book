"""
05_arima_family.py — AR(p), MA(q), ARMA, ARIMA, SARIMA, SARIMAX 순차 적합.

저장: results/model_ar.json, model_ma.json, ..., model_sarimax.json
그림: figures/fig_07_*.png
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

from common import (load_data, split, metrics, save_result, FIG, M)

df = load_data()
full, train, valid = split(df, "consumption")
h = len(valid)

def fit_and_score(name, order, sorder=(0,0,0,0), exog_tr=None, exog_te=None):
    model = SARIMAX(train, exog=exog_tr, order=order, seasonal_order=sorder,
                    enforce_stationarity=False, enforce_invertibility=False)
    res = model.fit(disp=False)
    fc = res.forecast(h, exog=exog_te)
    fc.index = valid.index
    info = {"order": list(order), "seasonal_order": list(sorder),
            "aic": float(res.aic), "bic": float(res.bic),
            "forecast": fc.tolist(),
            "dates": [str(d.date()) for d in fc.index],
            **metrics(valid, fc)}
    save_result(f"model_{name}", info)
    print(f"  {name:>12s}: order={order} sorder={sorder} "
          f"MAPE={info['MAPE']:.2f}% AIC={info['aic']:.0f}")
    return res, fc

print("\n=== AR/MA/ARMA/ARIMA family ===")
# AR(1)
ar1, fc_ar = fit_and_score("ar1", (1,0,0))
# MA(1)
ma1, fc_ma = fit_and_score("ma1", (0,0,1))
# ARMA(1,1)
arma, fc_arma = fit_and_score("arma11", (1,0,1))
# ARIMA(1,1,1)
arima, fc_arima = fit_and_score("arima111", (1,1,1))
# SARIMA(1,1,1)(1,1,1)_12
sarima, fc_sarima = fit_and_score("sarima", (1,1,1), (1,1,1,M))

# SARIMAX(1,1,1)(1,1,1)_12 with exogenous variables
exog_cols = ["avg_temp", "days_in_month", "holidays_weekday",
             "n_factories", "log_covid"]
exog_train = df.loc[train.index, exog_cols]
exog_valid = df.loc[valid.index, exog_cols]
sarimax, fc_sarimax = fit_and_score("sarimax", (1,1,1), (1,1,1,M),
                                      exog_tr=exog_train, exog_te=exog_valid)

# Grid search for best SARIMA (small grid)
print("\n=== SARIMA small grid search ===")
best = (None, np.inf, None)
for p in [0,1,2]:
    for q in [0,1,2]:
        for P in [0,1]:
            for Q in [0,1]:
                try:
                    m = SARIMAX(train, order=(p,1,q), seasonal_order=(P,1,Q,M),
                                 enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
                    if m.aic < best[1]:
                        best = ((p,1,q,P,1,Q), m.aic, m)
                except Exception:
                    pass
o = best[0]
print(f"  best SARIMA({o[0]},{o[1]},{o[2]})({o[3]},{o[4]},{o[5]})_12  AIC={best[1]:.1f}")
fc = best[2].forecast(h); fc.index = valid.index
info = {"order":[o[0],o[1],o[2]], "seasonal_order":[o[3],o[4],o[5],M],
        "aic": float(best[1]),
        "forecast": fc.tolist(),
        "dates": [str(d.date()) for d in fc.index],
        **metrics(valid, fc)}
save_result("model_sarima_best", info)
print(f"  best SARIMA MAPE={info['MAPE']:.2f}%")

# 차분 시계열의 ACF/PACF
y_diff = train.diff().diff(M).dropna()
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
plot_acf(y_diff, lags=36, ax=axes[0]); axes[0].set_title("ACF (1차 + 계절 차분 후)")
plot_pacf(y_diff, lags=36, ax=axes[1], method="ywm"); axes[1].set_title("PACF (1차 + 계절 차분 후)")
plt.savefig(FIG/"fig_07_01_acf_pacf_diff.png"); plt.close()

# AR→MA→ARMA→ARIMA→SARIMA→SARIMAX 누적 비교
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(train.iloc[-12:].index, train.iloc[-12:].values, color="#2c3e50", lw=1.0, alpha=0.4)
ax.plot(valid.index, valid.values, color="black", lw=2.5, label="실제")
labels_fcs = [
    ("AR(1)",    fc_ar,     "#bdc3c7"),
    ("MA(1)",    fc_ma,     "#95a5a6"),
    ("ARMA(1,1)",fc_arma,   "#3498db"),
    ("ARIMA(1,1,1)", fc_arima, "#9b59b6"),
    ("SARIMA",   fc_sarima, "#27ae60"),
    ("SARIMAX",  fc_sarimax,"#e74c3c"),
]
for lab, fc, col in labels_fcs:
    ax.plot(fc.index, fc.values, color=col, lw=1.6, label=lab)
ax.set_title("AR → MA → ARMA → ARIMA → SARIMA → SARIMAX 누적 비교")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left", fontsize=9, ncol=3)
ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_07_02_family_progression.png"); plt.close()

# MAPE 막대
mapes = [metrics(valid, fc)["MAPE"] for _, fc, _ in labels_fcs]
names = [n for n, _, _ in labels_fcs]
colors_ = [c for _, _, c in labels_fcs]
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar(range(len(names)), mapes, color=colors_)
ax.set_xticks(range(len(names))); ax.set_xticklabels(names)
ax.set_ylabel("MAPE (%)")
ax.set_title("ARIMA 계열 모형의 검증 MAPE")
for i, v in enumerate(mapes):
    ax.text(i, v+0.1, f"{v:.2f}%", ha="center", fontsize=10, fontweight="bold")
ax.grid(alpha=0.3, axis="y")
plt.savefig(FIG/"fig_07_03_arima_mape.png"); plt.close()
print("\nFigures saved.")
