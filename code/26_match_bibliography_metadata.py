"""26_match_bibliography_metadata.py - 본문 인용 메타데이터 vs CrossRef 자동 일치 검사.

22_verify_dois.py 가 만든 doi_cache.json 을 사용:
- 각 DOI에 대해 CrossRef 메타데이터 (제목, 저자, 연도) 를 가져왔음
- 본문 인용 줄에서 *저자·연도·저널* 을 추출해 CrossRef 와 비교
- 불일치 발견 시 경고

이 검사는 *인용 메타데이터가 *실재 논문과 일치하는지*** 의 *체크포인트* 역할을 한다.
완전 자동은 아니지만, 명백한 불일치 (저자 성 다름, 연도 차이 등) 를 빠르게 잡는다.

출력: code/metadata_match_report.md
"""
import json
import re
import sys
import unicodedata
from pathlib import Path
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")
CACHE = Path(r"D:/Research/TSF/code/doi_cache.json")
REPORT = Path(r"D:/Research/TSF/code/metadata_match_report.md")

if not CACHE.exists():
    print("ERROR: doi_cache.json not found. Run 22_verify_dois.py first.")
    sys.exit(1)

cache = json.loads(CACHE.read_text(encoding="utf-8"))

def normalize(s):
    """Lowercase + remove non-alphanum for fuzzy match."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-zA-Z0-9 ]", "", s).lower()
    return s.strip()

def first_author_family(meta):
    """CrossRef 응답에서 첫 저자 family name."""
    authors = meta.get("authors", [])
    if not authors:
        return None
    return authors[0].split(",")[0].strip()

# DOI 위치별 본문 인용 정보 (DOI 포함 줄 + 인접 줄에서 저자·연도 추출 시도)
doi_in_url = re.compile(r"https?://(?:dx\.)?doi\.org/(10\.\d{4,9}/[^\s]+)")
doi_bare = re.compile(r"(?<!doi\.org/)(?:doi:\s*)?(10\.\d{4,9}/[^\s]+)")

def clean_doi(doi):
    doi = doi.rstrip(".,;`>")
    while doi.endswith("]"):
        doi = doi[:-1]
    while doi.endswith(")") and doi.count("(") < doi.count(")"):
        doi = doi[:-1]
    return doi.lower()

# 본문 인용 텍스트 패턴
# "Author1, Author2, & Author3 (Year). Title. *Journal*"
ref_line = re.compile(
    r"([A-Z][a-zA-Z\-']+(?:[^()]{0,250}?))"  # authors and title up to year
    r"\((\d{4}[a-z]?)\)\.?\s*"                # (Year).
    r"([^*]+?)\.\s*"                          # Title.
    r"\*([^*]+)\*",                           # *Journal*
)

findings = []  # {file, line, doi, issue, body, crossref}

for fp in sorted(M2.glob("*.md")):
    text = fp.read_text(encoding="utf-8")
    for i, line in enumerate(text.splitlines(), 1):
        dois_in_line = []
        for m in doi_in_url.finditer(line):
            dois_in_line.append(clean_doi(m.group(1)))
        for m in doi_bare.finditer(line):
            pre = line[max(0, m.start()-15):m.start()]
            if "doi.org" not in pre:
                dois_in_line.append(clean_doi(m.group(1)))
        if not dois_in_line:
            continue
        # 본문 인용에서 저자·연도·저널 추출
        body_match = ref_line.search(line)
        if not body_match:
            continue
        body_authors = body_match.group(1).strip().rstrip(",")
        body_year = body_match.group(2)
        body_title = body_match.group(3).strip()
        body_journal = body_match.group(4).strip()

        for doi in dois_in_line:
            meta = cache.get(doi)
            if not meta or not meta.get("found"):
                continue
            cr_year = str(meta.get("year") or "")
            cr_title = meta.get("title", "")
            cr_journal = meta.get("container", "")
            cr_first = first_author_family(meta) or ""

            issues = []
            # 연도 일치
            if body_year != cr_year:
                issues.append(f"year: 본문={body_year} vs CrossRef={cr_year}")
            # 첫 저자 성 일치
            n_body_first = normalize(body_authors.split(",")[0].split("&")[0].strip())
            n_cr_first = normalize(cr_first)
            if cr_first and n_cr_first and n_body_first and (
                n_cr_first not in n_body_first and n_body_first not in n_cr_first
            ):
                issues.append(f"first author: 본문='{body_authors[:60]}' vs CrossRef='{cr_first}'")
            # 저널 일치 (느슨한 부분 일치)
            n_body_j = normalize(body_journal)
            n_cr_j = normalize(cr_journal)
            if n_body_j and n_cr_j and (
                n_body_j[:30] not in n_cr_j and n_cr_j[:30] not in n_body_j
            ):
                issues.append(f"journal: 본문='{body_journal[:60]}' vs CrossRef='{cr_journal[:60]}'")
            # 제목 일치 (느슨한 부분 일치, 첫 30자)
            n_body_t = normalize(body_title)
            n_cr_t = normalize(cr_title)
            if n_body_t and n_cr_t and len(n_body_t) > 15 and len(n_cr_t) > 15:
                # 부분 매치
                if n_body_t[:25] not in n_cr_t and n_cr_t[:25] not in n_body_t:
                    issues.append(f"title: 본문='{body_title[:60]}' vs CrossRef='{cr_title[:60]}'")

            if issues:
                findings.append({
                    "file": fp.name,
                    "line": i,
                    "doi": doi,
                    "issues": issues,
                    "body": f"{body_authors} ({body_year}). {body_title}. {body_journal}"[:200],
                })

# 보고서
out = []
out.append("# 인용 메타데이터 ↔ CrossRef 자동 일치 검사")
out.append("")
out.append("> 본문 인용 (저자, 연도, 제목, 저널) vs CrossRef 응답을 자동 비교한 결과입니다.")
out.append("> *불일치 발견 시 *수동 확인* 권장 — 자동 비교에는 표기 다양성 (예: 약어, 부제) 으로 인한 false positive 가 있을 수 있습니다.")
out.append("")
out.append(f"- 비교한 (DOI, 인용) 쌍 수: 캐시 기반")
out.append(f"- 불일치로 *플래그된* 인용: **{len(findings)}**")
out.append("")
out.append("---")
out.append("")

if not findings:
    out.append("*모든 인용 메타데이터가 CrossRef 응답과 자동 일치 검사에서 일관됩니다.* ✅")
else:
    by_file = defaultdict(list)
    for f in findings:
        by_file[f["file"]].append(f)
    for fname in sorted(by_file.keys()):
        out.append(f"## `{fname}` ({len(by_file[fname])} 건)")
        out.append("")
        for f in by_file[fname]:
            out.append(f"### `{f['doi']}` (line {f['line']})")
            out.append(f"- 본문: {f['body']}")
            out.append("- 불일치 항목:")
            for iss in f["issues"]:
                out.append(f"  - {iss}")
            out.append("")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report written: {REPORT}")
print(f"  Total flagged: {len(findings)}")
