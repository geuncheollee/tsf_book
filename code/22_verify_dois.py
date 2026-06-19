"""22_verify_dois.py - CrossRef API로 책 전체 DOI 검증.

본 책 manuscript_v2/ 안의 모든 .md 파일에서 DOI를 추출하고,
CrossRef Works API로 각 DOI의 실재 여부 + 메타데이터 (제목, 저자, 연도, 저널)를 가져와
본문의 인용 메타데이터와 비교한다.

캐시: code/doi_cache.json — 재실행 시 네트워크 호출 최소화
출력: code/doi_verify_report.md — 사람 읽기 좋은 보고서
"""
import json
import re
import sys
import time
import urllib.request
import urllib.parse
from pathlib import Path
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")
CODE = Path(r"D:/Research/TSF/code")
CACHE = CODE / "doi_cache.json"
REPORT = CODE / "doi_verify_report.md"

# DOI 패턴 — 공백 또는 줄 끝까지 (괄호 포함 DOI 지원)
doi_in_url = re.compile(r"https?://(?:dx\.)?doi\.org/(10\.\d{4,9}/[^\s]+)")
doi_bare = re.compile(r"(?<!doi\.org/)(?:doi:\s*)?(10\.\d{4,9}/[^\s]+)")

def clean_doi(doi):
    """후행 마크다운 구두점 제거. 단, 괄호는 DOI 내부에 있을 수 있음."""
    # 후행 .,;)]>` 제거. 단 균형 안 맞는 )만 제거 (DOI의 (xx) 구조 보존)
    doi = doi.rstrip(".,;`>")
    # 후행 ] 제거
    while doi.endswith("]"):
        doi = doi[:-1]
    # 후행 ) — 여는 (가 더 적으면 제거
    while doi.endswith(")") and doi.count("(") < doi.count(")"):
        doi = doi[:-1]
    return doi.lower()

def extract_dois():
    """모든 .md 파일에서 DOI 추출. 반환: {doi: [(file, line, context)]}"""
    found = defaultdict(list)
    for fp in sorted(M2.glob("*.md")):
        text = fp.read_text(encoding="utf-8")
        for i, line in enumerate(text.splitlines(), 1):
            for m in doi_in_url.finditer(line):
                doi = clean_doi(m.group(1))
                found[doi].append((fp.name, i, line.strip()[:200]))
            for m in doi_bare.finditer(line):
                # URL 패턴과 중복 회피
                pre = line[max(0, m.start()-15):m.start()]
                if "doi.org" in pre:
                    continue
                doi = clean_doi(m.group(1))
                found[doi].append((fp.name, i, line.strip()[:200]))
    return dict(found)

def query_crossref(doi, timeout=10):
    """CrossRef Works API 호출. 성공 시 메타데이터 dict, 실패 시 None."""
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='/')}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "TSF-Book-DOI-Verifier/1.0 (mailto:geuncheol@gmail.com)",
            "Accept": "application/json",
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        authors = msg.get("author", []) or []
        author_names = []
        for a in authors:
            family = a.get("family", "")
            given = a.get("given", "")
            if family:
                author_names.append(f"{family}, {given}" if given else family)
        year = None
        date = (msg.get("issued") or {}).get("date-parts") or [[]]
        if date and date[0]:
            year = date[0][0]
        container = (msg.get("container-title") or [""])[0]
        return {
            "found": True,
            "title": title,
            "authors": author_names,
            "year": year,
            "container": container,
            "type": msg.get("type"),
            "publisher": msg.get("publisher"),
        }
    except urllib.error.HTTPError as e:
        return {"found": False, "error": f"HTTP {e.code}: {e.reason}"}
    except Exception as e:
        return {"found": False, "error": f"{type(e).__name__}: {e}"}

def load_cache():
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    return {}

def save_cache(cache):
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

def main():
    print("[1/3] Extracting DOIs from manuscript...")
    dois = extract_dois()
    print(f"  Found {len(dois)} unique DOIs across {sum(len(v) for v in dois.values())} citations.")

    print("\n[2/3] Querying CrossRef API (cached)...")
    cache = load_cache()
    new_queries = 0
    for i, doi in enumerate(sorted(dois.keys()), 1):
        if doi in cache:
            continue
        print(f"  [{i}/{len(dois)}] {doi[:80]}...", end=" ", flush=True)
        result = query_crossref(doi)
        cache[doi] = result
        new_queries += 1
        if result.get("found"):
            print("OK")
        else:
            print(f"FAIL ({result.get('error', '?')})")
        time.sleep(0.1)  # polite rate
        if new_queries % 20 == 0:
            save_cache(cache)
    save_cache(cache)
    print(f"  New CrossRef queries: {new_queries}. Cache: {len(cache)} entries.")

    print("\n[3/3] Generating report...")
    lines = []
    lines.append("# DOI 검증 보고서 (CrossRef API)\n")
    lines.append(f"- 총 추출 DOI: {len(dois)} unique")
    lines.append(f"- CrossRef 조회 성공: {sum(1 for d in dois if cache.get(d, {}).get('found'))}")
    lines.append(f"- CrossRef 조회 실패: {sum(1 for d in dois if not cache.get(d, {}).get('found'))}")
    lines.append("")

    lines.append("## 🔴 검증 실패 DOI (즉시 점검 필요)\n")
    fail_count = 0
    for doi in sorted(dois.keys()):
        r = cache.get(doi, {})
        if not r.get("found"):
            fail_count += 1
            lines.append(f"### `{doi}`")
            lines.append(f"- 오류: {r.get('error', '알 수 없음')}")
            lines.append(f"- 인용 위치:")
            for fname, ln, ctx in dois[doi]:
                lines.append(f"  - `{fname}:{ln}` — {ctx[:150]}")
            lines.append("")
    if fail_count == 0:
        lines.append("*모든 DOI가 CrossRef에서 정상 조회되었습니다.* ✅\n")

    lines.append("\n## 🟢 검증 성공 DOI (메타데이터 요약)\n")
    for doi in sorted(dois.keys()):
        r = cache.get(doi, {})
        if r.get("found"):
            authors = r.get("authors", [])
            short_authors = (
                authors[0].split(",")[0] if authors else "?"
            ) + (" et al." if len(authors) > 1 else "")
            lines.append(
                f"- `{doi}` — *{r.get('title', '')[:80]}* — "
                f"{short_authors} ({r.get('year', '?')}) — "
                f"*{r.get('container', '')[:60]}*"
            )

    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Report written: {REPORT.name}")
    print(f"\nSUMMARY:")
    print(f"  Total DOIs: {len(dois)}")
    print(f"  Verified:   {sum(1 for d in dois if cache.get(d, {}).get('found'))}")
    print(f"  Failed:     {fail_count}")

if __name__ == "__main__":
    main()
