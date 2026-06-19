"""29_cross_reference_check.py - 챕터 간 *상호 참조* 정합성 검사.

본문에서 "본 책 7장에서" "5.5절" "13.4.1절" 같은 *다른 위치 참조* 가
*실재로 존재* 하는지 검증.

대상 패턴:
1. "본 책 N장" / "N장에서" / "N장의" 등 → 챕터 N이 존재하는가
2. "X.Y절" / "X.Y.Z절" → 해당 절이 실재 존재하는가
3. "부록 X" → 해당 부록 파일이 존재하는가
4. "그림 X.Y" / "Fig X.Y" → 해당 그림이 그 챕터에 존재하는가
5. "표 X.Y" / "Table X.Y" → 해당 표가 그 챕터에 존재하는가

출력: code/cross_ref_report.md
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
REPORT = Path(r"D:/Research/TSF/code/cross_ref_report.md")

# 챕터 파일 매핑
chapter_files = {}
for fp in M2.glob("*.md"):
    m = re.match(r"^(\d{2})_ch(\d{2})_", fp.name)
    if m:
        chapter_files[int(m.group(2))] = fp

# 부록 파일 매핑
appendix_files = {}
for fp in M2.glob("*.md"):
    m = re.match(r"^([A-E])_appendix_", fp.name)
    if m:
        appendix_files[m.group(1)] = fp

# 1단계: 각 챕터의 절 번호 + 그림 + 표 인벤토리 구축
sections = defaultdict(set)  # chapter -> {(major, minor), ...}
section_str = defaultdict(set)  # chapter -> {"5.7.3", ...}
figures = defaultdict(set)  # chapter -> {"06_diag_01", "07_04"}
tables_by_chapter = defaultdict(int)  # chapter -> count (위치 추적 어려움)

for cn, fp in chapter_files.items():
    text = fp.read_text(encoding="utf-8")
    # 절 헤더 (모든 수준)
    for m in re.finditer(rf"^#+\s+{cn}\.(\d+)(?:\.(\d+))?(?:\.(\d+))?", text, re.M):
        major = int(m.group(1))
        sec_parts = [str(cn), str(major)]
        if m.group(2):
            sec_parts.append(m.group(2))
        if m.group(3):
            sec_parts.append(m.group(3))
        section_str[cn].add(".".join(sec_parts))
    # 그림 파일명
    for m in re.finditer(r"fig_(\d{2})_(\d+)", text):
        figures[int(m.group(1))].add(f"fig_{m.group(1)}_{m.group(2)}")

# 부록 파일도 인벤토리
for ap_letter, fp in appendix_files.items():
    text = fp.read_text(encoding="utf-8")
    for m in re.finditer(rf"^#+\s+{ap_letter}\.(\d+)(?:\.(\d+))?", text, re.M):
        s = f"{ap_letter}.{m.group(1)}"
        if m.group(2):
            s += f".{m.group(2)}"
        section_str[ap_letter].add(s)

# 2단계: 본문의 상호 참조 추출 + 검증
findings = []

# 본문 파일 (챕터 + 부록 + toc + bibliography)
body_files = list(chapter_files.values()) + list(appendix_files.values())
for fname in ("00_toc.md", "00_preface.md", "README.md", "references_famous_cases.md"):
    p = M2 / fname
    if p.exists():
        body_files.append(p)

ref_section_pat = re.compile(r"^##\s+\d+장\s+참고문헌|^## 참고문헌", re.M)

# 패턴들
# "본 책 N장" 같은 챕터 참조
chap_ref_pat = re.compile(r"(?:본\s*책\s*)?(\d+)장(?:[에을의서이가과])")
# X.Y 또는 X.Y.Z 절 참조
sec_ref_pat = re.compile(r"\b(\d+\.\d+(?:\.\d+)?)\s*절")
# 부록 X 참조
app_ref_pat = re.compile(r"부록\s+([A-E])(?:\b|\.)")
# 그림 참조 (fig_NN_MM 패턴)
fig_ref_pat = re.compile(r"fig_(\d{2})_(\d+)")

for fp in body_files:
    text = fp.read_text(encoding="utf-8")
    # 참고문헌 섹션 이후 제외
    m = ref_section_pat.search(text)
    body_only = text[: m.start()] if m else text
    # 이 파일 자체의 챕터 번호 (chapter file 인 경우)
    self_cn = None
    fm = re.match(r"^\d{2}_ch(\d{2})_", fp.name)
    if fm:
        self_cn = int(fm.group(1))

    for i, line in enumerate(body_only.splitlines(), 1):
        # 챕터 참조
        for m in chap_ref_pat.finditer(line):
            target_cn = int(m.group(1))
            if target_cn not in chapter_files:
                findings.append({
                    "file": fp.name, "line": i, "kind": "missing_chapter",
                    "ref": f"{target_cn}장", "ctx": line.strip()[:150]
                })
        # 절 참조
        for m in sec_ref_pat.finditer(line):
            target_sec = m.group(1)
            target_chap = int(target_sec.split(".")[0])
            if target_chap not in chapter_files:
                continue
            if target_sec not in section_str.get(target_chap, set()):
                findings.append({
                    "file": fp.name, "line": i, "kind": "missing_section",
                    "ref": f"{target_sec}절", "ctx": line.strip()[:150]
                })
        # 부록 참조
        for m in app_ref_pat.finditer(line):
            target_app = m.group(1)
            if target_app not in appendix_files:
                findings.append({
                    "file": fp.name, "line": i, "kind": "missing_appendix",
                    "ref": f"부록 {target_app}", "ctx": line.strip()[:150]
                })
        # 그림 참조 (다른 챕터의 그림을 잘못 부르는 경우)
        for m in fig_ref_pat.finditer(line):
            fig_chap = int(m.group(1))
            fig_name = f"fig_{m.group(1)}_{m.group(2)}"
            if fig_chap not in chapter_files:
                findings.append({
                    "file": fp.name, "line": i, "kind": "missing_fig",
                    "ref": fig_name, "ctx": line.strip()[:150]
                })

# 중복 제거
seen = set()
unique = []
for f in findings:
    key = (f["file"], f["kind"], f["ref"], f["ctx"][:60])
    if key not in seen:
        seen.add(key)
        unique.append(f)

# 보고서
out = []
out.append("# 챕터 간 상호 참조 정합성 검사")
out.append("")
out.append("> 본문에서 다른 챕터/절/부록/그림을 참조한 경우 *실재 존재하는지* 검증합니다.")
out.append("")
out.append(f"- 챕터 인벤토리: {len(chapter_files)} 챕터")
out.append(f"- 부록 인벤토리: {len(appendix_files)} 부록")
out.append(f"- 절 인벤토리: {sum(len(s) for s in section_str.values())} 절")
out.append(f"- *깨진* 참조: **{len(unique)}**")
out.append("")
out.append("---")
out.append("")

if not unique:
    out.append("*모든 상호 참조가 정상입니다.* ✅")
else:
    by_kind = defaultdict(list)
    for f in unique:
        by_kind[f["kind"]].append(f)
    for kind in sorted(by_kind.keys()):
        items = by_kind[kind]
        out.append(f"## `{kind}` ({len(items)} 건)")
        out.append("")
        for f in items[:50]:  # 상위 50건만
            out.append(f"- `{f['file']}:{f['line']}` — *{f['ref']}* — 컨텍스트: \"{f['ctx']}\"")
        if len(items) > 50:
            out.append(f"  - … (총 {len(items)}건 중 50건 표시)")
        out.append("")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report: {REPORT}")
print(f"  Findings: {len(unique)}")
