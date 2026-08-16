"""
01_prepare_data.py — 원시 MonthlyLoad.csv를 정제하여 표준 데이터셋 저장.

입력:  raw_data/MonthlyLoad.csv (또는 TSF_RAW_DATA로 지정한 폴더)
출력:  data/kor_monthly_load.csv (UTF-8, 정제됨)
       results/data_summary.json
"""
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.environ.get("TSF_RAW_DATA", ROOT / "raw_data"))
SRC = RAW / "MonthlyLoad.csv"
if not SRC.exists():
    raise FileNotFoundError(
        f"원시 파일이 없습니다: {SRC}. data/SOURCES.md를 참고하세요."
    )
OUT_DATA = ROOT / "data" / "kor_monthly_load.csv"
OUT_SUMMARY = ROOT / "results" / "data_summary.json"

# 원본은 cp949 추정 (한글 컬럼명이 있음). 단계적으로 시도.
for enc in ("utf-8", "cp949", "euc-kr", "latin-1"):
    try:
        df = pd.read_csv(SRC, encoding=enc)
        print(f"loaded with encoding={enc}, shape={df.shape}")
        break
    except (UnicodeDecodeError, Exception) as e:
        print(f"  failed enc={enc}: {e}")

# 컬럼 정리: 영문화·축약·표준화
rename = {
    "Series":      "series",
    "t":           "t",
    "year":        "year",
    "month":       "mon_name",
    "mon":         "month",
    "WTI":         "wti",
    "World":       "world",
    "date":        "date",
    "Consumption": "consumption",
    "PeakLoad":    "peak_load",
    "days":        "days_in_month",
    "sats":        "n_saturdays",
    "suns":        "n_sundays",
    "wkhols":      "holidays_weekday",
    "avg_temp":    "avg_temp",
    "avg_hightemp":"avg_high_temp",
    "avg_lowtemp": "avg_low_temp",
    "avg_humi":    "avg_humidity",
    "rain_sum":    "rain_sum",
    "avg_wind":    "avg_wind",
    "avg_cloud":   "avg_cloud",
    "suntime":     "sun_hours",
    "sun_sum":     "sun_radiation",
    "fcount":      "n_factories",
    "covid19":     "covid_cases",
    "logcovid":    "log_covid",
}
# 한글 컬럼 "일사" 같은 것은 그대로 두거나 버림
keep = [c for c in rename if c in df.columns]
df = df[keep].rename(columns=rename)

# date 컬럼 parse
df["date"] = pd.to_datetime(df["date"])
df = df.set_index("date").sort_index()

# 결측치 확인
miss = df.isna().sum()
print("missing per column:\n", miss[miss > 0])

# 기본 요약
summary = {
    "n_rows": int(len(df)),
    "date_start": str(df.index.min().date()),
    "date_end": str(df.index.max().date()),
    "columns": list(df.columns),
    "consumption_range": [float(df["consumption"].min()),
                           float(df["consumption"].max())],
    "avg_temp_range": [float(df["avg_temp"].min()),
                        float(df["avg_temp"].max())],
    "n_factories_range": [float(df["n_factories"].min()),
                           float(df["n_factories"].max())],
    "covid_max": float(df["covid_cases"].max()),
}
print(json.dumps(summary, indent=2, ensure_ascii=False))

# 표준 분할 정의 (메타데이터로 저장)
TRAIN_START = "2012-01-01"
TRAIN_END   = "2021-12-01"
VAL_START   = "2022-01-01"
VAL_END     = "2023-12-01"
summary["split"] = {
    "train": [TRAIN_START, TRAIN_END, "120 months"],
    "valid": [VAL_START,   VAL_END,   "24 months"],
    "note":  "lag-12 입력용으로 2011년 데이터도 보존됨"
}

# 저장
OUT_DATA.parent.mkdir(parents=True, exist_ok=True)
OUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT_DATA, encoding="utf-8")
with open(OUT_SUMMARY, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print(f"\nSaved: {OUT_DATA}")
print(f"Saved: {OUT_SUMMARY}")
