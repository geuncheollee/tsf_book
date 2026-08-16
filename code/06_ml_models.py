"""
06_ml_models.py — Random Forest, XGBoost, LightGBM.
저장: results/model_rf.json, model_xgb.json, model_lgbm.json
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor

from common import load_data, split, metrics, save_result, FIG, M

df = load_data()
full, train, valid = split(df, "consumption")

# 피처: y_lag12, month(int), avg_temp, days_in_month, holidays_weekday, n_factories, log_covid
df["y_lag12"] = df["consumption"].shift(12)
df["month_int"] = df.index.month
features = ["y_lag12", "month_int", "avg_temp", "days_in_month",
            "holidays_weekday", "n_factories", "log_covid"]
target = "consumption"

X_tr = df.loc["2012-01-01":"2021-12-01", features]
y_tr = df.loc["2012-01-01":"2021-12-01", target]
X_te = df.loc["2022-01-01":"2023-12-01", features]
y_te = df.loc["2022-01-01":"2023-12-01", target]

models = {
    "rf":   RandomForestRegressor(n_estimators=100, max_depth=5,
                                   max_features=0.7, random_state=42),
    "xgb":  XGBRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42, verbosity=0),
    "lgbm": LGBMRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42, verbose=-1),
}

forecasts = {}
for name, model in models.items():
    model.fit(X_tr, y_tr)
    fc = pd.Series(model.predict(X_te), index=X_te.index)
    info = {"features": features, "forecast": fc.tolist(),
            "dates": [str(d.date()) for d in fc.index],
            **metrics(y_te, fc)}
    if name == "rf":
        info["feature_importance"] = dict(
            zip(features, model.feature_importances_.tolist())
        )
    save_result(f"model_{name}", info)
    print(f"  {name:>6s}: MAPE={info['MAPE']:.2f}%, MAE={info['MAE']:.1f}")
    forecasts[name] = fc

# 비교 차트
fig, ax = plt.subplots(figsize=(11, 4.8))
ax.plot(train.iloc[-12:].index, train.iloc[-12:].values, color="#2c3e50", lw=1.0, alpha=0.4)
ax.plot(y_te.index, y_te.values, color="black", lw=2.5, label="실제")
colors = {"rf": "#27ae60", "xgb": "#3498db", "lgbm": "#e74c3c"}
labels_ko = {"rf": "Random Forest", "xgb": "XGBoost", "lgbm": "LightGBM"}
for k, fc in forecasts.items():
    ax.plot(fc.index, fc.values, color=colors[k], lw=1.6, label=labels_ko[k])
ax.set_title("트리 기반 ML 모형 비교 (2022-2023)")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left", fontsize=10); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_10_02_tree_models.png"); plt.close()

# 변수 중요도 (Random Forest)
imps = models["rf"].feature_importances_
order = np.argsort(imps)[::-1]
fig, ax = plt.subplots(figsize=(8.5, 4.8))
ordered_features = np.array(features)[order][::-1]
ordered_values = imps[order][::-1]
bars = ax.barh(ordered_features, ordered_values, color="#2e8b57")
ax.bar_label(bars, labels=[f"{v:.3f}" for v in ordered_values],
             padding=4, fontsize=9)
ax.set_title("랜덤 포레스트 변수 중요도 (MDI)")
ax.set_xlabel("정규화 중요도 (합계 = 1)")
ax.set_xlim(0, max(ordered_values) * 1.16)
ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
plt.savefig(FIG/"fig_10_03_rf_importance.png", dpi=150,
            bbox_inches="tight"); plt.close()

# SHAP 요약 (검증구간)
try:
    import shap
    explainer = shap.TreeExplainer(models["lgbm"])
    shap_values = explainer.shap_values(X_te)
    shap.summary_plot(shap_values, X_te, show=False, plot_size=(10, 6))
    plt.savefig(FIG/"fig_10_04_shap_summary.png", dpi=150,
                bbox_inches="tight")
    plt.close()
except ImportError:
    print("SHAP not installed; SHAP figure skipped.")

print("Figures saved.")
