"""common.py — 공통 설정·평가함수·로깅."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
for fname in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if any(f.name == fname for f in font_manager.fontManager.ttflist):
        matplotlib.rcParams["font.family"] = fname; break
matplotlib.rcParams["axes.unicode_minus"] = False
matplotlib.rcParams["figure.dpi"] = 110
matplotlib.rcParams["savefig.dpi"] = 150
matplotlib.rcParams["savefig.bbox"] = "tight"

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"data/kor_monthly_load.csv"
FIG = ROOT/"figures"
RES = ROOT/"results"
FIG.mkdir(parents=True, exist_ok=True)
RES.mkdir(parents=True, exist_ok=True)

TRAIN_END = "2021-12-01"
VAL_START = "2022-01-01"
VAL_END   = "2023-12-01"
M = 12  # seasonal period

def load_data():
    df = pd.read_csv(DATA, parse_dates=["date"]).set_index("date").sort_index()
    return df

def split(df, col="consumption"):
    """학습 2012-2021, 검증 2022-2023. 2011은 lag-12 입력용으로 유지."""
    full = df[col]
    train = full.loc["2012-01-01":TRAIN_END]
    valid = full.loc[VAL_START:VAL_END]
    return full, train, valid

def metrics(actual, forecast):
    a = np.asarray(actual, dtype=float)
    f = np.asarray(forecast, dtype=float)
    mae = float(np.mean(np.abs(a - f)))
    rmse = float(np.sqrt(np.mean((a - f) ** 2)))
    mape = float(np.mean(np.abs((a - f) / a)) * 100)
    return {"MAE": round(mae, 2),
            "RMSE": round(rmse, 2),
            "MAPE": round(mape, 3)}

def save_result(name, info):
    p = RES / f"{name}.json"
    with open(p, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)
    print(f"  -> {p.name}")

def load_all_results():
    out = {}
    for p in RES.glob("model_*.json"):
        with open(p, encoding="utf-8") as f:
            out[p.stem] = json.load(f)
    return out
