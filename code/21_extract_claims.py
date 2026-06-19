"""21_extract_claims.py - 본문 인용 + 주변 문장 추출 (검증용)."""
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")

# 본문 챕터만 (참고문헌·부록 제외)
body_chapters = sorted(p for p in M2.glob("*.md")
                       if p.name[0:2].isdigit() and "ch" in p.name)

# 인용 패턴 — 두 가지
# (1) "Author (Year)" 또는 "Author et al. (Year)"
pat_inline = re.compile(
    r"([A-Z][a-zA-Z\-]+(?:,\s+(?:[A-Z]\.|\w+))?"
    r"(?:\s+(?:&|and|,)\s+[A-Z][a-zA-Z\-]+)*"
    r"(?:\s+et\s+al\.)?)\s*\((\d{4}[a-z]?)\)"
)
# (2) "(Author, Year)" 또는 "(Author et al., Year)"
pat_paren = re.compile(
    r"\(([A-Z][a-zA-Z\-]+(?:\s+(?:&|and|,)\s+[A-Z][a-zA-Z\-]+)*"
    r"(?:\s+et\s+al\.)?),\s*(\d{4}[a-z]?)\)"
)

# 참고문헌 섹션 시작 패턴 — 이후는 제외
ref_section_pat = re.compile(r"^##\s+\d+장\s+참고문헌|^## 참고문헌|^## 통합 참고문헌", re.M)

claims = []
for fp in body_chapters:
    text = fp.read_text(encoding="utf-8")
    # 참고문헌 섹션 이전만
    m = ref_section_pat.search(text)
    if m:
        text = text[:m.start()]
    # 라인 단위 + 컨텍스트
    paragraphs = re.split(r"\n\n+", text)
    for para in paragraphs:
        if len(para) < 30 or para.startswith("```") or para.startswith("|"):
            continue
        for match in pat_inline.finditer(para):
            author, year = match.group(1), match.group(2)
            claims.append({
                "file": fp.name,
                "author": author.strip(),
                "year": year,
                "context": para.strip().replace("\n", " ")[:500]
            })
        for match in pat_paren.finditer(para):
            author, year = match.group(1), match.group(2)
            claims.append({
                "file": fp.name,
                "author": author.strip(),
                "year": year,
                "context": para.strip().replace("\n", " ")[:500]
            })

# 중복 제거 (같은 파일/저자/연도/컨텍스트 시작 50자)
seen = set()
unique = []
for c in claims:
    key = (c["file"], c["author"], c["year"], c["context"][:80])
    if key not in seen:
        seen.add(key)
        unique.append(c)

print(f"Total unique citations: {len(unique)}")
print()
# 챕터별 그룹
from collections import defaultdict
by_file = defaultdict(list)
for c in unique:
    by_file[c["file"]].append(c)

for fname in sorted(by_file.keys()):
    print(f"\n{'='*80}")
    print(f"FILE: {fname}  ({len(by_file[fname])} citations)")
    print('='*80)
    for c in by_file[fname]:
        print(f"\n[{c['author']} ({c['year']})]")
        print(f"  Context: {c['context'][:300]}")

print(f"\n\nTotal: {len(unique)} unique body citations across {len(by_file)} chapters")
