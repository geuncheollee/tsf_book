"""23_extract_identifiers.py - 본문 인용 시 명시된 식별자 (Table/Figure/Section/Page) 추출.

인용 시 *구체적 페이지/표/그림/절* 을 명시한 경우, 그 식별자가 *원 논문에 실제로 존재하는지* 는
자동 검증이 불가능하다 (논문 PDF 본문 접근 필요). 그러나 *어떤 인용에 어떤 식별자가 따라붙는지*
를 **목록화** 해두면, 출판 전 *수동 점검 체크리스트* 로 사용할 수 있다.

본 스크립트는:
1. 본문 인용 (Author, Year) 또는 Author (Year) 의 *주변 ±200자* 에서 식별자 패턴 추출
2. 인용·식별자 쌍을 검증 체크리스트 보고서로 출력

출력: code/identifier_checklist.md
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
REPORT = Path(r"D:/Research/TSF/code/identifier_checklist.md")

# 본문 챕터만 (참고문헌 제외)
body_chapters = sorted(p for p in M2.glob("*.md")
                       if p.name[0:2].isdigit() and "ch" in p.name)

# 인용 패턴
cite_pat = re.compile(
    r"\b([A-Z][a-zA-Z\-]+(?:\s+(?:&|and|et\s+al\.|,)\s*[A-Z][a-zA-Z\-]*)*)\s*\((\d{4}[a-z]?)\)"
)

# 식별자 패턴
id_patterns = {
    "Table":    re.compile(r"\bTable\s+(\d+(?:\.\d+)*)", re.I),
    "Figure":   re.compile(r"\b(?:Figure|Fig\.?)\s+(\d+(?:\.\d+)*)", re.I),
    "Section":  re.compile(r"\bSection\s+(\d+(?:\.\d+)*)", re.I),
    "Chapter":  re.compile(r"\bChapter\s+(\d+)", re.I),
    "Page":     re.compile(r"\bp{1,2}\.\s*(\d+(?:\-\d+)?)"),
    "Eq":       re.compile(r"\b(?:Eq\.?|Equation)\s+\(?(\d+(?:\.\d+)*)\)?", re.I),
    "절(Korean)": re.compile(r"(\d+\.\d+(?:\.\d+)?)\s*절"),
    "Table(Korean)": re.compile(r"표\s*(\d+(?:[-\.]\d+)*)"),
    "Figure(Korean)": re.compile(r"그림\s*(\d+(?:[-\.]\d+)*)"),
}

# 참고문헌 섹션 시작 — 이후 제외
ref_section_pat = re.compile(r"^##\s+\d+장\s+참고문헌|^## 참고문헌", re.M)

results = []  # [(file, line_num, citation, identifier_type, identifier_value, context)]

for fp in body_chapters:
    text = fp.read_text(encoding="utf-8")
    m = ref_section_pat.search(text)
    body_only = text[: m.start()] if m else text
    lines = body_only.splitlines()

    for i, line in enumerate(lines, 1):
        # 한 줄에 인용과 식별자가 *같이* 있는 경우만 후보
        cites = list(cite_pat.finditer(line))
        if not cites:
            continue
        for id_type, pat in id_patterns.items():
            for id_match in pat.finditer(line):
                id_val = id_match.group(1)
                # 가장 가까운 인용 찾기 (식별자 앞 ±150자 내)
                id_pos = id_match.start()
                nearest = None
                nearest_dist = 1e9
                for c in cites:
                    dist = abs(c.start() - id_pos)
                    if dist < nearest_dist:
                        nearest_dist = dist
                        nearest = c
                if nearest and nearest_dist <= 200:
                    citation = f"{nearest.group(1)} ({nearest.group(2)})"
                    results.append({
                        "file": fp.name,
                        "line": i,
                        "citation": citation,
                        "id_type": id_type,
                        "id_value": id_val,
                        "context": line.strip()[:250],
                    })

# 보고서 생성
by_cite = defaultdict(list)
for r in results:
    by_cite[r["citation"]].append(r)

lines_out = []
lines_out.append("# 인용·식별자 검증 체크리스트")
lines_out.append("")
lines_out.append("> 본문에서 *특정 Table·Figure·Section·Page* 를 명시한 인용을 모두 추출했습니다.")
lines_out.append("> 출판 전, 원 논문 PDF로 *각 식별자가 실제 존재하는지* 수동 점검하세요.")
lines_out.append("")
lines_out.append(f"- 총 인용·식별자 쌍: **{len(results)}**")
lines_out.append(f"- 식별자가 명시된 *고유 인용*: **{len(by_cite)}**")
lines_out.append("")
lines_out.append("---")
lines_out.append("")

if not results:
    lines_out.append("*인용 주변에 특정 식별자(Table/Figure/Page 등)를 명시한 사례가 없습니다.* ✅")
else:
    for cite in sorted(by_cite.keys()):
        items = by_cite[cite]
        lines_out.append(f"## {cite}")
        for r in items:
            lines_out.append(
                f"- [ ] **{r['id_type']} {r['id_value']}** — `{r['file']}:{r['line']}`"
            )
            lines_out.append(f"  > {r['context'][:200]}")
            lines_out.append("")

REPORT.write_text("\n".join(lines_out), encoding="utf-8")
print(f"Report written: {REPORT}")
print(f"  Total citation-identifier pairs: {len(results)}")
print(f"  Unique cited works with identifiers: {len(by_cite)}")
