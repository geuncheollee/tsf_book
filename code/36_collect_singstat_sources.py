"""Recollect the Singapore source series used by the book from SingStat API.

Outputs source-only CSVs under results/source_recollection.  Google Trends,
WTI, China exports and WHO covariates are separate sources and are not mixed
into these files.
"""
from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "source_recollection"
BASE = "https://tablebuilder.singstat.gov.sg/api/table/tabledata/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (TSF book reproducibility audit)",
    "Referer": "https://tablebuilder.singstat.gov.sg/view-api/for-developers",
    "Accept": "application/json",
}

SERIES = {
    "singapore_container_official.csv": {
        "resource": "M651101",
        "columns": {"throughput": "4"},
    },
    "singapore_passengers_official.csv": {
        "resource": "M650031",
        "columns": {
            "passengers_including_transit": "3",
            "arrivals": "3.1",
            "departures": "3.2",
        },
    },
    "singapore_visitors_official.csv": {
        "resource": "M550001",
        "columns": {"visitors": "1"},
    },
}


def get_series(resource: str, series_no: str) -> dict[str, float | None]:
    query = urllib.parse.urlencode({"seriesNoORrowNo": series_no, "limit": 5000})
    request = urllib.request.Request(BASE + resource + "?" + query, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("StatusCode") != 200:
        raise RuntimeError(f"SingStat error for {resource}/{series_no}: {payload}")
    rows = payload["Data"]["row"]
    if not rows:
        raise RuntimeError(f"No rows for {resource}/{series_no}")
    selected = next((row for row in rows if str(row.get("seriesNo")) == series_no), rows[0])
    result = {}
    for item in selected["columns"]:
        raw = str(item.get("value", "")).strip()
        result[item["key"]] = None if raw in {"", "na", "-"} else float(raw.replace(",", ""))
    return result


def period_to_iso(period: str) -> str:
    return datetime.strptime(period, "%Y %b").strftime("%Y-%m-01")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, spec in SERIES.items():
        values = {
            column: get_series(spec["resource"], series_no)
            for column, series_no in spec["columns"].items()
        }
        periods = sorted(set().union(*(series.keys() for series in values.values())), key=period_to_iso)
        path = OUT / filename
        derived_columns = ["passengers"] if filename == "singapore_passengers_official.csv" else []
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["date", *values.keys(), *derived_columns])
            writer.writeheader()
            for period in periods:
                row = {
                    "date": period_to_iso(period),
                    **{column: values[column].get(period) for column in values},
                }
                if derived_columns:
                    arrivals = row.get("arrivals")
                    departures = row.get("departures")
                    row["passengers"] = (
                        arrivals + departures
                        if arrivals is not None and departures is not None
                        else None
                    )
                writer.writerow(row)
        print(f"{filename}: rows={len(periods)} {periods[0]}..{periods[-1]}")


if __name__ == "__main__":
    main()
