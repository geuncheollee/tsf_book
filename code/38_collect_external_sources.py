"""Recollect EIA WTI, FRED China exports, and WHO COVID-19 source series.

Only compact monthly extracts used for the reproducibility audit are saved.
The files under ``results/source_recollection`` are current official values;
they are intentionally kept separate from the frozen analysis snapshots.
"""
from __future__ import annotations

import io
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "source_recollection"

EIA_WTI_URL = "https://www.eia.gov/dnav/pet/hist_xls/RWTCm.xls"
FRED_EXPORT_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CHNXTEXVA01NCMLM"
WHO_COVID_URL = (
    "https://srhdpeuwpubsa.blob.core.windows.net/whdh/COVID/"
    "WHO-COVID-19-global-daily-data.csv"
)


def download(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (TSF book reproducibility audit)"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def collect_eia_wti() -> None:
    raw = download(EIA_WTI_URL)
    frame = pd.read_excel(io.BytesIO(raw), sheet_name="Data 1", skiprows=2)
    frame = frame.iloc[:, :2].copy()
    frame.columns = ["date", "wti"]
    frame["date"] = pd.to_datetime(frame["date"]).dt.to_period("M").dt.to_timestamp()
    frame["wti"] = pd.to_numeric(frame["wti"], errors="coerce")
    frame = frame.dropna().sort_values("date")
    path = OUT / "eia_wti_monthly_official.csv"
    frame.to_csv(path, index=False, date_format="%Y-%m-%d")
    print(f"{path.name}: rows={len(frame)} {frame.date.min():%Y-%m}..{frame.date.max():%Y-%m}")


def collect_fred_exports() -> None:
    frame = pd.read_csv(io.BytesIO(download(FRED_EXPORT_URL)))
    frame.columns = ["date", "china_export_total"]
    frame["date"] = pd.to_datetime(frame["date"]).dt.to_period("M").dt.to_timestamp()
    frame["china_export_total"] = pd.to_numeric(frame["china_export_total"], errors="coerce")
    frame = frame.dropna().sort_values("date")
    path = OUT / "fred_china_exports_official.csv"
    frame.to_csv(path, index=False, date_format="%Y-%m-%d")
    print(f"{path.name}: rows={len(frame)} {frame.date.min():%Y-%m}..{frame.date.max():%Y-%m}")


def collect_who_covid() -> None:
    daily = pd.read_csv(
        io.BytesIO(download(WHO_COVID_URL)),
        usecols=["Date_reported", "Country_code", "New_cases"],
        low_memory=False,
    )
    daily["date"] = pd.to_datetime(daily["Date_reported"]).dt.to_period("M").dt.to_timestamp()
    daily["New_cases"] = pd.to_numeric(daily["New_cases"], errors="coerce").fillna(0)

    countries = {"KR": "korea_covid", "CN": "china_covid", "US": "usa_covid", "SG": "sg_covid"}
    selected = daily[daily["Country_code"].isin(countries)].copy()
    selected["series"] = selected["Country_code"].map(countries)
    country_monthly = selected.pivot_table(
        index="date", columns="series", values="New_cases", aggfunc="sum", fill_value=0
    )
    world = daily.groupby("date", as_index=True)["New_cases"].sum().rename("world_covid")
    monthly = country_monthly.join(world, how="outer").fillna(0).reset_index().sort_values("date")
    ordered = ["date", "korea_covid", "china_covid", "usa_covid", "sg_covid", "world_covid"]
    monthly = monthly.reindex(columns=ordered)
    for column in ordered[1:]:
        monthly[column] = monthly[column].round().astype("int64")
    path = OUT / "who_covid_monthly_official.csv"
    monthly.to_csv(path, index=False, date_format="%Y-%m-%d")
    print(f"{path.name}: rows={len(monthly)} {monthly.date.min():%Y-%m}..{monthly.date.max():%Y-%m}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    collect_eia_wti()
    collect_fred_exports()
    collect_who_covid()


if __name__ == "__main__":
    main()
