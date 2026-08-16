"""
15_chapter7_figures.py — 7장 ARIMA 가족 심화 챕터용 그림 생성.
출력: figures/fig_07_*.png (10여 개)
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
for fname in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if any(f.name == fname for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = fname; break
plt.rcParams["axes.unicode_minus"] = False
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.arima_process import ArmaProcess
from common import FIG, ROOT, load_data, split, M

np.random.seed(42)

# ════════════════════════════════════════════════════════════════
# 1. AR(1) 시뮬레이션 — phi의 영향
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(3, 2, figsize=(12, 8))
phis = [0.9, 0.5, -0.7]
for i, phi in enumerate(phis):
    np.random.seed(42)
    ar = np.array([1, -phi])
    ma = np.array([1])
    process = ArmaProcess(ar, ma)
    y = process.generate_sample(nsample=200)
    axes[i,0].plot(y, color="#2c3e50", lw=1.2)
    axes[i,0].set_title(f"AR(1), φ = {phi}", fontsize=11)
    axes[i,0].grid(alpha=0.3)
    plot_acf(y, lags=20, ax=axes[i,1])
    axes[i,1].set_title(f"ACF of AR(1), φ = {phi}", fontsize=11)
fig.suptitle("AR(1) 모수 φ에 따른 시계열 패턴과 ACF", fontsize=13, y=1.00)
plt.tight_layout()
plt.savefig(FIG/"fig_07_04_ar1_simulation.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 2. AR(2) 시뮬레이션 — pseudo-cycle
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(12, 6))
configs = [
    ("AR(2): φ₁=0.6, φ₂=0.3 (안정·합)", [0.6, 0.3]),
    ("AR(2): φ₁=1.3, φ₂=-0.5 (사이클)", [1.3, -0.5]),
]
for i, (title, params) in enumerate(configs):
    np.random.seed(42)
    ar = np.r_[1, -np.array(params)]
    ma = np.array([1])
    process = ArmaProcess(ar, ma)
    y = process.generate_sample(nsample=200)
    axes[i,0].plot(y, color="#2c3e50", lw=1.2)
    axes[i,0].set_title(title, fontsize=11)
    axes[i,0].grid(alpha=0.3)
    plot_pacf(y, lags=20, ax=axes[i,1], method="ywm")
    axes[i,1].set_title(f"PACF (AR 차수 식별용)", fontsize=11)
fig.suptitle("AR(2): 모수에 따라 단조 감쇠 또는 사이클이 나옴", fontsize=13, y=1.00)
plt.tight_layout()
plt.savefig(FIG/"fig_07_05_ar2_simulation.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 3. MA(1), MA(2) 시뮬레이션
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(12, 6))
configs = [
    ("MA(1): θ = 0.7", [0.7]),
    ("MA(2): θ₁=0.5, θ₂=0.3", [0.5, 0.3]),
]
for i, (title, params) in enumerate(configs):
    np.random.seed(42)
    ar = np.array([1])
    ma = np.r_[1, np.array(params)]
    process = ArmaProcess(ar, ma)
    y = process.generate_sample(nsample=200)
    axes[i,0].plot(y, color="#2c3e50", lw=1.2)
    axes[i,0].set_title(title, fontsize=11)
    axes[i,0].grid(alpha=0.3)
    plot_acf(y, lags=20, ax=axes[i,1])
    axes[i,1].set_title("ACF (MA 차수 식별용 — q에서 절단)", fontsize=11)
fig.suptitle("MA(q): ACF가 lag q 이후 0으로 절단됨", fontsize=13, y=1.00)
plt.tight_layout()
plt.savefig(FIG/"fig_07_06_ma_simulation.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 4. ACF/PACF 식별 패턴 종합 표 (개념 다이어그램)
# ════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 6))
table_data = [
    ["모형", "ACF 패턴", "PACF 패턴", "식별 결정"],
    ["AR(p)",
     "꼬리가 *감쇠* (지수·사인)",
     "lag p에서 *절단*",
     "PACF의 절단 lag = p"],
    ["MA(q)",
     "lag q에서 *절단*",
     "꼬리가 *감쇠*",
     "ACF의 절단 lag = q"],
    ["ARMA(p,q)",
     "꼬리가 *감쇠*",
     "꼬리가 *감쇠*",
     "AIC/BIC로 p,q 선택"],
    ["랜덤워크(I(1))",
     "1에 가깝게 매우 천천히 감쇠",
     "lag 1에 큰 값, 이후 작음",
     "차분 후 다시 식별"],
    ["계절성 (m=12)",
     "lag 12, 24, 36에서 큰 값",
     "lag 12에서 큰 값",
     "계절 차분 D=1, P/Q 식별"],
]
colors = [["#2c3e50"] + ["white"]*3] + [["#34495e"] + ["#ecf0f1"]*3 for _ in range(5)]
table = ax.table(cellText=table_data, cellColours=colors,
                  cellLoc="left", loc="center",
                  colWidths=[0.18, 0.27, 0.27, 0.28])
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2.0)
for i in range(4):
    table[0, i].set_text_props(color="white", fontweight="bold")
ax.axis("off")
ax.set_title("ACF/PACF 패턴 식별 표 — Box-Jenkins 절차의 핵심 도구", fontsize=13, pad=20)
plt.tight_layout()
plt.savefig(FIG/"fig_07_07_identification_table.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 5. 차분의 효과 — 우리 데이터에 적용
# ════════════════════════════════════════════════════════════════
df = load_data()
y = df.loc["2012":"2021", "consumption"]
fig, axes = plt.subplots(4, 1, figsize=(11, 9))
diff_specs = [
    ("원시계열 (비정상)", y),
    ("1차 차분 (Δy_t = y_t - y_{t-1}, 추세 제거)", y.diff().dropna()),
    ("계절 차분 (Δ₁₂y_t, 계절성 제거)", y.diff(12).dropna()),
    ("이중 차분 (Δ·Δ₁₂y_t, 모두 제거)", y.diff().diff(12).dropna()),
]
colors = ["#2c3e50", "#3498db", "#e67e22", "#27ae60"]
for i, (ax, (name, series), c) in enumerate(zip(axes, diff_specs, colors)):
    ax.plot(series.index, series.values, color=c, lw=1.2)
    ax.set_title(name, fontsize=11)
    if i == 0:
        y_min, y_max = series.min(), series.max()
        padding = (y_max - y_min) * 0.06
        ax.set_ylim(y_min - padding, y_max + padding)
    else:
        ax.axhline(0, color="k", lw=0.4)
    ax.grid(alpha=0.3)
fig.suptitle("차분의 효과 — 한국 월별 전력소비 (2012-2021)", fontsize=13, y=1.00)
plt.tight_layout()
plt.savefig(FIG/"fig_07_08_differencing_effect.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 6. SARIMA 적합 후 잔차 4중 진단
# ════════════════════════════════════════════════════════════════
train = df.loc["2012":"2021", "consumption"]
test  = df.loc["2022":"2023", "consumption"]
sarima = SARIMAX(train, order=(0,1,2), seasonal_order=(0,1,1,M),
                  enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
res = sarima.resid.iloc[sarima.loglikelihood_burn:]

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
axes[0,0].plot(res.index, res.values, color="#2c3e50", lw=1.0)
axes[0,0].axhline(0, color="k", lw=0.4)
axes[0,0].set_title("잔차의 시계열 — 패턴이 없어야 함"); axes[0,0].grid(alpha=0.3)
axes[0,1].hist(res, bins=20, color="#3498db", edgecolor="black", density=True)
mu, sig = res.mean(), res.std()
xs = np.linspace(res.min(), res.max(), 100)
axes[0,1].plot(xs, 1/(sig*np.sqrt(2*np.pi))*np.exp(-(xs-mu)**2/(2*sig**2)),
                color="red", lw=2, label="정규분포")
axes[0,1].set_title("잔차 히스토그램 — 정규분포 모양"); axes[0,1].legend()
plot_acf(res, lags=24, ax=axes[1,0])
axes[1,0].set_title("잔차 ACF — 대부분의 막대가 신뢰구간 안")
from scipy import stats
stats.probplot(res, dist="norm", plot=axes[1,1])
axes[1,1].set_title("Q-Q 플롯 — 직선에 가까워야 함")
axes[1,1].grid(alpha=0.3)
fig.suptitle("SARIMA(0,1,2)(0,1,1)₁₂ 잔차 4종 진단", fontsize=13, y=1.00)
plt.tight_layout()
plt.savefig(FIG/"fig_07_09_residual_diagnostics.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 7. AIC/BIC 모형 선택 비교 (SARIMA 그리드)
# ════════════════════════════════════════════════════════════════
results = []
for p in [0,1,2]:
    for q in [0,1,2]:
        for P in [0,1]:
            for Q in [0,1]:
                try:
                    m = SARIMAX(train, order=(p,1,q), seasonal_order=(P,1,Q,M),
                                 enforce_stationarity=False,
                                 enforce_invertibility=False).fit(disp=False)
                    results.append({
                        "model": f"({p},1,{q})({P},1,{Q})",
                        "AIC": m.aic, "BIC": m.bic,
                    })
                except Exception: pass

results_df = pd.DataFrame(results).sort_values("AIC").reset_index(drop=True)
top10 = results_df.head(12)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
y_pos = range(len(top10))
axes[0].barh(y_pos, top10["AIC"], color="#3498db")
axes[0].set_yticks(y_pos); axes[0].set_yticklabels(top10["model"], fontsize=8)
axes[0].invert_yaxis()
axes[0].set_xlabel("AIC"); axes[0].set_title("AIC 기준 상위 12개 SARIMA 모형")
axes[0].grid(alpha=0.3, axis="x")

# AIC vs BIC 산점도
axes[1].scatter(results_df["AIC"], results_df["BIC"], color="#27ae60", s=30, alpha=0.6)
axes[1].set_xlabel("AIC"); axes[1].set_ylabel("BIC")
axes[1].set_title("AIC vs BIC: 두 기준이 같은 결정?")
axes[1].plot([results_df["AIC"].min(), results_df["AIC"].max()],
              [results_df["AIC"].min(), results_df["AIC"].max()], "k--", alpha=0.4, label="y=x")
axes[1].grid(alpha=0.3); axes[1].legend()
plt.tight_layout()
plt.savefig(FIG/"fig_07_10_aic_bic.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 8. SARIMAX 외생변수 계수 시각화 (forest plot)
# ════════════════════════════════════════════════════════════════
exog_cols = ["avg_temp", "days_in_month", "holidays_weekday",
             "n_factories", "log_covid"]
exog_train = df.loc[train.index, exog_cols]
exog_valid = df.loc[test.index, exog_cols]
sarimax = SARIMAX(train, exog=exog_train, order=(1,1,1),
                   seasonal_order=(1,1,1,M),
                   enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)

coefs, ses = [], []
for c in exog_cols:
    coefs.append(sarimax.params[c])
    ses.append(sarimax.bse[c])
coefs = np.array(coefs); ses = np.array(ses)

fig, ax = plt.subplots(figsize=(9, 4.5))
y_pos = range(len(exog_cols))
colors_ = ["#27ae60" if abs(c/s) > 1.96 else "#bdc3c7" for c, s in zip(coefs, ses)]
ax.errorbar(coefs, y_pos, xerr=1.96*ses, fmt="o", color="black",
            ecolor="gray", capsize=4, markersize=8)
for i, c in enumerate(colors_):
    ax.scatter(coefs[i], i, color=c, s=80, zorder=3, edgecolor="black")
ax.axvline(0, color="red", ls="--", alpha=0.6, label="0 (효과 없음)")
ax.set_yticks(y_pos); ax.set_yticklabels(exog_cols)
ax.set_xlabel("계수 추정값 (95% 신뢰구간)")
ax.set_title("SARIMAX 외생변수 효과 — 0을 포함하면 통계적 유의성 없음")
ax.legend(); ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
plt.savefig(FIG/"fig_07_11_sarimax_coefs.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 9. SARIMAX 외생변수 부분 효과 (한 변수의 효과 시각화)
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
# 공장 수 vs 소비
ax = axes[0]
ax.scatter(df.loc[train.index, "n_factories"], train.values,
            color="#16a085", s=20, alpha=0.6)
ax.set_xlabel("등록 공장 수"); ax.set_ylabel("월별 전력소비 (GWh)")
ax.set_title(f"공장 수 vs 소비 (SARIMAX 계수: {sarimax.params['n_factories']:.4f})")
ax.grid(alpha=0.3)
# 기온 vs 소비 (U자)
ax = axes[1]
ax.scatter(df.loc[train.index, "avg_temp"], train.values,
            c=df.loc[train.index].index.month, cmap="hsv", s=22, alpha=0.7,
            edgecolors="black", lw=0.3)
ax.set_xlabel("평균 기온 (℃)"); ax.set_ylabel("월별 전력소비 (GWh)")
ax.set_title(f"기온 vs 소비 (SARIMAX는 선형 계수만, U자는 못 잡음)")
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_07_12_exog_partial.png", dpi=150, bbox_inches="tight"); plt.close()

# ════════════════════════════════════════════════════════════════
# 10. SARIMAX 예측 + 신뢰구간 시각화
# ════════════════════════════════════════════════════════════════
forecast_obj = sarimax.get_forecast(len(test), exog=exog_valid)
fc_mean = forecast_obj.predicted_mean
fc_ci   = forecast_obj.conf_int(alpha=0.20)  # 80% 구간
fc_mean.index = test.index
fc_ci.index = test.index

fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(train.iloc[-12:].index, train.iloc[-12:].values,
         color="#7f8c8d", lw=1.2, alpha=0.6, label="학습 (최근 1년)")
ax.plot(test.index, test.values, color="black", lw=2.5, label="실제 (2022-2023)")
ax.plot(fc_mean.index, fc_mean.values, color="#e74c3c", lw=2.0, label="SARIMAX 예측")
ax.fill_between(fc_mean.index, fc_ci.iloc[:,0], fc_ci.iloc[:,1],
                 color="#e74c3c", alpha=0.18, label="80% 예측구간")
ax.set_title("SARIMAX 24개월 예측과 80% 예측구간")
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left"); ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_07_13_sarimax_with_ci.png", dpi=150, bbox_inches="tight"); plt.close()

print("Chapter 7 figures done.")
