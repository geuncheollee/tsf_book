"""Validate data periods, hashes, and current official-source recollections."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORT_JSON = ROOT / "results" / "data_audit_v3.json"
REPORT_MD = ROOT / "results" / "data_audit_v3.md"

EXPECTED = {
    "data/kor_monthly_load.csv": (160, "2011-01-01", "2024-04-01", "MS"),
    "data/busan_container.csv": (180, "2008-01-01", "2022-12-01", "MS"),
    "data/singapore_container.csv": (352, "1995-01-01", "2024-04-01", "MS"),
    "data/singapore_passengers.csv": (196, "2008-01-01", "2024-04-01", "MS"),
    "data/singapore_visitors.csv": (204, "2008-01-01", "2024-12-01", "MS"),
    "data/kr_daily_peak_winter.csv": (3652, "2010-01-01", "2019-12-31", "D"),
    "data/hk_daily_passengers.csv": (1247, "2023-01-01", "2026-05-31", "D"),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_expected_hashes() -> dict[str, str]:
    hashes = {}
    for line in (ROOT / "data" / "checksums.sha256").read_text(encoding="utf-8").splitlines():
        if line.strip():
            value, relative = line.split(None, 1)
            hashes[relative.replace("\\", "/")] = value
    return hashes


def validate_local(relative: str, expected: tuple) -> dict:
    rows, start, end, frequency = expected
    frame = pd.read_csv(ROOT / relative, parse_dates=["date"])
    dates = frame["date"]
    expected_dates = pd.date_range(start, end, freq=frequency)
    passed = (
        len(frame) == rows
        and dates.min().strftime("%Y-%m-%d") == start
        and dates.max().strftime("%Y-%m-%d") == end
        and not dates.duplicated().any()
        and not dates.isna().any()
        and list(dates) == list(expected_dates)
    )
    return {
        "rows": len(frame), "expected_rows": rows,
        "start": dates.min().strftime("%Y-%m-%d"), "end": dates.max().strftime("%Y-%m-%d"),
        "duplicate_dates": int(dates.duplicated().sum()), "invalid_dates": int(dates.isna().sum()),
        "frequency_complete": list(dates) == list(expected_dates),
        "missing_cells": {k: int(v) for k, v in frame.isna().sum().items() if v},
        "pass": passed,
    }


def compare_mapped_series(
    local_file: str, official_file: str, mapping: dict[str, str],
    start: str | None = None, end: str | None = None,
) -> dict:
    local = pd.read_csv(ROOT / local_file, parse_dates=["date"]).set_index("date")
    official = pd.read_csv(ROOT / official_file, parse_dates=["date"]).set_index("date")
    if start:
        local, official = local.loc[start:], official.loc[start:]
    if end:
        local, official = local.loc[:end], official.loc[:end]
    result = {"overlap_rows": len(local.index.intersection(official.index)), "columns": {}}
    for local_col, official_col in mapping.items():
        joined = local[[local_col]].rename(columns={local_col: "local_value"}).join(
            official[[official_col]].rename(columns={official_col: "official_value"}), how="inner"
        )
        left = pd.to_numeric(joined["local_value"], errors="coerce")
        right = pd.to_numeric(joined["official_value"], errors="coerce")
        usable = left.notna() & right.notna()
        delta = (left[usable] - right[usable]).abs()
        result["columns"][local_col] = {
            "official_column": official_col, "compared": int(usable.sum()),
            "exact": int((delta == 0).sum()), "mismatches": int((delta > 0).sum()),
            "max_abs_difference": None if delta.empty else float(delta.max()),
            "median_abs_difference": None if delta.empty else float(delta.median()),
        }
    return result


def compare_if_available(
    local_file: str, official_file: str, mapping: dict[str, str],
    start: str | None = None, end: str | None = None,
) -> dict:
    if not (ROOT / official_file).exists():
        return {
            "status": "skipped",
            "reason": f"먼저 재수집 스크립트를 실행하세요: {official_file}",
        }
    result = compare_mapped_series(local_file, official_file, mapping, start, end)
    result["status"] = "compared"
    return result


def main() -> None:
    REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)
    expected_hashes = load_expected_hashes()
    hashes = {}
    for relative, expected_hash in expected_hashes.items():
        path = ROOT / relative
        hashes[relative] = {"exists": path.exists(), "expected": expected_hash,
                            "actual": sha256(path) if path.exists() else ""}
        hashes[relative]["match"] = hashes[relative]["actual"] == expected_hash

    local = {relative: validate_local(relative, expected) for relative, expected in EXPECTED.items()}
    recollect = "results/source_recollection"
    official = {
        "singstat_container": compare_if_available(
            "data/singapore_container.csv", f"{recollect}/singapore_container_official.csv",
            {"throughput": "throughput"}),
        "singstat_passengers": compare_if_available(
            "data/singapore_passengers.csv", f"{recollect}/singapore_passengers_official.csv",
            {"passengers": "passengers", "arrivals": "arrivals", "departures": "departures"}),
        "singstat_visitors": compare_if_available(
            "data/singapore_visitors.csv", f"{recollect}/singapore_visitors_official.csv",
            {"visitors": "visitors"}),
        "eia_wti": compare_if_available(
            "data/singapore_container.csv", f"{recollect}/eia_wti_monthly_official.csv",
            {"wti": "wti"}),
        "fred_china_exports": compare_if_available(
            "data/singapore_container.csv", f"{recollect}/fred_china_exports_official.csv",
            {"china_export_total": "china_export_total"}),
        "who_korea": compare_if_available(
            "data/kor_monthly_load.csv", f"{recollect}/who_covid_monthly_official.csv",
            {"covid_cases": "korea_covid"}, start="2020-01-01", end="2023-12-01"),
        "who_singapore_covariates": compare_if_available(
            "data/singapore_passengers.csv", f"{recollect}/who_covid_monthly_official.csv",
            {"china_covid": "china_covid", "usa_covid": "usa_covid",
             "sg_covid": "sg_covid", "world_covid": "world_covid"},
            start="2020-01-01", end="2023-12-01"),
    }
    result = {
        "local_files": local, "hashes": hashes, "official_recollection": official,
        "all_local_structure_pass": all(item["pass"] for item in local.values()),
        "all_hashes_match": all(item["match"] for item in hashes.values()),
    }
    REPORT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    out = ["# 데이터 재현성 감사", "",
           f"- 로컬 구조 검증: {'PASS' if result['all_local_structure_pass'] else 'FAIL'}",
           f"- SHA-256 검증: {'PASS' if result['all_hashes_match'] else 'FAIL'}", "",
           "## 파일별 구조"]
    for relative, item in local.items():
        out.append(f"- `{relative}`: rows={item['rows']}, {item['start']}~{item['end']}, "
                   f"frequency_complete={item['frequency_complete']}, pass={item['pass']}")
    out.extend(["", "## 공식 원천 재수집 대조"])
    for dataset, item in official.items():
        if item.get("status") == "skipped":
            out.append(f"- {dataset}: SKIPPED — {item['reason']}")
            continue
        out.append(f"- {dataset}: overlap={item['overlap_rows']}")
        for column, stats in item["columns"].items():
            out.append(f"  - {column}: compared={stats['compared']}, exact={stats['exact']}, "
                       f"mismatches={stats['mismatches']}, max_abs_difference={stats['max_abs_difference']}, "
                       f"median_abs_difference={stats['median_abs_difference']}")
    out.extend(["", "현재 공식값과의 불일치는 수집 오류를 자동으로 뜻하지 않는다. 공개기관이 과거 값을 "
                "정정하는 경우가 있으므로, 본문 실험은 체크섬으로 고정한 당시 스냅숏으로 재현하고 "
                "최신값 갱신 실험은 별도로 수행한다."])
    REPORT_MD.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"all_local_structure_pass={result['all_local_structure_pass']}")
    print(f"all_hashes_match={result['all_hashes_match']}")
    print(f"report={REPORT_MD}")


if __name__ == "__main__":
    main()
