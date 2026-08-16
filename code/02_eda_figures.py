"""
02_eda_figures.py — 2장(시계열의 얼굴)용 EDA 그림 생성.

출력: figures/fig_02_*.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 한국어 폰트 시도
for fname in ("Malgun Gothic", "AppleGothic", "NanumGothic", "DejaVu Sans"):
    if any(f.name == fname for f in font_manager.fontManager.ttflist):
        matplotlib.rcParams["font.family"] = fname
        print(f"font set: {fname}")
        break
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["figure.dpi"] = 110
matplotlib.rcParams["savefig.dpi"] = 150
matplotlib.rcParams["savefig.bbox"] = "tight"

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)


def save_ch2_figure(generic_name, asset_name=None):
    """독자용 출력 폴더에 그림을 저장한다."""
    plt.savefig(FIG / generic_name)
    plt.close()

df = pd.read_csv(ROOT/"data/kor_monthly_load.csv", parse_dates=["date"]).set_index("date")
y = df["consumption"]

# --- 1. 시계열 차트 (전체) ---
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.plot(y.index, y.values, lw=1.6, color="#2c3e50")
ax.set_title("월별 전력소비량 (2011-01 ~ 2024-04)", fontsize=13)
ax.set_ylabel("소비량 (GWh)"); ax.set_xlabel("연·월")
ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_02_01_series.png"); plt.close()

# --- 2. 학습/검증 분할 차트 ---
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.plot(y.loc[:"2021-12"].index, y.loc[:"2021-12"].values,
        color="#2c3e50", lw=1.4, label="학습 (2012-2021, 120개월)")
ax.plot(y.loc["2022-01":"2023-12"].index, y.loc["2022-01":"2023-12"].values,
        color="#e74c3c", lw=2.0, label="검증 (2022-2023, 24개월)")
ax.axvspan(pd.Timestamp("2022-01-01"), pd.Timestamp("2023-12-31"),
           color="#fdecea", alpha=0.5, zorder=0)
ax.set_title("학습/검증 분할", fontsize=13)
ax.set_ylabel("소비량 (GWh)")
ax.legend(loc="upper left"); ax.grid(alpha=0.3)
plt.savefig(FIG/"fig_02_02_split.png"); plt.close()

# 2.3절 이후의 탐색적 분석은 학습 데이터 120개월만 사용
train = df.loc["2012-01":"2021-12"].copy()
y_train = train["consumption"]
assert len(train) == 120

# --- 3. 연도별 평균 막대 ---
year_avg = y_train.groupby(y_train.index.year).mean()
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar(year_avg.index, year_avg.values, color="#34495e", alpha=0.85)
ax.set_title("연도별 평균 전력 소비량 (학습 데이터: 2012-2021)", fontsize=13)
ax.set_ylabel("평균 소비량 (GWh)")
ax.set_xticks(year_avg.index)
ax.grid(axis="y", alpha=0.3)
save_ch2_figure(
    "fig_02_02b_trend_bar.png",
    "그림2_4_연도별_평균_전력_소비량_우상향_추세.png",
)

# --- 4. 월별 평균 막대 ---
month_avg = y_train.groupby(y_train.index.month).mean()
fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.bar(range(1,13), month_avg.values,
              color=["#3498db" if m in (12,1,2) else "#e67e22" if m in (7,8) else "#95a5a6"
                     for m in range(1,13)])
ax.set_title("월별 평균 전력 소비량 (학습 데이터: 2012-2021)", fontsize=13)
ax.set_xticks(range(1,13))
ax.set_xticklabels(["1","2","3","4","5","6","7","8","9","10","11","12"])
ax.set_xlabel("월"); ax.set_ylabel("평균 소비량 (GWh)")
ax.grid(alpha=0.3, axis="y")
# 2월 강조
ax.annotate("2월: 일수가 적어 평균이 낮음",
            xy=(2, month_avg[2]), xytext=(3.5, month_avg[2]-1500),
            fontsize=9, color="#c0392b",
            arrowprops=dict(arrowstyle="->", color="#c0392b"))
save_ch2_figure(
    "fig_02_03_month_avg.png",
    "그림2_5_월별_평균_전력_소비량.png",
)

# --- 5. 연도×월 히트맵 ---
piv = pd.DataFrame({"year": y_train.index.year, "month": y_train.index.month, "v": y_train.values})\
        .pivot(index="year", columns="month", values="v")
fig, ax = plt.subplots(figsize=(9, 5.5))
im = ax.imshow(piv.values, aspect="auto", cmap="YlOrRd")
ax.set_xticks(range(12)); ax.set_xticklabels(["1","2","3","4","5","6","7","8","9","10","11","12"])
ax.set_yticks(range(len(piv.index))); ax.set_yticklabels(piv.index)
ax.set_xlabel("월"); ax.set_ylabel("연도")
ax.set_title("연도×월 전력 소비 히트맵 (학습 데이터: 2012-2021)", fontsize=13)
plt.colorbar(im, ax=ax, label="GWh")
save_ch2_figure(
    "fig_02_04_heatmap.png",
    "그림2_6_연도_월_히트맵_진할수록_소비가_많음.png",
)

# --- 6. 원시계열과 차분 시계열 비교 ---
y_diff1 = y_train.diff()
y_diff12 = y_train.diff(12)
fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
axes[0].plot(y_train, color="#2c3e50", lw=1.4)
axes[0].set_title("원시계열 (2012-2021)")
axes[0].set_ylabel("GWh")
axes[1].plot(y_diff1, color="#2980b9", lw=1.2)
axes[1].axhline(0, color="black", lw=0.7)
axes[1].set_title("1차 차분: 현재 값 - 직전 달 값")
axes[1].set_ylabel("변화량")
axes[2].plot(y_diff12, color="#e67e22", lw=1.2)
axes[2].axhline(0, color="black", lw=0.7)
axes[2].set_title("계절 차분: 현재 값 - 12개월 전 값")
axes[2].set_ylabel("변화량")
for ax in axes:
    ax.grid(alpha=0.3)
save_ch2_figure(
    "fig_02_05_differencing.png",
    "그림2_7_원시계열_1차차분_계절차분_비교.png",
)

# --- 7. ACF/PACF ---
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
plot_acf(y_train, lags=36, ax=axes[0])
axes[0].set_title("자기상관함수 (ACF, 2012-2021)")
plot_pacf(y_train, lags=36, ax=axes[1], method="ywm")
axes[1].set_title("편자기상관함수 (PACF, 2012-2021)")
save_ch2_figure(
    "fig_02_06_acf_pacf.png",
    "그림2_8_ACF와_PACF.png",
)

# --- 8. STL 분해 ---
from statsmodels.tsa.seasonal import STL
stl = STL(y_train, period=12, robust=True).fit()
fig, axes = plt.subplots(4, 1, figsize=(11, 8), sharex=True)
axes[0].plot(y_train, color="#2c3e50"); axes[0].set_ylabel("원시계열")
axes[0].set_title("STL 분해 (학습 데이터: 2012-2021)", fontsize=13)
axes[1].plot(stl.trend, color="#27ae60"); axes[1].set_ylabel("추세")
axes[2].plot(stl.seasonal, color="#e67e22"); axes[2].set_ylabel("계절")
axes[3].plot(stl.resid, color="#7f8c8d"); axes[3].set_ylabel("잔차")
axes[3].axhline(0, color="k", lw=0.5)
for ax in axes: ax.grid(alpha=0.3)
save_ch2_figure(
    "fig_02_07_stl.png",
    "그림2_9_STL_분해_원시계열_추세_계절_잔차.png",
)

# --- 9. 기온 vs 소비량 산포도 ---
fig, ax = plt.subplots(figsize=(8, 5.5))
sc = ax.scatter(train["avg_temp"], train["consumption"],
                c=train.index.month, cmap="hsv", s=42, alpha=0.85, edgecolors="k", lw=0.4)
ax.set_xlabel("월 평균 기온 (℃)"); ax.set_ylabel("소비량 (GWh)")
ax.set_title("기온과 전력 소비의 비선형 관계 (2012-2021)", fontsize=13)
ax.grid(alpha=0.3)
cb = plt.colorbar(sc, ax=ax, ticks=range(1,13), label="월")
save_ch2_figure(
    "fig_02_08_temp_scatter.png",
    "그림2_10_기온과_전력_소비의_비선형_관계.png",
)

# --- 10. 공장 수 vs 소비량 (연간 집계) ---
ann = train.groupby(train.index.year).agg(
    consumption=("consumption","sum"),
    factories=("n_factories","mean")
)
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.scatter(ann["factories"], ann["consumption"], s=80, color="#16a085", edgecolors="k")
for yr, row in ann.iterrows():
    ax.annotate(str(yr), (row["factories"], row["consumption"]),
                fontsize=8, xytext=(5,5), textcoords="offset points")
ax.set_xlabel("연 평균 등록 공장 수"); ax.set_ylabel("연간 누적 전력소비 (GWh)")
ax.set_title("공장 수와 전력 소비의 관계 (2012-2021)", fontsize=13)
ax.grid(alpha=0.3)
save_ch2_figure(
    "fig_02_09_factory.png",
    "그림2_11_공장_수와_연간_전력_소비의_양의_관계.png",
)

# --- 11. 코로나 영향 (학습 데이터 안의 2019-06~2021-12) ---
sub = train.loc["2019-06":"2021-12"]
fig, ax1 = plt.subplots(figsize=(10, 4.5))
ln1 = ax1.plot(sub.index, sub["consumption"], color="#2c3e50", lw=1.8, label="전력소비")
ax1.set_ylabel("소비량 (GWh)", color="#2c3e50")
ax2 = ax1.twinx()
ln2 = ax2.plot(sub.index, sub["log_covid"], color="#e74c3c", lw=1.4, label="log(코로나+1)")
ax2.set_ylabel("log(확진자+1)", color="#e74c3c")
ax1.set_title("코로나19 시기의 전력 소비와 확진자 추이 (2019-06~2021-12)", fontsize=13)
ax1.grid(alpha=0.3)
save_ch2_figure(
    "fig_02_10_covid.png",
    "그림2_12_코로나_시기의_전력_소비와_확진자.png",
)

# --- 12. 상관행렬 히트맵 ---
vars_ = ["consumption", "avg_temp", "avg_high_temp", "avg_low_temp",
        "days_in_month", "holidays_weekday", "n_factories", "log_covid",
        "rain_sum", "sun_radiation"]
corr = train[vars_].corr()
fig, ax = plt.subplots(figsize=(8.5, 7))
im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(vars_))); ax.set_yticks(range(len(vars_)))
ax.set_xticklabels(vars_, rotation=45, ha="right", fontsize=9)
ax.set_yticklabels(vars_, fontsize=9)
for i in range(len(vars_)):
    for j in range(len(vars_)):
        ax.text(j, i, f"{corr.values[i,j]:.2f}", ha="center", va="center",
                fontsize=7.5, color="white" if abs(corr.values[i,j])>0.5 else "black")
ax.set_title("변수 간 피어슨 상관행렬 (학습 데이터: 2012-2021)", fontsize=13)
plt.colorbar(im, ax=ax)
save_ch2_figure(
    "fig_02_11_corr.png",
    "그림2_13_변수_간_피어슨_상관행렬.png",
)

print("EDA figures done.")
