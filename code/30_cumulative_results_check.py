"""30_cumulative_results_check.py - 챕터별 누적 결과 표 정합성 검사.

본 책의 여러 챕터에 *누적 MAPE 비교 표* 가 등장한다 (1장 결과 미리보기, 4-14장 각자
"누적 결과 표"). 이 표들이 *서로 모순* 되지 않는지 검증.

핵심 모형의 표준 MAPE 값:
- 4장 Seasonal Naïve: 2.44
- 5장 HW additive: 4.10
- 5장 HW multiplicative: 3.91
- 6장 회귀 M5: 2.01
- 7장 SARIMAX (Changi): 3.94
- 9-10장 LightGBM (Korean): 3.50
- 10-11장 LSTM: 3.28
- 14장 SARIMAX+LSTM 하이브리드: 2.85

본 스크립트는 각 챕터의 누적 결과 표를 추출하고, *동일 모형의 MAPE가 챕터마다 일관* 한지 검증.

출력: code/cumulative_results_report.md
"""
import re
import sys
from pathlib import Path
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")
REPORT = Path(r"D:/Research/TSF/code/cumulative_results_report.md")

# 본문 챕터 파일
chapter_files = sorted(
    p for p in M2.glob("*.md")
    if re.match(r"^\d{2}_ch\d{2}_", p.name)
)

# 표의 한 행 매칭: | 위치 | 모형 | MAPE | 또는 | 모형 | MAPE |
# 다양한 형식: "| 4장 | Seasonal Naïve | 2.44 |"
#            "| Seasonal Naïve | 2.44 |"
row_pat = re.compile(
    r"\|\s*(?:(\d+장)\s*\|\s*)?"      # 옵션 챕터
    r"([^|]+?)\s*\|"                    # 모형 이름
    r"[^|]*?\s*\|"                       # 가운데 열 (옵션)
    r"\s*\*?\*?(\d+\.\d+)\*?\*?\s*\|"    # MAPE 값
)

# 더 단순한 패턴 — | 모형 | ... | 숫자 |
simple_pat = re.compile(
    r"\|\s*\*?\*?([^|*\n]+?)\*?\*?\s*\|"
    r"(?:\s*[^|]*\|)*"
    r"\s*\*?\*?(\d+\.\d+)\*?\*?\s*\|"
)

# 모형 이름 정규화
def normalize_model(s):
    s = s.strip().replace("*", "").replace("`", "")
    s = re.sub(r"\s+", " ", s)
    # 흔한 표기 통일
    s = s.lower()
    # "회귀 m5" "M5 회귀" 등 통일
    aliases = {
        r"회귀\s*m5": "회귀 M5",
        r"\bm5\b": "회귀 M5",
        r"seasonal\s*naive": "Seasonal Naive",
        r"seasonal\s*naïve": "Seasonal Naive",
        r"hw\s*add": "HW additive",
        r"hw\s*mult": "HW multiplicative",
        r"holt.winters": "Holt-Winters",
        r"\bes\b": "지수평활",
        r"sarimax\s*\+\s*lstm": "SARIMAX + LSTM",
    }
    for pat, name in aliases.items():
        if re.search(pat, s):
            return name
    return s.title()

# 본문에서 표 후보 줄 추출 — *MAPE* 라는 단어가 가까이 있는 표만
results = defaultdict(list)  # chapter -> [(model, mape_str, line)]
for fp in chapter_files:
    cm = re.match(r"^\d{2}_ch(\d{2})_", fp.name)
    cn = int(cm.group(1))
    text = fp.read_text(encoding="utf-8")
    lines = text.splitlines()
    # MAPE 가 헤더에 있는 표만 추적
    in_mape_table = False
    for i, line in enumerate(lines):
        # 표 헤더에 MAPE 포함?
        if line.strip().startswith("|") and "MAPE" in line:
            in_mape_table = True
            continue
        if line.strip().startswith("|---") or line.strip().startswith("|:--"):
            continue
        if not line.strip().startswith("|"):
            in_mape_table = False
            continue
        if in_mape_table and "MAPE" not in line and re.search(r"\d+\.\d+", line):
            # 모형 이름 + MAPE 추출
            cells = [c.strip() for c in line.split("|") if c.strip()]
            # 모형 이름: 일반적으로 두 번째 또는 첫 번째 셀
            # MAPE: 숫자만 있는 마지막 셀
            mape_val = None
            model_name = None
            for c in cells:
                if re.fullmatch(r"\*?\*?\d+\.\d+\*?\*?", c):
                    mape_val = float(c.replace("*", ""))
            # 모형 이름은 셀 중 가장 긴 텍스트 셀 (숫자 아닌)
            text_cells = [c for c in cells if not re.fullmatch(r"\*?\*?\d+\.?\d*\*?\*?", c)
                          and not re.fullmatch(r"\d+장", c)]
            if text_cells and mape_val is not None:
                model_name = normalize_model(text_cells[-1])
                results[normalize_model(model_name)].append({
                    "chapter": cn,
                    "file": fp.name,
                    "line": i + 1,
                    "mape": mape_val,
                    "raw": line.strip()[:120],
                })

# 같은 모형의 MAPE가 챕터마다 다른가?
inconsistencies = []
for model, entries in results.items():
    mapes = set(e["mape"] for e in entries)
    if len(mapes) > 1:
        inconsistencies.append((model, entries))

# 보고서
out = []
out.append("# 챕터별 누적 결과 표 정합성 검사")
out.append("")
out.append("> 본 책의 모든 누적 MAPE 표를 추출해 *동일 모형이 챕터마다 동일한 MAPE* 로 보고되는지 검사.")
out.append("")
out.append(f"- 추출된 (모형, 챕터) 쌍: {sum(len(v) for v in results.values())}")
out.append(f"- 등장 모형 (정규화): {len(results)}")
out.append(f"- *MAPE 불일치 모형*: **{len(inconsistencies)}**")
out.append("")
out.append("---")
out.append("")

out.append("## 1. 모형별 MAPE 일관성 점검")
out.append("")
if not inconsistencies:
    out.append("*모든 모형이 챕터 간 일관된 MAPE 를 보고합니다.* ✅")
else:
    for model, entries in inconsistencies:
        out.append(f"### 🟡 `{model}` — {len(set(e['mape'] for e in entries))} 개 서로 다른 MAPE")
        out.append("")
        for e in entries:
            out.append(f"- `{e['file']}:{e['line']}` — MAPE {e['mape']} — \"{e['raw']}\"")
        out.append("")

out.append("## 2. 전체 모형·MAPE 인벤토리")
out.append("")
for model in sorted(results.keys()):
    entries = results[model]
    mapes = sorted(set(e["mape"] for e in entries))
    mapes_str = ", ".join(str(m) for m in mapes)
    chapters_str = ", ".join(str(e["chapter"]) for e in sorted(entries, key=lambda x: x["chapter"]))
    out.append(f"- **{model}** — MAPE: {mapes_str} (등장 챕터: {chapters_str})")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report: {REPORT}")
print(f"  Unique models: {len(results)}")
print(f"  Inconsistencies: {len(inconsistencies)}")
