"""
09_ensemble_and_summary.py — 앙상블 + 전 모형 통합 비교 표/차트.
저장: results/all_results.json, results/summary_table.csv
그림: figures/fig_14_*.png, fig_01_summary.png
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from common import load_data, split, metrics, save_result, FIG, RES

df = load_data()
full, train, valid = split(df, "consumption")

# 개별 결과 로드
all_models = {}
for p in RES.glob("model_*.json"):
    with open(p, encoding="utf-8") as f:
        all_models[p.stem.replace("model_","")] = json.load(f)

# 한국어 표시 이름
labels = {
    "mean": "Mean",
    "naive": "Naive",
    "drift": "Drift",
    "snaive": "Seasonal Naive",
    "ses": "SES",
    "holt": "Holt",
    "hw_add": "HW (가법)",
    "hw_mul": "HW (승법)",
    "reg_r1": "회귀 R1 (추세)",
    "reg_r2": "회귀 R2 (+계절)",
    "reg_r3": "회귀 R3 (+자기상관)",
    "reg_r4": "회귀 R4 (+기온외)",
    "reg_r5": "회귀 R5 (전체)",
    "ar1": "AR(1)",
    "ma1": "MA(1)",
    "arma11": "ARMA(1,1)",
    "arima111": "ARIMA(1,1,1)",
    "sarima": "SARIMA",
    "sarima_best": "SARIMA (best AIC)",
    "sarimax": "SARIMAX",
    "rf": "Random Forest",
    "xgb": "XGBoost",
    "lgbm": "LightGBM",
    "rnn": "RNN",
    "lstm": "LSTM",
    "prophet": "Prophet",
    "prophet_exog": "Prophet + 외생변수",
}

# 앙상블: HW(승법) + RNN, HW(승법) + LSTM, HW(승법) + LightGBM 등
def fc_of(name):
    return np.array(all_models[name]["forecast"])

valid_arr = valid.values
ensembles = {
    "ens_hw_lstm":  ("HW + LSTM", (fc_of("hw_mul") + fc_of("lstm"))/2),
    "ens_hw_rnn":   ("HW + RNN",  (fc_of("hw_mul") + fc_of("rnn"))/2),
    "ens_hw_lgbm":  ("HW + LightGBM", (fc_of("hw_mul") + fc_of("lgbm"))/2),
    "ens_triple":   ("HW + LightGBM + LSTM",
                     (fc_of("hw_mul") + fc_of("lgbm") + fc_of("lstm"))/3),
    "ens_sarimax_lstm": ("SARIMAX + LSTM",
                         (fc_of("sarimax") + fc_of("lstm"))/2),
}
for k, (label, arr) in ensembles.items():
    fc = pd.Series(arr, index=valid.index)
    info = {"forecast": fc.tolist(),
            "dates": [str(d.date()) for d in fc.index],
            **metrics(valid, fc)}
    with open(RES/f"model_{k}.json", "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)
    labels[k] = label
    all_models[k] = info
    print(f"  {label:30s}: MAPE={info['MAPE']:.2f}%")

# 전체 비교 표 생성
rows = []
for key, info in all_models.items():
    rows.append({
        "key": key,
        "model": labels.get(key, key),
        "MAE": info["MAE"],
        "RMSE": info["RMSE"],
        "MAPE": info["MAPE"],
    })
summary = pd.DataFrame(rows).sort_values("MAPE")
summary.to_csv(RES/"summary_table.csv", index=False, encoding="utf-8")
print("\n=== 전체 모형 검증 성능 (MAPE 오름차순) ===")
print(summary.to_string(index=False))

# JSON으로도 저장
with open(RES/"all_results.json", "w", encoding="utf-8") as f:
    json.dump({k: v for k, v in all_models.items()}, f, indent=2, ensure_ascii=False)

# 전체 모형 비교 바 차트
order = summary.sort_values("MAPE")
fig, ax = plt.subplots(figsize=(10, 8))
colors = ["#27ae60" if m < 2.5 else
          "#3498db" if m < 4 else
          "#f39c12" if m < 6 else
          "#e74c3c" for m in order["MAPE"]]
ax.barh(order["model"], order["MAPE"], color=colors)
ax.set_xlabel("MAPE (%)"); ax.invert_yaxis()
ax.set_title("전체 모형 검증 성능 비교 (낮을수록 좋음)")
for i, (m, v) in enumerate(zip(order["model"], order["MAPE"])):
    ax.text(v + 0.05, i, f"{v:.2f}%", va="center", fontsize=9)
ax.grid(alpha=0.3, axis="x")
plt.savefig(FIG/"fig_14_01_all_models.png"); plt.close()

# 카테고리 박스
categories = {
    "단순법": ["mean", "naive", "drift", "snaive"],
    "지수평활": ["ses", "holt", "hw_add", "hw_mul"],
    "회귀": ["reg_r1","reg_r2","reg_r3","reg_r4","reg_r5"],
    "ARIMA 계열": ["ar1","ma1","arma11","arima111","sarima","sarimax"],
    "기계학습": ["rf","xgb","lgbm"],
    "딥러닝": ["rnn","lstm"],
    "자동화": ["prophet"],
    "앙상블": ["ens_hw_lstm","ens_hw_rnn","ens_hw_lgbm","ens_triple","ens_sarimax_lstm"],
}
fig, ax = plt.subplots(figsize=(11, 6.5))
y_pos = 0
yticks = []
ylabels = []
cat_colors = {"단순법":"#bdc3c7","지수평활":"#3498db","회귀":"#27ae60",
              "ARIMA 계열":"#9b59b6","기계학습":"#e67e22","딥러닝":"#e74c3c",
              "자동화":"#16a085","앙상블":"#34495e"}
for cat, keys in categories.items():
    for k in keys:
        if k not in all_models: continue
        mape = all_models[k]["MAPE"]
        ax.barh(y_pos, mape, color=cat_colors[cat], height=0.7)
        ax.text(mape+0.1, y_pos, f"{mape:.2f}%", va="center", fontsize=8)
        ylabels.append(f"[{cat}] {labels.get(k,k)}"); yticks.append(y_pos)
        y_pos += 1
    y_pos += 0.5
ax.set_yticks(yticks); ax.set_yticklabels(ylabels, fontsize=9)
ax.invert_yaxis(); ax.set_xlabel("MAPE (%)")
ax.set_title("모형 카테고리별 검증 MAPE")
ax.grid(alpha=0.3, axis="x")
plt.savefig(FIG/"fig_14_02_categorized.png"); plt.close()

# 책 표지/1장용 핵심 요약 차트
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(train.iloc[-12:].index, train.iloc[-12:].values, color="#2c3e50", lw=1.2, alpha=0.5, label="학습")
ax.plot(valid.index, valid.values, color="black", lw=2.6, label="실제 (2022-2023)")
ax.plot(valid.index, fc_of("hw_mul"), color="#3498db", lw=1.6, ls="--", label=f"HW 승법 ({all_models['hw_mul']['MAPE']:.2f}%)")
ax.plot(valid.index, fc_of("sarimax"), color="#9b59b6", lw=1.6, ls="--", label=f"SARIMAX ({all_models['sarimax']['MAPE']:.2f}%)")
ax.plot(valid.index, fc_of("lgbm"), color="#e67e22", lw=1.6, ls="--", label=f"LightGBM ({all_models['lgbm']['MAPE']:.2f}%)")
ax.plot(valid.index, fc_of("lstm"), color="#e74c3c", lw=1.6, ls="--", label=f"LSTM ({all_models['lstm']['MAPE']:.2f}%)")
ax.plot(valid.index, fc_of("reg_r5"), color="#27ae60", lw=2.4, label=f"회귀 R5 ({all_models['reg_r5']['MAPE']:.2f}%)")
ax.set_title("주요 모형의 24개월 예측 비교")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left", fontsize=9, ncol=2); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_01_01_summary.png"); plt.close()
print("\nSaved figures and summary CSV/JSON.")
