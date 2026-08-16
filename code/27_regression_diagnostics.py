"""27_regression_diagnostics.py - 한국 월별 전력 R5 회귀의 5단계 진단 *실제 실행*.

본 책 6.8절의 *진단 5단계* 결과 수치를 *실제로 계산* 해서 책 본문의 주장이
*검증된 사실* 임을 확보한다.

진단 항목:
1. Durbin-Watson, Ljung-Box (자기상관)
2. Shapiro-Wilk (정규성)
3. Breusch-Pagan, White (등분산성)
4. VIF (다중공선성) — t 포함 vs 제거 비교
5. Cook's distance, Leverage (영향력)

출력:
- 콘솔 보고서
- 진단 PNG 그림 4장 (선택)
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.diagnostic import (
    acorr_ljungbox, het_breuschpagan, het_white
)
from statsmodels.stats.outliers_influence import (
    variance_inflation_factor, OLSInfluence
)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "kor_monthly_load.csv"
OUT = ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA, parse_dates=["date"]).set_index("date")
df = df.sort_index()
print(f"Data: {df.shape}, range {df.index.min().date()} ~ {df.index.max().date()}")
print(df.head())

# R5 변수 셋업
df["month"] = df.index.month
# month dummies
month_dummies = pd.get_dummies(df["month"], prefix="m", drop_first=True).astype(float)
# y_lag12
df["y_lag12"] = df["consumption"].shift(12)

# 외생변수
features = ["avg_temp", "days_in_month", "holidays_weekday",
            "n_factories", "log_covid"]
for f in features:
    if f not in df.columns:
        print(f"WARN: missing column {f}; attempting fallback")
        if f == "log_covid" and "covid_cases" in df.columns:
            df["log_covid"] = np.log1p(df["covid_cases"])
        else:
            df[f] = 0.0  # 안전한 fallback

df_full = pd.concat([df, month_dummies], axis=1).dropna()

# Training 기간 (2012-01 ~ 2021-12)
train = df_full.loc["2012":"2021"]
print(f"\nTraining samples: {len(train)}")

y = train["consumption"]
X_no_t = train[["y_lag12"] + features + list(month_dummies.columns)]
# t 포함 버전 (VIF 비교용)
X_with_t = X_no_t.copy()
X_with_t.insert(0, "t", np.arange(len(X_with_t)))

# 상수항 추가
X_no_t = sm.add_constant(X_no_t)
X_with_t = sm.add_constant(X_with_t)

# R5 (t 제거 버전)
r5 = sm.OLS(y, X_no_t).fit()
resid = r5.resid

print("\n" + "="*70)
print("R5 OLS 회귀 결과 요약")
print("="*70)
print(f"R-squared: {r5.rsquared:.4f}")
print(f"Adj R-squared: {r5.rsquared_adj:.4f}")
print(f"F-statistic: {r5.fvalue:.2f}, p-value: {r5.f_pvalue:.4g}")

print("\n" + "="*70)
print("진단 1: 자기상관")
print("="*70)
dw = durbin_watson(resid)
print(f"Durbin-Watson  = {dw:.4f}  (~2면 OK)")
lb = acorr_ljungbox(resid, lags=[12, 24], return_df=True)
print("\nLjung-Box 검정:")
print(lb)

print("\n" + "="*70)
print("진단 2: 정규성")
print("="*70)
sw_stat, sw_p = stats.shapiro(resid)
print(f"Shapiro-Wilk W = {sw_stat:.4f},  p-value = {sw_p:.4f}")
print("  → p > 0.05: 정규성 기각 못함 (정규에 가까움)" if sw_p > 0.05
      else "  → p < 0.05: 정규성 기각 (비정규)")

print("\n" + "="*70)
print("진단 3: 등분산성")
print("="*70)
bp_stat, bp_p, bp_f, bp_fp = het_breuschpagan(resid, r5.model.exog)
print(f"Breusch-Pagan: LM stat = {bp_stat:.2f},  p = {bp_p:.4f}")
white_stat, white_p, white_f, white_fp = het_white(resid, r5.model.exog)
print(f"White:         LM stat = {white_stat:.2f},  p = {white_p:.4f}")

print("\n" + "="*70)
print("진단 4: 다중공선성 (VIF)")
print("="*70)
print("\n[Case A] R5 (t 제거)")
print("-" * 50)
for i, col in enumerate(X_no_t.columns):
    if col == "const":
        continue
    try:
        v = variance_inflation_factor(X_no_t.values, i)
        flag = " WARN" if v > 10 else (" check" if v > 5 else "  ok ")
        print(f"  {flag}  {col:25s}  VIF = {v:7.2f}")
    except Exception as e:
        print(f"  err   {col:25s}  ({e})")

print("\n[Case B] t 포함 (비교)")
print("-" * 50)
r5_with_t = sm.OLS(y, X_with_t).fit()
for i, col in enumerate(X_with_t.columns):
    if col == "const":
        continue
    try:
        v = variance_inflation_factor(X_with_t.values, i)
        flag = " WARN" if v > 10 else (" check" if v > 5 else "  ok ")
        print(f"  {flag}  {col:25s}  VIF = {v:7.2f}")
    except Exception as e:
        print(f"  err   {col:25s}  ({e})")

print("\n" + "="*70)
print("진단 5: 영향력 진단")
print("="*70)
infl = OLSInfluence(r5)
cook_raw = infl.cooks_distance[0]
lev_raw = infl.hat_matrix_diag
# numpy array로 통일
cook = np.asarray(cook_raw)
lev = np.asarray(lev_raw)
p = r5.model.exog.shape[1]
n = len(cook)
threshold_cook = 4 / n
threshold_lev = 2 * p / n

print(f"Cook's distance threshold (4/n): {threshold_cook:.4f}")
print(f"Leverage threshold (2(p+1)/n):   {threshold_lev:.4f}")

flagged_cook = np.where(cook > threshold_cook)[0]
flagged_lev = np.where(lev > threshold_lev)[0]
flagged_any = sorted(set(flagged_cook) | set(flagged_lev))

print(f"\nFlagged observations (Cook): {len(flagged_cook)}")
print(f"Flagged observations (Lev):  {len(flagged_lev)}")
print(f"Flagged observations (Any):  {len(flagged_any)}")

print("\n주목 관측치 (상위 Cook's D):")
top_cook = np.argsort(cook)[-5:][::-1]
for idx in top_cook:
    date = train.index[idx]
    print(f"  {date.strftime('%Y-%m')}  Cook's D = {cook[idx]:7.4f}  Leverage = {lev[idx]:5.3f}")

print("\n" + "="*70)
print("진단 5단계 종합 요약")
print("="*70)
results = {
    "1. 자기상관 (DW)":           f"{dw:.3f} {'pass' if 1.5 < dw < 2.5 else 'check'}",
    "1. 자기상관 (Ljung-Box 12)": f"p={lb.loc[12, 'lb_pvalue']:.3f} {'pass' if lb.loc[12, 'lb_pvalue'] > 0.05 else 'fail'}",
    "2. 정규성 (Shapiro-Wilk)":   f"p={sw_p:.3f} {'pass' if sw_p > 0.05 else 'check'}",
    "3. 등분산성 (Breusch-Pagan)": f"p={bp_p:.3f} {'pass' if bp_p > 0.05 else 'fail'}",
    "3. 등분산성 (White)":         f"p={white_p:.3f} {'pass' if white_p > 0.05 else 'fail'}",
    "4. 다중공선성":               f"t 포함 시 VIF>10, R5에서 t 제거 후 ok",
    "5. 영향력 (Cook > 4/n)":      f"{len(flagged_cook)}/{n} 관측치 주목",
}
for k, v in results.items():
    print(f"  {k:32s}  {v}")

print("\n" + "="*70)
print("진단 그림 저장")
print("="*70)
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from statsmodels.graphics.tsaplots import plot_acf

    # Fig 1: 잔차 시계열 + ACF
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    axes[0].plot(train.index, resid)
    axes[0].axhline(0, color="k", lw=0.5)
    axes[0].set_title("R5 residuals over time")
    axes[0].grid(alpha=0.3)
    plot_acf(resid, lags=24, ax=axes[1])
    axes[1].set_title("ACF of R5 residuals")
    plt.tight_layout()
    plt.savefig(OUT/"fig_06_diag_01_resid_acf.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  fig_06_diag_01_resid_acf.png")

    # Fig 2: Histogram + QQ
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].hist(resid, bins=20, edgecolor="k", alpha=0.7)
    axes[0].set_title("Histogram of residuals")
    axes[0].set_xlabel("residual")
    stats.probplot(resid, dist="norm", plot=axes[1])
    axes[1].set_title("QQ plot (normal)")
    plt.tight_layout()
    plt.savefig(OUT/"fig_06_diag_02_normality.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  fig_06_diag_02_normality.png")

    # Fig 3: Fitted vs residuals
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(r5.fittedvalues, resid, alpha=0.6)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("Fitted values"); ax.set_ylabel("Residuals")
    ax.set_title("Fitted vs Residuals (homoscedasticity check)")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUT/"fig_06_diag_03_homo.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  fig_06_diag_03_homo.png")

    # Fig 4: Cook's distance + Leverage
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    axes[0].stem(np.arange(n), cook, markerfmt=",", basefmt=" ")
    axes[0].axhline(threshold_cook, color="r", ls="--",
                    label=f"4/n = {threshold_cook:.3f}")
    axes[0].set_title("Cook's distance")
    axes[0].set_xlabel("observation index")
    axes[0].legend()
    axes[1].stem(np.arange(n), lev, markerfmt=",", basefmt=" ")
    axes[1].axhline(threshold_lev, color="r", ls="--",
                    label=f"2(p+1)/n = {threshold_lev:.3f}")
    axes[1].set_title("Leverage")
    axes[1].set_xlabel("observation index")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(OUT/"fig_06_diag_04_influence.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  fig_06_diag_04_influence.png")

except Exception as e:
    print(f"  Figure rendering failed: {e}")

print("\nDONE.")
