"""32_case_balance_audit.py - 본문에서 *저자 사례* vs *유명 사례* 균형 점검.

각 챕터에서:
- 저자 인용 (Lee, Hong & Lee, Lee & Han 등) 횟수
- 유명 사례 (Walmart, Amazon, Coupang, Netflix, Starbucks, Box-Jenkins 등) 횟수
- 저자 사례가 *본문에 깊이 들어간 절(section)* 식별

출력: code/case_balance_report.md
"""
import re
import sys
from pathlib import Path
from collections import defaultdict, Counter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")
REPORT = Path(r"D:/Research/TSF/code/case_balance_report.md")

# 저자 인용 패턴
author_patterns = [
    r"\bLee,?\s+G\.?-?C\.?",
    r"\bLee\s+\(20\d{2}",
    r"\bHong\s*&\s*Lee",
    r"\bLee\s*&\s*Han",
    r"\bLee\s*,?\s*Lee,?\s*&\s*Koo",
    r"\bLee\s*&\s*Bang",
    r"\bHan\s*&\s*Lee",
]
author_re = re.compile("|".join(author_patterns), re.IGNORECASE)

# 유명 사례 키워드 (정성적)
famous_keywords = {
    "Walmart": ["Walmart", "월마트", "M5 대회", "Makridakis et al. (2022)", "Pop-Tarts", "팝타르트"],
    "Amazon": ["Amazon", "아마존", "DeepAR", "AWS Forecast", "Salinas", "Spiegel"],
    "Coupang": ["Coupang", "쿠팡", "로켓배송", "Form F-1", "Form 20-F"],
    "Netflix": ["Netflix"],
    "Starbucks": ["Starbucks", "스타벅스"],
    "Google": ["Google", "구글", "TimesFM", "Das, A.", "BSTS"],
    "Meta/Facebook": ["Meta", "메타", "Facebook", "Prophet", "Taylor & Letham"],
    "Uber": ["Uber", "우버", "Smyl", "ES-RNN"],
    "Salesforce": ["Salesforce", "Moirai", "Woo et al"],
    "Box-Jenkins": ["Box & Jenkins", "Box, Jenkins"],
    "ERCOT/FERC": ["ERCOT", "FERC", "NERC", "Busby"],
    "M4/M3": ["M4", "M3-Competition", "Makridakis & Hibon"],
    "Walmart M5": ["M5 우승", "M5 accuracy"],
    "Kaggle": ["Kaggle", "Bojer", "Meldgaard"],
    "GEFCom": ["GEFCom", "Hong, T.,"],
    "National Grid": ["National Grid", "Taylor (2010)"],
    "Hyndman 학파": ["Hyndman", "FFORMA", "Montero-Manso"],
    "Spotify/Airbnb 등": ["Spotify", "Airbnb", "Twitter"],
    "Zara": ["Zara", "Caro & Gallien"],
    "Tesla": ["Tesla", "테슬라"],
    "Samsung": ["Samsung", "삼성"],
    "Disney": ["Disney"],
    "Bass 모형": ["Bass, F. M.", "Bass (1969)"],
    "Bullwhip": ["Bullwhip", "Lee, Padmanabhan"],
}

# 본문 챕터
chapter_files = sorted(
    p for p in M2.glob("*.md")
    if re.match(r"^\d{2}_ch\d{2}_", p.name)
)

ref_section_pat = re.compile(r"^##\s+\d+장\s+참고문헌|^## 참고문헌", re.M)

results = []  # (file, chapter, section, author_count, famous_count, ...)

for fp in chapter_files:
    cn = int(re.match(r"^\d{2}_ch(\d{2})_", fp.name).group(1))
    text = fp.read_text(encoding="utf-8")
    m = ref_section_pat.search(text)
    body = text[: m.start()] if m else text

    # 단락별
    paragraphs = re.split(r"\n\n+", body)

    author_count = 0
    famous_count_by_keyword = Counter()
    author_locations = []  # (절 번호, 컨텍스트)

    current_section = "?"
    for para in paragraphs:
        # 절 헤더 감지
        sec_m = re.search(rf"^#+\s+({cn}(?:\.\d+)*)\s+", para)
        if sec_m:
            current_section = sec_m.group(1)
        # 저자 인용
        for m in author_re.finditer(para):
            # 참고문헌 양식 줄 (- Lee...) 제외
            ln_pos = para.rfind("\n", 0, m.start()) + 1
            line = para[ln_pos:para.find("\n", m.start())].lstrip() if "\n" in para[m.start():] else para[ln_pos:].lstrip()
            if line.startswith("-"):
                continue
            author_count += 1
            ctx = para[max(0, m.start()-50):m.end()+50].replace("\n", " ")
            author_locations.append((current_section, ctx[:200]))
        # 유명 사례 키워드
        for label, kws in famous_keywords.items():
            for kw in kws:
                cnt = para.lower().count(kw.lower())
                famous_count_by_keyword[label] += cnt

    famous_total = sum(famous_count_by_keyword.values())

    results.append({
        "file": fp.name,
        "chapter": cn,
        "author_count": author_count,
        "famous_count": famous_total,
        "famous_breakdown": dict(famous_count_by_keyword),
        "author_locations": author_locations[:20],  # 상위 20
        "ratio": author_count / max(famous_total + author_count, 1),
    })

# 보고서
out = []
out.append("# 본문 *저자 사례* vs *유명 사례* 균형 점검")
out.append("")
out.append("> 본문 14개 챕터에서 *저자 자신 (Lee/Hong&Lee/Lee&Han 등) 인용 횟수* 와 *유명 사례 키워드 등장 횟수* 비교.")
out.append("> *저자 비율 = 저자 / (저자 + 유명)* 가 *높은* 챕터가 *유명 사례 보강이 필요* 한 후보입니다.")
out.append("")
out.append("## 챕터별 요약")
out.append("")
out.append("| 챕터 | 저자 인용 | 유명 사례 | 저자 비율 | 보강 우선순위 |")
out.append("|---|---:|---:|---:|:-:|")
for r in results:
    pri = "🔴" if r["ratio"] > 0.6 else ("🟡" if r["ratio"] > 0.3 else "🟢")
    out.append(
        f"| {r['chapter']} | {r['author_count']} | {r['famous_count']} | "
        f"{r['ratio']*100:.0f}% | {pri} |"
    )
out.append("")
out.append("- 🟢 안전: 저자 비율 ≤ 30% (유명 사례 위주)")
out.append("- 🟡 검토: 30% < 비율 ≤ 60%")
out.append("- 🔴 보강 필요: 60% 초과 (저자 사례 과의존)")
out.append("")
out.append("---")
out.append("")
out.append("## 챕터별 *저자 사례 본문 위치*")
out.append("")
for r in results:
    if r["author_count"] == 0:
        continue
    out.append(f"### {r['chapter']}장 — 저자 인용 {r['author_count']}회")
    if r["author_locations"]:
        out.append("")
        out.append("주요 위치:")
        for sec, ctx in r["author_locations"][:8]:
            out.append(f"- 절 *{sec}* — \"…{ctx.strip()[:180]}…\"")
        out.append("")
    if r["famous_breakdown"]:
        sorted_famous = sorted(r["famous_breakdown"].items(), key=lambda x: -x[1])
        top_famous = [f"{k} ({v})" for k, v in sorted_famous if v > 0][:8]
        out.append(f"등장 유명 사례 키워드: {', '.join(top_famous)}")
        out.append("")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report: {REPORT}")
print(f"Top 3 author-heavy chapters:")
for r in sorted(results, key=lambda x: -x["ratio"])[:3]:
    print(f"  ch{r['chapter']}: 저자 {r['author_count']} / 유명 {r['famous_count']} ({r['ratio']*100:.0f}%)")
