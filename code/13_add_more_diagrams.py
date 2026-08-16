"""
13_add_more_diagrams.py — 추가 개념·요약 그림.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager
for fname in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if any(f.name == fname for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = fname; break
plt.rcParams["axes.unicode_minus"] = False
from common import FIG

# === 1. 7단계 시계열 예측 절차 다이어그램 ===
fig, ax = plt.subplots(figsize=(8, 10))
steps = [
    ("1. 문제 정의\n누가·무엇을·언제까지", "#3498db"),
    ("2. 데이터 수집\n종속 + 외생변수", "#9b59b6"),
    ("3. 데이터 분할\n학습·검증 구간", "#f1c40f"),
    ("4. 탐색적 분석 (EDA)\n학습 구간만 분석", "#e67e22"),
    ("5. 모형 적합과 예측\n적합·검증 구간 예측", "#27ae60"),
    ("6. 평가·진단\nMAPE·잔차", "#e74c3c"),
    ("7. 운영\n모니터링·재학습", "#16a085"),
]
y_centers = np.linspace(9.0, 1.4, len(steps))
for i, ((lab, c), yc) in enumerate(zip(steps, y_centers)):
    rect = FancyBboxPatch((1, yc-0.5), 5.5, 1.0,
                          boxstyle="round,pad=0.04",
                          edgecolor="black", facecolor=c, alpha=0.4, lw=2)
    ax.add_patch(rect)
    ax.text(3.75, yc, lab, ha="center", va="center", fontsize=11.5, fontweight="bold")
    if i < len(steps)-1:
        ax.annotate("", xy=(3.75, y_centers[i+1]+0.55),
                    xytext=(3.75, yc-0.55),
                    arrowprops=dict(arrowstyle="->", lw=2.5, color="#2c3e50"))
ax.text(3.75, 0.25,
        "※ 분석·평가 결과에 따라 문제 정의와 데이터 수집 단계로 되돌아갈 수 있음",
        ha="center", va="center", fontsize=8.5, color="#34495e")
ax.set_xlim(-0.5, 7); ax.set_ylim(0, 10.5)
ax.axis("off")
ax.set_title("시계열 예측의 7단계 절차", fontsize=14)
plt.savefig(FIG/"fig_03_01_project_steps.png", dpi=150, bbox_inches="tight"); plt.close()

# === 2. 평가지표 비교 (MAE/RMSE/MAPE/sMAPE) ===
np.random.seed(0)
n = 100
a = np.cumsum(np.random.randn(n)) + 100
f = a + np.random.normal(0, 5, n)
fig, axes = plt.subplots(2, 2, figsize=(11, 7))
mae = np.abs(a - f); rmse_s = (a - f)**2
mape = np.abs((a - f) / a) * 100
smape = 2*np.abs(a - f)/(np.abs(a)+np.abs(f)) * 100
for ax, vals, name, color in [
    (axes[0,0], mae, "MAE 분포", "#3498db"),
    (axes[0,1], np.sqrt(rmse_s), "√MSE per point", "#e67e22"),
    (axes[1,0], mape, "MAPE (%) 분포", "#27ae60"),
    (axes[1,1], smape, "sMAPE (%) 분포", "#9b59b6"),
]:
    ax.hist(vals, bins=20, color=color, alpha=0.7, edgecolor="black")
    ax.set_title(f"{name}, 평균 = {vals.mean():.2f}")
    ax.grid(alpha=0.3)
fig.suptitle("정확도 지표 4종의 분포 비교 (모의 데이터)", fontsize=13, y=1.02)
plt.tight_layout()
plt.savefig(FIG/"fig_03_02_metrics.png", dpi=150, bbox_inches="tight"); plt.close()

# === 3. 분해 모형 (가법 vs 승법) 비교 ===
t = np.arange(120)
trend = 100 + 0.5*t
season_amp_const = 15*np.sin(2*np.pi*t/12)
season_amp_prop  = (0.15*trend)*np.sin(2*np.pi*t/12)
add  = trend + season_amp_const
mul  = trend + season_amp_prop

fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
axes[0].plot(t, add, color="#3498db", lw=1.8)
axes[0].set_title("가법 분해 시계열: 진폭이 시간에 따라 일정", fontsize=12)
axes[0].set_ylabel("값"); axes[0].grid(alpha=0.3)
axes[1].plot(t, mul, color="#e67e22", lw=1.8)
axes[1].set_title("승법 분해 시계열: 진폭이 수준에 비례해 증가", fontsize=12)
axes[1].set_xlabel("시간"); axes[1].set_ylabel("값"); axes[1].grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_05_02_add_vs_mul.png", dpi=150, bbox_inches="tight"); plt.close()

# === 4. 학습/검증 분할 일러스트 (확장 vs 롤링) ===
fig, axes = plt.subplots(2, 1, figsize=(11, 5.5))
N = 70
for kind, ax in [("확장 윈도우", axes[0]), ("롤링 윈도우", axes[1])]:
    for i in range(5):
        if kind == "확장 윈도우":
            tr_start, tr_end = 0, 30+i*8
            te_start, te_end = 30+i*8, 30+i*8+8
        else:
            tr_start, tr_end = i*8, 30+i*8
            te_start, te_end = 30+i*8, 30+i*8+8
        y_pos = 0.6*i
        ax.barh(y_pos, tr_end-tr_start, left=tr_start, height=0.4,
                color="#3498db", edgecolor="black", label="학습" if i==0 else None)
        ax.barh(y_pos, te_end-te_start, left=te_start, height=0.4,
                color="#e74c3c", edgecolor="black", label="검증" if i==0 else None)
        ax.text(-3, y_pos, f"Split {i+1}", va="center", fontsize=9, ha="right")
    ax.set_xlim(-8, N); ax.set_ylim(-0.4, 3.2)
    ax.set_title(f"{kind} 교차검증", fontsize=12)
    ax.legend(loc="upper right")
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
axes[1].set_xlabel("시간 (개월)")
plt.tight_layout()
plt.savefig(FIG/"fig_03_03_cv_extend_vs_rolling.png", dpi=150, bbox_inches="tight"); plt.close()

# === 5. LSTM 게이트 흐름 다이어그램 ===
fig, ax = plt.subplots(figsize=(11, 5))
# 셀 상태 선
ax.annotate("", xy=(10, 3.5), xytext=(0, 3.5),
            arrowprops=dict(arrowstyle="->", lw=3, color="#e74c3c"))
ax.text(5, 4, "셀 상태 C_t (선형 경로, 그래디언트 보존)",
        ha="center", fontsize=10, color="#c0392b", fontweight="bold")

# 게이트 박스
gates = [
    ("Forget\nGate", 2, 1.5, "#3498db"),
    ("Input\nGate", 4.5, 1.5, "#27ae60"),
    ("Output\nGate", 7.5, 1.5, "#f39c12"),
]
for lab, x, y, c in gates:
    rect = FancyBboxPatch((x-0.6, y-0.5), 1.2, 1.0,
                          boxstyle="round,pad=0.04",
                          edgecolor="black", facecolor=c, alpha=0.5, lw=1.5)
    ax.add_patch(rect)
    ax.text(x, y, lab, ha="center", va="center", fontsize=10, fontweight="bold")
    ax.annotate("", xy=(x, 2.9), xytext=(x, 2.0),
                arrowprops=dict(arrowstyle="->", lw=1.5))

ax.text(2, 0.3, "잊을 정보\n결정", ha="center", fontsize=8.5, color="#2980b9")
ax.text(4.5, 0.3, "새 정보\n받아들임", ha="center", fontsize=8.5, color="#16a085")
ax.text(7.5, 0.3, "출력 선택", ha="center", fontsize=8.5, color="#d68910")

# 입력 x_t
ax.text(0.5, 1.0, "x_t", fontsize=12, fontweight="bold")
ax.annotate("", xy=(1.4, 1.5), xytext=(0.8, 1.0),
            arrowprops=dict(arrowstyle="->", color="#7f8c8d"))

# 출력 h_t
ax.text(9.5, 2.5, "h_t", fontsize=12, fontweight="bold")
ax.annotate("", xy=(9.3, 2.5), xytext=(8.0, 2.0),
            arrowprops=dict(arrowstyle="->", color="#7f8c8d"))

ax.set_xlim(0, 11); ax.set_ylim(-0.3, 4.5)
ax.axis("off")
ax.set_title("LSTM 셀의 구조: 셀 상태 + 3개의 게이트", fontsize=13)
plt.savefig(FIG/"fig_10_02_lstm_gates.png", dpi=150, bbox_inches="tight"); plt.close()

# === 6. 본 책 모형 전체 비교 표 시각화 (정리) ===
mapes = {
    "Mean": 6.98, "Naïve": 11.79, "Drift": 13.06, "Seasonal Naïve": 2.44,
    "SES": 6.25, "Holt": 6.58, "HW additive": 4.10, "HW multiplicative": 3.91,
    "회귀 R1": 6.76, "회귀 R2": 2.74, "회귀 R5": 2.01,
    "AR(1)": 9.77, "ARMA(1,1)": 6.67, "ARIMA": 6.42,
    "SARIMA": 4.60, "SARIMAX": 3.09,
    "RF": 3.87, "XGBoost": 3.67, "LightGBM": 3.50,
    "RNN": 3.73, "LSTM": 3.28, "Prophet": 4.00,
    "HW+LSTM": 3.56, "HW+LGBM+LSTM": 3.23, "SARIMAX+LSTM": 2.85,
}
sorted_m = sorted(mapes.items(), key=lambda x: x[1])
fig, ax = plt.subplots(figsize=(10, 9))
names = [n for n, _ in sorted_m]
values = [v for _, v in sorted_m]
colors = ["#27ae60" if v < 2.5 else "#3498db" if v < 4 else
           "#f39c12" if v < 6 else "#e74c3c" for v in values]
ax.barh(names, values, color=colors)
ax.invert_yaxis()
ax.set_xlabel("MAPE (%)")
ax.set_title("본 책에서 다룬 모든 모형의 검증 MAPE (낮을수록 좋음)", fontsize=13)
for i, v in enumerate(values):
    ax.text(v+0.05, i, f"{v:.2f}%", va="center", fontsize=8)
ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
plt.savefig(FIG/"fig_13_01_all_models.png", dpi=150, bbox_inches="tight"); plt.close()

print("Additional diagrams done.")
