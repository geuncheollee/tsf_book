"""18_precise_verify.py - 연도 기반 정밀 매칭으로 진짜 오류만 식별."""
import re, sys, json
from pathlib import Path
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")
RES = Path(r"D:/Research/TSF/results")

ch_files = sorted([p for p in M2.glob("*.md")
                    if p.name not in ("bibliography.md", "references_famous_cases.md",
                                      "00_toc.md", "README.md")])

# 본문에서 (YYYY) 직전의 어떤 단어든 추출 — 단, 인용 문맥인지 판단
# 패턴: 단어 + (YYYY) — 영문/한글 모두
inline_year_pat = re.compile(r"\b((?:[A-Z][A-Za-z\.\-]+(?:[,&\s]+(?:et\s*al\.|[A-Z][A-Za-z\.\-]+))*"
                              r"|[가-힯]+(?:[ &·,]\s*[가-힯]+)*))\s*\((\d{4}[a-z]?)\)")

# 챕터 참고문헌의 (YYYY) — 라인의 첫 부분이 저자 정보
ref_line_pat = re.compile(r"^[-•]\s+(.+?)\s*\((\d{4}[a-z]?)\)", re.MULTILINE)

def extract_section(text, header_re):
    m = re.search(header_re, text, re.DOTALL)
    if not m:
        return None, text
    section = m.group(1)
    body = text[:m.start()]
    return section, body

def clean_token(s):
    # 인용 후보가 *실제 인용* 인지 판단
    # 너무 짧거나 한국어 일반 단어 제외
    s = s.strip().lower()
    # 한국어 일반 단어 (저자 아님) 제외
    blacklist = {"학습", "정전", "개월", "검증", "예측", "월별", "일별",
                 "mape", "rmse", "mae", "xgboost", "lightgbm", "tensorflow",
                 "pytorch", "table", "figure", "fig", "chapter", "section",
                 "report", "appendix", "form", "ch", "data", "code",
                 "doi", "html", "url", "isbn", "year", "month",
                 "g.-c.", "j.-y.", "h.-y.", "j.", "g.", "h.", "s.",
                 "lee, g.-c.", "han, j."}
    if s in blacklist:
        return None
    # 너무 짧음
    if len(s) < 2:
        return None
    return s

def is_real_citation(author_str, body, position):
    """본문 맥락이 인용인지 판단 — 코드 블록 안이거나 표 안이면 제외."""
    # 코드 블록 안인지 확인
    pre = body[:position]
    code_open = pre.count("```")
    if code_open % 2 == 1:  # inside code block
        return False
    return True

print("="*78)
print("PRECISE REFERENCE VERIFICATION")
print("="*78)

real_orphans = defaultdict(list)
all_real_citations = defaultdict(set)
all_chapter_refs = defaultdict(set)

for fp in ch_files:
    text = fp.read_text(encoding="utf-8")
    # 챕터 참고문헌 절 분리
    m = re.search(r"##\s+[^#\n]*참고문헌[^#\n]*\n(.+?)(?=\n##\s|\Z)",
                  text, re.DOTALL)
    if m:
        ref_section = m.group(1)
        body = text[:m.start()]
    else:
        ref_section = ""
        body = text

    # 본문 (YYYY) 인용 추출
    body_years = set()
    for m in inline_year_pat.finditer(body):
        author_str, year = m.group(1), m.group(2)
        if not is_real_citation(author_str, body, m.start()):
            continue
        token = clean_token(author_str)
        if token is None:
            continue
        # year만 기록 (연도 기반 매칭)
        body_years.add((token, year))

    # 챕터 참고문헌 연도 추출
    ref_years = set()
    for m in ref_line_pat.finditer(ref_section):
        ref_str, year = m.group(1).strip(), m.group(2)
        ref_years.add(year)

    all_real_citations[fp.name] = body_years
    all_chapter_refs[fp.name] = ref_years

    # 본문 인용 중 *해당 연도 자체가* 챕터 참고문헌에 없으면 진짜 오류
    body_years_only = set(y for _, y in body_years)
    missing_years = body_years_only - ref_years

    if missing_years:
        for au, yr in body_years:
            if yr in missing_years:
                real_orphans[fp.name].append((au, yr))

print()
for ch in sorted(real_orphans.keys()):
    orphans = real_orphans[ch]
    if orphans:
        print(f"[{ch}]")
        for au, yr in orphans:
            print(f"    Body citation '{au} ({yr})' - year not in chapter ref list")
        print()

if not real_orphans:
    print("OK: No real orphan citations found")

# 통합 bib 연도 매칭
biblio = M2/"bibliography.md"
btext = biblio.read_text(encoding="utf-8")
biblio_years_authors = defaultdict(set)  # year -> set of first author lastnames
for m in ref_line_pat.finditer(btext):
    ref_str, year = m.group(1).strip(), m.group(2)
    # 첫 저자 추출
    first = re.match(r"([A-Za-z\-가-힯]+)", ref_str)
    if first:
        biblio_years_authors[year].add(first.group(1).lower())

print()
print("="*78)
print("[Check] Body citations not findable in bibliography.md")
print("="*78)
all_missing = []
for ch in sorted(all_real_citations.keys()):
    for au, yr in all_real_citations[ch]:
        # 마지막 저자 패턴인지 판단 - bibliography에 그 연도가 있고
        # 그 연도의 항목 중 본문 인용의 어느 부분이 첫 저자와 매치하는지 확인
        if yr not in biblio_years_authors:
            all_missing.append((ch, au, yr))
            continue
        # 본문 인용 token이 bibliography 첫 저자 중 하나와 매치?
        # 또는 마지막 단어인지 확인
        token_parts = re.split(r"[ ,&]+", au.lower())
        matches = False
        for part in token_parts:
            if part in biblio_years_authors[yr]:
                matches = True; break
        if not matches:
            all_missing.append((ch, au, yr))

if all_missing:
    print(f"\n{len(all_missing)} body citations not findable in bibliography.md:")
    for ch, au, yr in all_missing[:30]:
        print(f"  [{ch}] '{au} ({yr})'")
else:
    print("OK: All body citations found in bibliography.md")

print()
print("="*78)
print(f"SUMMARY:")
print(f"  Real chapter-level orphans:   {sum(len(v) for v in real_orphans.values())}")
print(f"  Body cites missing in biblio: {len(all_missing)}")
print("="*78)
