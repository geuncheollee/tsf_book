"""24_check_citation_language.py - 본문 간접 인용의 언어 패턴 검사.

학술 책에서 *peer-reviewed* 출처를 인용할 때:
- 안전 (간접 인용) 표현: "보고했다", "분석했다", "정리했다", "제안했다", "발표했다", "결론지었다",
                        "관찰됨", "보였다", "제시했다", "지적했다", "강조했다"
- 위험 (단정적) 표현:    "능가했다", "우월하다", "최고이다", "결정적이다", "압도적", "확실히 이긴다",
                        "명백히 우수", "절대 우위"

위험 표현이 *원 논문이 그렇게 강하게 결론짓지 않은* 경우 *과장 인용* 으로 간주된다.
본 스크립트는 본문 인용 주변 ±200자에서 위험 표현이 나오는 경우를 모두 추출한다.

출력: code/language_audit.md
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
REPORT = Path(r"D:/Research/TSF/code/language_audit.md")

body_chapters = sorted(p for p in M2.glob("*.md")
                       if p.name[0:2].isdigit() and "ch" in p.name)

cite_pat = re.compile(
    r"\b([A-Z][a-zA-Z\-]+(?:\s+(?:&|and|et\s+al\.|,)\s*[A-Z][a-zA-Z\-]*)*)\s*\((\d{4}[a-z]?)\)"
)

# 위험 표현 — 인용된 주장을 *단정적으로* 주장하는 패턴
risky_terms = {
    "능가": "단정적 우위 주장 — 보수: '경쟁력 있는 성능'",
    "압도": "강한 우위 단정 — 보수: '우수한 결과 보고'",
    "절대": "절대화 — 제거 권장",
    "최고": "최상위 단정 — 보수: '상위권' 또는 '강력한 후보'",
    "확실히": "단정 — 보수: '보고됨'",
    "명백히": "단정 — 보수: '관찰됨'",
    "결정적": "강한 단정 — 사용 시 *우리 데이터 한정* 명시",
    "이긴다": "구어 단정 — 보수: '능가하는 결과 보고'",
    "이깁니다": "구어 단정 — 보수: '우수한 결과 보고'",
    "이겼": "구어 단정 — 보수: '우수한 결과 보고'",
    "우월하다": "단정 — 보수: '우수한 성능 보고'",
    "최강": "단정 — 보수: '강력한 옵션 중 하나'",
}

ref_section_pat = re.compile(r"^##\s+\d+장\s+참고문헌|^## 참고문헌", re.M)

findings = []  # [(file, line, citation, term, reason, context)]

for fp in body_chapters:
    text = fp.read_text(encoding="utf-8")
    m = ref_section_pat.search(text)
    body_only = text[: m.start()] if m else text

    # 단락 단위 (인용과 단정 표현이 한 단락 안에 있어야 인과 추정)
    paragraphs = re.split(r"\n\n+", body_only)
    for para_idx, para in enumerate(paragraphs):
        cites = list(cite_pat.finditer(para))
        if not cites:
            continue
        # 단정 표현 발견
        for term, reason in risky_terms.items():
            for tm in re.finditer(re.escape(term), para):
                pos = tm.start()
                # 가장 가까운 인용 (±300자)
                nearest = min(cites, key=lambda c: abs(c.start() - pos))
                if abs(nearest.start() - pos) <= 300:
                    citation = f"{nearest.group(1)} ({nearest.group(2)})"
                    snippet_start = max(0, pos - 100)
                    snippet_end = min(len(para), pos + 100)
                    snippet = para[snippet_start:snippet_end].replace("\n", " ")
                    findings.append({
                        "file": fp.name,
                        "para": para_idx,
                        "citation": citation,
                        "term": term,
                        "reason": reason,
                        "snippet": snippet,
                    })

# 중복 제거 (같은 인용·단어·스니펫)
seen = set()
unique = []
for f in findings:
    key = (f["file"], f["citation"], f["term"], f["snippet"][:80])
    if key not in seen:
        seen.add(key)
        unique.append(f)

# 보고서
out = []
out.append("# 본문 *간접 인용 언어* 표준화 점검")
out.append("")
out.append("> 본문 인용 주변 ±300자 내에서 *단정적/구어적 표현* 이 사용된 경우를 추출했습니다.")
out.append("> 학술 출판 시 *보수적 간접 인용* 으로 전환을 권장합니다.")
out.append("")
out.append(f"- 점검된 본문 챕터: {len(body_chapters)}")
out.append(f"- 단정 표현 발견 인용·표현 쌍: **{len(unique)}**")
out.append("")
out.append("## 단정 표현 종류 (수정 가이드)")
out.append("")
for t, r in risky_terms.items():
    out.append(f"- *{t}* — {r}")
out.append("")
out.append("---")
out.append("")

if not unique:
    out.append("*점검 결과 단정 표현이 인용 주변에 발견되지 않았습니다.* ✅")
else:
    by_file = defaultdict(list)
    for f in unique:
        by_file[f["file"]].append(f)
    for fname in sorted(by_file.keys()):
        out.append(f"## `{fname}` ({len(by_file[fname])} 건)")
        out.append("")
        for f in by_file[fname]:
            out.append(f"- **{f['citation']}** — *{f['term']}* (단락 {f['para']})")
            out.append(f"  > … {f['snippet'].strip()} …")
            out.append(f"  > 가이드: {f['reason']}")
            out.append("")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report written: {REPORT}")
print(f"  Total flagged citations: {len(unique)}")
