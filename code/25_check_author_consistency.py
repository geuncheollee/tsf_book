"""25_check_author_consistency.py - 책 전체 *공동 저자 표기* 일관성 검사.

같은 논문이 본문에서 *복수 형식* 으로 인용되면 (예: 첫 인용에서는 전체 저자, 후속 인용에서는 et al.),
APA 7판 등 표준 양식의 일관성을 위반한다. 본 스크립트는:

1. 본문에서 (Author, Year) 또는 Author (Year) 형식의 인용을 모두 추출
2. *동일 (연도, 첫 저자 성)* 으로 그룹화
3. 그룹 내에 *서로 다른 표기 형식* 이 섞여 있는 경우 보고

APA 7판 규칙 (참고):
- 저자 1명: Author (Year)
- 2명: Author1 & Author2 (Year)
- 3+명: 첫 인용 시 모든 저자, 이후 first et al. (Year)  ← 2판 규칙
- APA 7판은: 3+명 항상 first et al. (Year) (첫 인용 포함)

본 책의 정책: APA 7판 + 일관성

출력: code/author_consistency_report.md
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
REPORT = Path(r"D:/Research/TSF/code/author_consistency_report.md")

body_chapters = sorted(p for p in M2.glob("*.md")
                       if p.name[0:2].isdigit() and "ch" in p.name)

# 인용 추출 — 본문 텍스트 형식 인용
# (1) 텍스트 인용: "Author (Year)" 또는 "Author1, Author2, & Author3 (Year)"
# (2) 괄호 인용: "(Author, Year)" 또는 "(Author1 & Author2, Year)"

# 텍스트 인용 — 저자 부분이 () 이전
text_cite = re.compile(
    r"(?<![A-Za-z])"
    r"(?P<authors>[A-Z][a-zA-Z\-']+"
    r"(?:,?\s+(?:[A-Z]\.\s*)+)?"  # initials optional
    r"(?:(?:,\s*|\s+&\s+|\s+and\s+)"
    r"[A-Z][a-zA-Z\-']+"
    r"(?:,?\s+(?:[A-Z]\.\s*)+)?)"
    r"*(?:\s+et\s+al\.)?)"
    r"\s*\((?P<year>\d{4}[a-z]?)\)"
)

# 괄호 인용
paren_cite = re.compile(
    r"\((?P<authors>[A-Z][a-zA-Z\-']+"
    r"(?:(?:,\s*|\s+&\s+|\s+and\s+)"
    r"[A-Z][a-zA-Z\-']+)*"
    r"(?:\s+et\s+al\.)?),\s*(?P<year>\d{4}[a-z]?)\)"
)

# 참고문헌 섹션 제외
ref_section_pat = re.compile(r"^##\s+\d+장\s+참고문헌|^## 참고문헌", re.M)

def normalize_first_author(authors):
    """첫 저자 성만 추출. 'Lee, G.-C., Lee, H., & Koo, H.-Y.' → 'Lee'."""
    s = authors.strip()
    # et al. 제거
    s = re.sub(r"\s+et\s+al\.\s*$", "", s)
    # 첫 단어 (콤마 또는 & 또는 and 이전)
    first = re.split(r"[,&]|\s+and\s+", s)[0].strip()
    # initials 제거 ("Lee, G.-C." → "Lee")
    first = re.sub(r"\s*[A-Z]\.\s*$", "", first)
    return first

def categorize_form(authors):
    """저자 표기 형식 분류."""
    s = authors.strip()
    if re.search(r"\bet\s+al\.", s):
        return "et al."
    # 저자 수 세기 (& 또는 and 또는 콤마로 분리)
    parts = re.split(r"\s*&\s*|\s+and\s+|,(?!\s*[A-Z]\.)", s)
    n = sum(1 for p in parts if p.strip() and not re.match(r"^[A-Z]\.", p.strip()))
    return f"full({n})"

# 인용 수집
all_cites = []  # (file, line, authors_raw, year, first_author, form)

for fp in body_chapters:
    text = fp.read_text(encoding="utf-8")
    m = ref_section_pat.search(text)
    body_only = text[: m.start()] if m else text

    for line_idx, line in enumerate(body_only.splitlines(), 1):
        for pat in (text_cite, paren_cite):
            for mm in pat.finditer(line):
                authors_raw = mm.group("authors").strip()
                year = mm.group("year")
                first = normalize_first_author(authors_raw)
                form = categorize_form(authors_raw)
                # 표 안의 *반복 셀* 노이즈 제외 (간단 휴리스틱)
                if len(authors_raw) < 3 or authors_raw[0].islower():
                    continue
                all_cites.append({
                    "file": fp.name,
                    "line": line_idx,
                    "authors_raw": authors_raw,
                    "year": year,
                    "first": first,
                    "form": form,
                })

# 동일 (first, year) 그룹화
groups = defaultdict(list)
for c in all_cites:
    groups[(c["first"], c["year"])].append(c)

# 불일치: 그룹 내에 form이 *둘 이상* 인 경우
inconsistent = {}
for key, cites in groups.items():
    forms = set(c["form"] for c in cites)
    if len(forms) > 1:
        inconsistent[key] = cites

# 보고서
out = []
out.append("# 공동 저자 표기 일관성 검사 (APA 7판)")
out.append("")
out.append("> 같은 논문이 본문에서 *복수 표기 형식* 으로 인용된 경우를 추출했습니다.")
out.append("> APA 7판 권고: 3명 이상 저자는 *모든 인용에서 *first et al. (Year)*** 형식 유지.")
out.append("")
out.append(f"- 총 본문 인용: **{len(all_cites)}**")
out.append(f"- 고유 (첫 저자, 연도) 그룹: **{len(groups)}**")
out.append(f"- 표기 *불일치* 그룹: **{len(inconsistent)}**")
out.append("")
out.append("---")
out.append("")

if not inconsistent:
    out.append("*표기 형식 불일치가 없습니다.* ✅")
else:
    for (first, year), cites in sorted(inconsistent.items()):
        forms = set(c["form"] for c in cites)
        out.append(f"## {first} ({year})")
        out.append(f"- 사용된 표기 형식: {sorted(forms)}")
        out.append("- 인용 위치:")
        for c in cites:
            out.append(
                f"  - `{c['file']}:{c['line']}` — *{c['form']}* — \"{c['authors_raw']}\""
            )
        out.append("")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report written: {REPORT}")
print(f"  Total body citations: {len(all_cites)}")
print(f"  Unique groups: {len(groups)}")
print(f"  Inconsistent groups: {len(inconsistent)}")
