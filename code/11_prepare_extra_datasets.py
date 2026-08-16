"""
11_prepare_extra_datasets.py — 추가 5개 CSV (Busan/Singapore/PL_WI)를 정제.
출력: data/busan_container.csv, singapore_container.csv, singapore_visitors.csv,
      singapore_passengers.csv, kr_daily_peak_winter.csv
"""
import os
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.environ.get("TSF_RAW_DATA", ROOT / "raw_data"))
DATA = ROOT/"data"
DATA.mkdir(exist_ok=True)

def read(p, enc=None):
    for e in ([enc] if enc else ["utf-8", "cp949", "euc-kr", "latin-1"]):
        try:
            return pd.read_csv(RAW/p, encoding=e)
        except (UnicodeDecodeError, Exception):
            continue
    raise FileNotFoundError(
        f"원시 파일을 읽을 수 없습니다: {RAW/p}. data/SOURCES.md를 참고하세요."
    )

# ─────────────────────────────────────────────────────────
# 1. 부산항 컨테이너 (2008-01 ~ 2022-12, 단위: TEU)
# ─────────────────────────────────────────────────────────
b = read("BusanMonthlyContainerThroughput.csv")
b.columns = ["idx", "year_dec", "throughput_teu"]
# year_dec: 2008.0=Jan, 2008.083=Feb ... 2008.917=Dec
years = b["year_dec"].astype(float).round(3)
month = ((years % 1) * 12 + 1).round().astype(int)
year  = years.astype(int)
b["date"] = pd.to_datetime(dict(year=year, month=month, day=1))
b = b[["date", "throughput_teu"]].set_index("date").sort_index()
b.to_csv(DATA/"busan_container.csv", encoding="utf-8")
print(f"busan_container.csv: {b.shape}, {b.index.min().date()} → {b.index.max().date()}")

# ─────────────────────────────────────────────────────────
# 2. 싱가포르항 컨테이너 (Lee & Bang 2024)
# ─────────────────────────────────────────────────────────
sc = read("SingaporeContainerThroughput.csv")
sc.columns = [c.strip() for c in sc.columns]
sc = sc.rename(columns={
    "Throughput": "throughput",  # 단위 1,000 TEU
    "WTI": "wti", "logWTI": "log_wti",
    "CEX1": "china_export_1", "CEX2": "china_export_2",
    "CEX3": "china_export_yoy", "CEX4": "china_export_total",
    "China": "china_covid", "USA": "usa_covid", "Singapore": "sg_covid",
    "date": "date",
})
sc["date"] = pd.to_datetime(sc["date"])
sc = sc.dropna(subset=["date"])
sc = sc.set_index("date").sort_index()
keep = ["throughput", "wti", "log_wti", "china_export_total",
        "china_covid", "usa_covid", "sg_covid"]
keep = [c for c in keep if c in sc.columns]
sc = sc[keep]
sc.to_csv(DATA/"singapore_container.csv", encoding="utf-8")
print(f"singapore_container.csv: {sc.shape}, {sc.index.min().date()} → {sc.index.max().date()}")

# ─────────────────────────────────────────────────────────
# 3. 싱가포르 관광 + Google Trends (Lee 2025)
# ─────────────────────────────────────────────────────────
sv = read("SingaporeVisitors2.csv")
sv.columns = [c.strip() for c in sv.columns]
sv = sv.rename(columns={
    "Visitors": "visitors",
    "Arrivals": "arrivals",
    "Departures": "departures",
    "Passengers": "passengers",  # Changi 공항
    "Throughput": "container_throughput",
    "WTI": "wti",
    "China": "china_covid", "USA": "usa_covid", "SingCovid": "sg_covid",
    "World": "world_covid",
})
sv["date"] = pd.to_datetime(sv["date"])
sv = sv.set_index("date").sort_index()
# Google Trends 컬럼들 (Singapore, Singapore Hotel, Changi, ...) 보존
gt_cols = [c for c in sv.columns if c in (
    "Singapore","Singapore Hotel","Changi","Singapore Flight",
    "Singapore Dollar","Singapore Airport","Singapore Travel",
    "Marina Bay Sands Singapore","Best Singapore","Smrt",
    "Singapore Weather","Gardens by the Bay","Singapore Visa"
)]
keep = ["visitors", "arrivals", "departures", "passengers",
        "container_throughput", "wti",
        "china_covid", "usa_covid", "sg_covid", "world_covid"] + gt_cols
keep = [c for c in keep if c in sv.columns]
sv = sv[keep]
sv.to_csv(DATA/"singapore_visitors.csv", encoding="utf-8")
print(f"singapore_visitors.csv: {sv.shape}, {sv.index.min().date()} → {sv.index.max().date()}")

# ─────────────────────────────────────────────────────────
# 4. 싱가포르 여객/관광객 통합 (Changi 공항 + 외생변수)
# ─────────────────────────────────────────────────────────
sp = read("SingaporePassengersVisitors.csv")
sp.columns = [c.strip() for c in sp.columns]
sp = sp.rename(columns={
    "Visitors": "visitors",
    "Arrivals": "arrivals",
    "Departures": "departures",
    "Passengers": "passengers",  # Changi 공항 여객
    "Throughput": "container_throughput",
    "WTI": "wti", "logWTI": "log_wti",
    "CEX1": "china_export_1", "CEX2": "china_export_2",
    "CEX3": "china_export_yoy", "CEX4": "china_export_total",
    "China": "china_covid", "USA": "usa_covid",
    "Singapore": "sg_covid", "World": "world_covid",
})
sp["date"] = pd.to_datetime(sp["date"])
sp = sp.set_index("date").sort_index()
keep = ["passengers", "visitors", "arrivals", "departures",
        "container_throughput", "wti", "log_wti",
        "china_export_total", "china_covid", "usa_covid",
        "sg_covid", "world_covid"]
keep = [c for c in keep if c in sp.columns]
sp = sp[keep]
sp.to_csv(DATA/"singapore_passengers.csv", encoding="utf-8")
print(f"singapore_passengers.csv: {sp.shape}, {sp.index.min().date()} → {sp.index.max().date()}")

# ─────────────────────────────────────────────────────────
# 5. 한국 일별 최대전력 + 기상 (2010-2019, 동절기)
# ─────────────────────────────────────────────────────────
pl = read("2010_2019_PL_WI.csv", enc="cp949")
# 컬럼이 한글이라 위치 기반으로 영문화
# 0:지점, 1:지점명, 2:일시, 3:평균기온, 4:최저기온, 5:최고기온, ...
# 끝부분: 일자, 년, 월, 일, 전력수요량, 공급능력, 최대전력, 공급예비력, 공급예비율, 최대전력기준일시
print("PL_WI columns:", pl.shape[1])
new_cols = ["station_id", "station_name", "date_raw",
            "avg_temp", "min_temp", "max_temp",
            "rain_hours", "rain_sum", "max_wind_5min", "max_wind",
            "avg_dewpoint", "avg_humidity", "avg_vp",
            "avg_pressure_sea", "sun_radiation", "snow_depth", "avg_ground_temp",
            "t_idx", "year", "month", "day",
            "demand_total_mw", "supply_capacity_mw", "peak_load_mw",
            "reserve_mw", "reserve_ratio", "peak_time"]
# 컬럼 수에 따라 자르거나 채움
if pl.shape[1] >= len(new_cols):
    pl.columns = new_cols + [f"extra_{i}" for i in range(pl.shape[1]-len(new_cols))]
else:
    pl.columns = new_cols[:pl.shape[1]]
pl["date"] = pd.to_datetime(pl["date_raw"])
pl = pl.set_index("date").sort_index()
keep = ["avg_temp", "min_temp", "max_temp", "avg_humidity",
        "avg_pressure_sea", "peak_load_mw", "demand_total_mw",
        "supply_capacity_mw", "reserve_ratio"]
keep = [c for c in keep if c in pl.columns]
pl = pl[keep]
# 결측 처리
pl = pl.dropna(subset=["peak_load_mw"])
pl.to_csv(DATA/"kr_daily_peak_winter.csv", encoding="utf-8")
print(f"kr_daily_peak_winter.csv: {pl.shape}, {pl.index.min().date()} → {pl.index.max().date()}")

print("\nAll extra datasets prepared.")
