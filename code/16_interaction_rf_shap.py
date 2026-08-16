"""
16_interaction_rf_shap.py — interaction 비교(R4 vs R5), RF variable importance, SHAP 예제.
"""
import warnings; warnings.filterwarnings("ignore")
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from matplotlib import font_manager
for fname in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if any(f.name == fname for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = fname; break
plt.rcParams["axes.unicode_minus"] = False
from common import FIG, RES, load_data, split, M

df = load_data()
full, train, valid = split(df, "consumption")

wide = df.copy()
wide["t"] = np.arange(len(wide))
wide["y_lag12"] = wide["consumption"].shift(12)
wide["month_cat"] = wide.index.month.astype(str)

train_df = wide.loc["2012":"2021"].copy()
valid_df = wide.loc["2022":"2023"].copy()

def mape(a, f): return float(np.mean(np.abs((a-f)/a))*100)

# ════════════════════════════════════════════════════════════════
# Part 1: R4 vs R5 — interaction 효과 정량화
# ════════════════════════════════════════════════════════════════
print("\n=== Part 1: R4 vs R5 interaction ===")
r4 = smf.ols("consumption ~ t + C(month_cat) + y_lag12 + "
              "avg_temp + days_in_month + holidays_weekday + "
              "n_factories + log_covid", data=train_df).fit()
fc4 = r4.predict(valid_df)
mape4 = mape(valid_df["consumption"], fc4)

# R5: + interaction (n_factories × month)
r5 = smf.ols("consumption ~ C(month_cat) + y_lag12 + "
              "avg_temp + days_in_month + holidays_weekday + "
              "n_factories + C(month_cat):n_factories + log_covid",
              data=train_df).fit()
fc5 = r5.predict(valid_df)
mape5 = mape(valid_df["consumption"], fc5)

# R5b: + interaction (month × avg_temp) — 추가 상호작용
r5b = smf.ols("consumption ~ C(month_cat) + y_lag12 + "
               "avg_temp + days_in_month + holidays_weekday + "
               "n_factories + C(month_cat):n_factories + "
               "C(month_cat):avg_temp + log_covid",
               data=train_df).fit()
fc5b = r5b.predict(valid_df)
mape5b = mape(valid_df["consumption"], fc5b)

print(f"R4 (외생변수 1차항만):              MAPE = {mape4:.2f}%, R² = {r4.rsquared:.4f}")
print(f"R5 (+ n_factories × month):       MAPE = {mape5:.2f}%, R² = {r5.rsquared:.4f}")
print(f"R5b (+ avg_temp × month 추가):     MAPE = {mape5b:.2f}%, R² = {r5b.rsquared:.4f}")

# 그림: R4 vs R5 잔차 비교
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
ax = axes[0]
ax.plot(train_df.index, r4.resid.values, color="#3498db", lw=1, alpha=0.7, label="R4 잔차")
ax.plot(train_df.index, r5.resid.values, color="#e74c3c", lw=1, alpha=0.7, label="R5 잔차")
ax.axhline(0, color="black", lw=0.5)
ax.set_title("R4 vs R5: 학습 데이터 잔차"); ax.legend()
ax.set_ylabel("잔차 (GWh)"); ax.grid(alpha=0.3)

ax = axes[1]
mapes = [mape4, mape5, mape5b]
labels = ["R4\n외생변수만", "R5\n+ 공장수×월", "R5b\n+ 공장수×월\n+ 기온×월"]
colors = ["#3498db", "#27ae60", "#e74c3c"]
ax.bar(range(3), mapes, color=colors)
ax.set_xticks(range(3)); ax.set_xticklabels(labels, fontsize=9)
ax.set_ylabel("MAPE (%)")
ax.set_title("Interaction 항 추가에 따른 정확도 향상")
for i, v in enumerate(mapes):
    ax.text(i, v+0.05, f"{v:.2f}%", ha="center", fontsize=11, fontweight="bold")
ax.grid(alpha=0.3, axis="y")
plt.tight_layout()
plt.savefig(FIG/"fig_06_03_interaction_effect.png", dpi=150, bbox_inches="tight"); plt.close()

# 그림: R4 vs R5의 예측 vs 실제 비교
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(valid_df.index, valid_df["consumption"].values, color="black", lw=2.5, label="실제")
ax.plot(valid_df.index, fc4.values, color="#3498db", lw=1.8, ls="--",
         label=f"R4 (외생변수만, MAPE={mape4:.2f}%)")
ax.plot(valid_df.index, fc5.values, color="#e74c3c", lw=1.8,
         label=f"R5 (+ 공장수×월 interaction, MAPE={mape5:.2f}%)")
ax.set_title("R4 → R5: Interaction 항 추가가 만드는 개선")
ax.set_ylabel("소비량 (GWh)"); ax.legend(loc="upper left"); ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_06_04_R4_vs_R5_forecast.png", dpi=150, bbox_inches="tight"); plt.close()

# Interaction 효과의 시각화: 공장 수 효과가 *월별로* 다름
fig, ax = plt.subplots(figsize=(10, 5))
months_to_show = [1, 4, 7, 10]
month_names = {1: "1월", 4: "4월", 7: "7월", 10: "10월"}
colors_m = {1: "#3498db", 4: "#27ae60", 7: "#e74c3c", 10: "#e67e22"}
for m in months_to_show:
    sub = train_df[train_df.index.month == m]
    ax.scatter(sub["n_factories"], sub["consumption"], color=colors_m[m], s=40,
               label=month_names[m], alpha=0.8, edgecolors="black", lw=0.4)
    # 선형 fit per month
    z = np.polyfit(sub["n_factories"], sub["consumption"], 1)
    xs = np.linspace(sub["n_factories"].min(), sub["n_factories"].max(), 50)
    ax.plot(xs, np.polyval(z, xs), color=colors_m[m], ls="--", alpha=0.5)
ax.set_xlabel("등록 공장 수")
ax.set_ylabel("월별 전력 소비량 (GWh)")
ax.set_title("Interaction의 의미 — *공장 수 효과* 가 *월별로 다르다* (기울기 차이)")
ax.legend(); ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_06_05_interaction_meaning.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# Part 2: Random Forest variable importance
# ════════════════════════════════════════════════════════════════
print("\n=== Part 2: Random Forest variable importance ===")
df["y_lag12"] = df["consumption"].shift(12)
df["month_int"] = df.index.month
features = ["y_lag12", "month_int", "avg_temp", "days_in_month",
            "holidays_weekday", "n_factories", "log_covid"]
X_tr = df.loc["2012":"2021", features]
y_tr = df.loc["2012":"2021", "consumption"]
X_te = df.loc["2022":"2023", features]
y_te = df.loc["2022":"2023", "consumption"]

rf = RandomForestRegressor(n_estimators=100, max_depth=5, max_features=0.7,
                           random_state=42).fit(X_tr, y_tr)
xgb_m = XGBRegressor(n_estimators=100, learning_rate=0.1, max_depth=3,
                     random_state=42, verbosity=0).fit(X_tr, y_tr)
lgbm_m = LGBMRegressor(n_estimators=100, learning_rate=0.1, max_depth=3,
                       random_state=42, verbose=-1).fit(X_tr, y_tr)

rf_imp = rf.feature_importances_
xgb_imp = xgb_m.feature_importances_
lgbm_imp = lgbm_m.feature_importances_

# 세 모형의 중요도 비교 — horizontal bar
order = np.argsort(rf_imp)[::-1]
fig, axes = plt.subplots(1, 3, figsize=(13, 5))
for ax, imp, title, color in [
    (axes[0], rf_imp, "Random Forest", "#27ae60"),
    (axes[1], xgb_imp, "XGBoost", "#3498db"),
    (axes[2], lgbm_imp, "LightGBM", "#e74c3c"),
]:
    sort_idx = np.argsort(imp)[::-1]
    ax.barh(np.array(features)[sort_idx][::-1], imp[sort_idx][::-1], color=color)
    ax.set_title(f"{title} 변수 중요도")
    ax.set_xlabel("중요도")
    ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
plt.savefig(FIG/"fig_09_03_variable_importance.png", dpi=150, bbox_inches="tight"); plt.close()

print("Random Forest variable importance:")
for f, i in sorted(zip(features, rf_imp), key=lambda x: -x[1]):
    print(f"  {f:>20s}: {i:.4f}")

# RF 한 모형의 상세 — y_lag12 효과 시각화 (partial dependence)
from sklearn.inspection import PartialDependenceDisplay
fig, ax = plt.subplots(figsize=(8, 5))
PartialDependenceDisplay.from_estimator(rf, X_tr, ["y_lag12"],
                                          ax=ax, grid_resolution=30)
ax.set_title("Random Forest의 y_lag12 부분 의존성 (Partial Dependence)")
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_09_04_partial_dependence.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# Part 3: SHAP for LSTM (or LightGBM as proxy)
# ════════════════════════════════════════════════════════════════
print("\n=== Part 3: SHAP ===")
try:
    import shap
    explainer = shap.TreeExplainer(lgbm_m)
    shap_values = explainer.shap_values(X_te)

    # Summary plot
    plt.figure(figsize=(9, 5))
    shap.summary_plot(shap_values, X_te, show=False, plot_type="bar")
    plt.tight_layout()
    plt.savefig(FIG/"fig_10_03_shap_bar.png", dpi=150, bbox_inches="tight"); plt.close()

    plt.figure(figsize=(9, 5))
    shap.summary_plot(shap_values, X_te, show=False)
    plt.tight_layout()
    plt.savefig(FIG/"fig_10_04_shap_summary.png", dpi=150, bbox_inches="tight"); plt.close()

    # Force plot for one prediction
    plt.figure(figsize=(11, 3))
    shap.waterfall_plot(shap.Explanation(values=shap_values[0],
                                          base_values=explainer.expected_value,
                                          data=X_te.iloc[0].values,
                                          feature_names=features),
                        show=False, max_display=8)
    plt.tight_layout()
    plt.savefig(FIG/"fig_10_05_shap_waterfall.png", dpi=150, bbox_inches="tight"); plt.close()
    print("SHAP figures saved.")
except Exception as e:
    print(f"SHAP error: {e}")

# 결과 저장
results = {
    "R4_mape": mape4, "R5_mape": mape5, "R5b_mape": mape5b,
    "R4_r2": float(r4.rsquared), "R5_r2": float(r5.rsquared),
    "R5b_r2": float(r5b.rsquared),
    "rf_importance": dict(zip(features, [float(x) for x in rf_imp])),
    "xgb_importance": dict(zip(features, [float(x) for x in xgb_imp])),
    "lgbm_importance": dict(zip(features, [float(x) for x in lgbm_imp])),
}
with open(RES/"interaction_rf_shap.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("\nAll figures done.")
