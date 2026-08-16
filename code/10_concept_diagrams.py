"""
10_concept_diagrams.py — 개념 다이어그램 (그림으로 직관 설명).
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from common import FIG

# === 1. 시계열 4성분 도식 ===
np.random.seed(42)
t = np.arange(120)
trend = 100 + 0.5*t
season = 15*np.sin(2*np.pi*t/12)
noise = np.random.normal(0, 5, 120)
obs = trend + season + noise

fig, axes = plt.subplots(4, 1, figsize=(10, 8), sharex=True)
axes[0].plot(t, obs, color="#2c3e50", lw=1.5)
axes[0].set_title("관측 시계열 = 추세 + 계절 + 잔차", fontsize=13)
axes[0].set_ylabel("관측값", fontsize=11)
axes[1].plot(t, trend, color="#27ae60", lw=2)
axes[1].set_ylabel("추세", fontsize=11)
axes[2].plot(t, season, color="#e67e22", lw=2)
axes[2].set_ylabel("계절", fontsize=11)
axes[3].plot(t, noise, color="#7f8c8d", lw=1.2)
axes[3].axhline(0, color="k", lw=0.5)
axes[3].set_ylabel("잔차", fontsize=11)
axes[3].set_xlabel("시간 (개월)")
for ax in axes: ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_concept_01_decomposition.png", dpi=150); plt.close()

# === 2. AR(p) 도식 — 과거값에서 화살표 ===
fig, ax = plt.subplots(figsize=(10, 3.5))
xs = np.arange(7)
ys = [0.6, 0.7, 0.5, 0.8, 0.9, 0.85, 0.95]
labels = [r"$y_{t-6}$", r"$y_{t-5}$", r"$y_{t-4}$", r"$y_{t-3}$",
          r"$y_{t-2}$", r"$y_{t-1}$", r"$y_{t}$"]
ax.scatter(xs[:-1], ys[:-1], s=400, color="#bdc3c7", edgecolors="black", zorder=3)
ax.scatter(xs[-1], ys[-1], s=600, color="#e74c3c", edgecolors="black", zorder=3)
for x, y, lab in zip(xs, ys, labels):
    ax.text(x, y, lab, ha="center", va="center", fontsize=11)
# AR(2) arrows: y_{t-1}, y_{t-2} -> y_t
for src in [4, 5]:  # t-2, t-1
    ax.annotate("", xy=(xs[-1]-0.18, ys[-1]+0.02),
                xytext=(xs[src]+0.18, ys[src]+0.02),
                arrowprops=dict(arrowstyle="->", color="#e74c3c", lw=2))
ax.text(5.5, 1.15, "AR(2): 직전 2개 과거값이 영향",
        fontsize=12, fontweight="bold", color="#c0392b", ha="center")
ax.set_xlim(-0.5, 7); ax.set_ylim(0.3, 1.3)
ax.axis("off")
ax.set_title("AR(p) 모형의 직관: 과거 p개 값으로 현재를 설명", fontsize=13)
plt.savefig(FIG/"fig_concept_02_ar.png", dpi=150); plt.close()

# === 3. MA(q) 도식 — 과거 오차에서 화살표 ===
fig, ax = plt.subplots(figsize=(10, 3.5))
xs = np.arange(7)
ys = [0.6, 0.7, 0.5, 0.8, 0.9, 0.85, 0.95]
err_labels = [r"$\varepsilon_{t-6}$", r"$\varepsilon_{t-5}$", r"$\varepsilon_{t-4}$",
              r"$\varepsilon_{t-3}$", r"$\varepsilon_{t-2}$", r"$\varepsilon_{t-1}$",
              r"$y_{t}$"]
ax.scatter(xs[:-1], ys[:-1], s=400, color="#ecf0f1", edgecolors="#7f8c8d", linestyle="--", zorder=3)
ax.scatter(xs[-1], ys[-1], s=600, color="#3498db", edgecolors="black", zorder=3)
for x, y, lab in zip(xs, ys, err_labels):
    ax.text(x, y, lab, ha="center", va="center", fontsize=10)
for src in [4, 5]:
    ax.annotate("", xy=(xs[-1]-0.18, ys[-1]+0.02),
                xytext=(xs[src]+0.18, ys[src]+0.02),
                arrowprops=dict(arrowstyle="->", color="#3498db", lw=2))
ax.text(5.5, 1.15, "MA(2): 직전 2개의 '깜짝 오차'가 영향",
        fontsize=12, fontweight="bold", color="#2980b9", ha="center")
ax.set_xlim(-0.5, 7); ax.set_ylim(0.3, 1.3)
ax.axis("off")
ax.set_title("MA(q) 모형의 직관: 과거 q개 잔차로 현재를 설명", fontsize=13)
plt.savefig(FIG/"fig_concept_03_ma.png", dpi=150); plt.close()

# === 4. ARIMA 구성 요소 도식 ===
fig, ax = plt.subplots(figsize=(11, 4))
boxes = [("AR(p)\n과거 p개\n관측값", 1, "#e74c3c"),
         ("I(d)\nd번 차분\n(추세 제거)", 4, "#f39c12"),
         ("MA(q)\n과거 q개\n오차항", 7, "#3498db")]
for lab, x, c in boxes:
    rect = FancyBboxPatch((x-0.9, 0.3), 1.8, 1.0, boxstyle="round,pad=0.04",
                          edgecolor="black", facecolor=c, alpha=0.4, lw=2)
    ax.add_patch(rect)
    ax.text(x, 0.8, lab, ha="center", va="center", fontsize=11, fontweight="bold")
# 화살표
for x in [2.0, 5.0]:
    ax.annotate("", xy=(x+1.0, 0.8), xytext=(x, 0.8),
                arrowprops=dict(arrowstyle="->", lw=2.5, color="#2c3e50"))
ax.text(4, -0.1, "ARIMA(p, d, q) — 세 부품의 결합", ha="center",
        fontsize=14, fontweight="bold", color="#2c3e50")
ax.set_xlim(0, 8.5); ax.set_ylim(-0.4, 1.8)
ax.axis("off")
plt.savefig(FIG/"fig_concept_04_arima.png", dpi=150); plt.close()

# === 5. SARIMA / SARIMAX 도식 ===
fig, ax = plt.subplots(figsize=(11, 4.5))
boxes = [("AR\n비계절", 0.5, 1.2, "#fadbd8"),
         ("I\n비계절\n차분", 2.5, 1.2, "#fdebd0"),
         ("MA\n비계절", 4.5, 1.2, "#d6eaf8"),
         ("AR\n계절(=12)", 0.5, -0.3, "#f5b7b1"),
         ("I\n계절 차분", 2.5, -0.3, "#f8c471"),
         ("MA\n계절(=12)", 4.5, -0.3, "#85c1e9"),
         ("외생변수\n기온·휴일·산업·코로나", 7.5, 0.45, "#a3e4d7")]
for lab, x, y, c in boxes:
    rect = FancyBboxPatch((x-0.7, y-0.4), 1.4, 0.8, boxstyle="round,pad=0.04",
                          edgecolor="black", facecolor=c, lw=1.5)
    ax.add_patch(rect)
    ax.text(x, y, lab, ha="center", va="center", fontsize=9.5, fontweight="bold")
ax.text(2.5, 2.3, "비계절 ARIMA 부품", fontsize=11, fontweight="bold",
        ha="center", color="#c0392b")
ax.text(2.5, -1.2, "계절 ARIMA 부품 (주기 = 12개월)", fontsize=11, fontweight="bold",
        ha="center", color="#d68910")
ax.annotate("", xy=(6.7, 0.45), xytext=(5.3, 0.45),
            arrowprops=dict(arrowstyle="->", lw=2, color="#16a085"))
ax.text(7.5, 1.5, "SARIMAX = SARIMA + 외생변수",
        ha="center", fontsize=12, fontweight="bold", color="#117a65")
ax.set_xlim(-0.5, 9); ax.set_ylim(-1.5, 2.6)
ax.axis("off")
plt.savefig(FIG/"fig_concept_05_sarimax.png", dpi=150); plt.close()

# === 6. Holt-Winters 가법 도식 (레벨/추세/계절의 갱신) ===
fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True)
np.random.seed(0)
t = np.arange(48)
level = 100 + 0.4*t + np.random.normal(0, 2, 48)
trend = np.gradient(level)
season = 12*np.sin(2*np.pi*t/12) + np.random.normal(0, 1, 48)
axes[0].plot(t, level, color="#27ae60", lw=2)
axes[0].set_title("Holt-Winters의 세 가지 '내부 상태'", fontsize=13)
axes[0].set_ylabel("레벨 ℓ_t\n(평균 위치)", fontsize=10)
axes[1].plot(t, trend, color="#e67e22", lw=2); axes[1].axhline(0,color="k",lw=0.4)
axes[1].set_ylabel("추세 b_t\n(상승/하락 속도)", fontsize=10)
axes[2].plot(t, season, color="#9b59b6", lw=2); axes[2].axhline(0,color="k",lw=0.4)
axes[2].set_ylabel("계절 s_t\n(주기적 변동)", fontsize=10)
axes[2].set_xlabel("시간")
for ax in axes: ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG/"fig_concept_06_hw_states.png", dpi=150); plt.close()

# === 7. 회귀의 단계적 누적 도식 ===
fig, ax = plt.subplots(figsize=(11, 5))
stages = [
    ("M1\n추세만", 1, "#bdc3c7", "y = β₀ + β₁ t"),
    ("M2\n+ 계절더미", 3, "#95a5a6", "+ 월(2)~월(12) 더미"),
    ("M3\n+ 자기상관", 5, "#3498db", "+ y_{t-12}"),
    ("M4\n+ 외생변수(1차)", 7, "#27ae60", "+ 기온, 일수, 휴일"),
    ("M5\n+ 외생변수(2차)\n+ 상호작용", 9, "#e74c3c", "+ 공장수×월, 코로나"),
]
for i, (lab, x, c, eq) in enumerate(stages):
    rect = FancyBboxPatch((x-0.8, 0.4), 1.6, 1.0,
                          boxstyle="round,pad=0.04",
                          edgecolor="black", facecolor=c, alpha=0.7, lw=1.5)
    ax.add_patch(rect)
    ax.text(x, 0.9, lab, ha="center", va="center", fontsize=10, fontweight="bold")
    ax.text(x, -0.1, eq, ha="center", fontsize=8.5, color="#34495e", style="italic")
    if i < len(stages)-1:
        ax.annotate("", xy=(stages[i+1][1]-0.85, 0.9), xytext=(x+0.85, 0.9),
                    arrowprops=dict(arrowstyle="->", lw=2, color="#2c3e50"))
ax.text(5, 2.0, "회귀 모형의 누적적 정교화", ha="center",
        fontsize=14, fontweight="bold", color="#2c3e50")
ax.set_xlim(0, 10); ax.set_ylim(-0.5, 2.3)
ax.axis("off")
plt.savefig(FIG/"fig_concept_07_regression_progression.png", dpi=150); plt.close()

# === 8. Box-Jenkins 절차 플로우차트 ===
fig, ax = plt.subplots(figsize=(8, 7))
steps = [
    ("1. 모형 식별\n시각화 · 정상성 · 차분 · ACF/PACF", "#3498db"),
    ("2. 모수 추정\n최대우도법(MLE)", "#e74c3c"),
    ("3. 진단 검토\n잔차 ACF · Ljung-Box 검정", "#16a085"),
    ("4. 예측\n적합성이 확인된 모형 사용", "#2c3e50"),
]
y_centers = np.linspace(5.8, 0.8, len(steps))
for i, ((lab, c), yc) in enumerate(zip(steps, y_centers)):
    rect = FancyBboxPatch((1, yc-0.45), 5, 0.9,
                          boxstyle="round,pad=0.04",
                          edgecolor="black", facecolor=c, alpha=0.4, lw=2)
    ax.add_patch(rect)
    ax.text(3.5, yc, lab, ha="center", va="center", fontsize=10.5, fontweight="bold")
    if i < len(steps)-1:
        ax.annotate("", xy=(3.5, y_centers[i+1]+0.5),
                    xytext=(3.5, yc-0.5),
                    arrowprops=dict(arrowstyle="->", lw=2, color="#2c3e50"))
# 진단 검토에서 모형 식별로 돌아가는 복귀 화살표
return_arrow = FancyArrowPatch(
    (1.0, y_centers[2]), (1.0, y_centers[0]),
    arrowstyle="-|>", mutation_scale=16,
    connectionstyle="arc3,rad=-0.55",
    color="#c0392b", lw=2.2
)
ax.add_patch(return_arrow)
ax.text(-0.40, (y_centers[0]+y_centers[2])/2,
        "진단 기준을\n충족하지 못하면\n식별로 복귀",
        ha="center", va="center", fontsize=8.5,
        fontweight="bold", color="#c0392b")
ax.set_xlim(-1.2, 7); ax.set_ylim(0, 7)
ax.axis("off")
ax.set_title("Box-Jenkins 모형 구축과 예측 절차", fontsize=13)
plt.savefig(FIG/"fig_concept_08_boxjenkins.png", dpi=150); plt.close()

# === 9. 시계열 분할 (롤링 윈도우) 다이어그램 ===
fig, ax = plt.subplots(figsize=(11, 4))
total = 60
splits = [
    (0, 36, 36, 48),
    (0, 42, 42, 54),
    (0, 48, 48, 60),
]
for i, (ts, te, vs, ve) in enumerate(splits):
    y = 0.7*i
    ax.barh(y, te-ts, left=ts, height=0.4, color="#3498db", edgecolor="black", label="학습" if i==0 else None)
    ax.barh(y, ve-vs, left=vs, height=0.4, color="#e74c3c", edgecolor="black", label="검증" if i==0 else None)
    ax.text(-2, y, f"Split {i+1}", va="center", fontsize=10, ha="right")
ax.set_xlim(-8, 65); ax.set_ylim(-0.4, 1.8)
ax.set_xlabel("시간 (개월)")
ax.set_title("시계열 교차검증: 윈도우를 한 칸씩 옮겨가며 평가", fontsize=12)
ax.legend(loc="upper right")
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
plt.savefig(FIG/"fig_concept_09_cv.png", dpi=150); plt.close()

# === 10. 이 책의 모형 가족 지도 ===
fig, ax = plt.subplots(figsize=(11, 8))
families = [
    ("단순법\n(Naïve, SNaïve,\nMean, Drift)", 1.5, 6, "#bdc3c7"),
    ("지수평활\n(SES, Holt,\nHolt-Winters)", 1.5, 4, "#3498db"),
    ("회귀\n(추세, 계절,\n자기상관, 외생)", 1.5, 2, "#27ae60"),
    ("ARIMA 계열\n(AR/MA/ARMA/ARIMA/\nSARIMA/SARIMAX)", 6, 6, "#9b59b6"),
    ("기계학습\n(RF, XGBoost,\nLightGBM)", 6, 4, "#e67e22"),
    ("딥러닝\n(RNN, LSTM,\nTransformer)", 6, 2, "#e74c3c"),
    ("자동화 도구\n(Prophet,\nNeuralProphet)", 10, 5, "#16a085"),
    ("파운데이션 모델\n(Chronos, TimesFM,\nMoirai)", 10, 2.5, "#34495e"),
]
for lab, x, y, c in families:
    rect = FancyBboxPatch((x-1.2, y-0.7), 2.4, 1.4, boxstyle="round,pad=0.05",
                          edgecolor="black", facecolor=c, alpha=0.55, lw=2)
    ax.add_patch(rect)
    ax.text(x, y, lab, ha="center", va="center", fontsize=10, fontweight="bold")
ax.text(6, 7.5, "이 책에서 다루는 시계열 예측 모형 지도", ha="center",
        fontsize=15, fontweight="bold")
# 통계 vs 학습 구분선
ax.axvline(8.0, color="#7f8c8d", ls="--", alpha=0.5)
ax.text(3, 0.5, "통계적 모형", color="#2c3e50", fontsize=12, fontweight="bold", ha="center")
ax.text(9.5, 0.5, "최신·자동화", color="#2c3e50", fontsize=12, fontweight="bold", ha="center")
ax.set_xlim(0, 12); ax.set_ylim(0, 8.2)
ax.axis("off")
plt.savefig(FIG/"fig_concept_10_model_map.png", dpi=150); plt.close()

print("Concept diagrams done.")
