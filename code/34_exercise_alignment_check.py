"""34_exercise_alignment_check.py - 연습문제·솔루션 vs 본문 정합성 점검.

각 챕터 (ch01~ch14)에 대해:
1. exercises/chXX.md 의 이론 문항 (A. 이론 문제 섹션) 추출
2. solutions/chXX.md 의 해당 솔루션 (A. 이론 답 섹션) 추출
3. 본 텍스트 (manuscript_v2/XX_chXX_*.md) 에서 솔루션의 *핵심 키워드* 가 등장하는지 검색
4. 일치 여부 보고

기준:
- 솔루션이 본문에서 *찾을 수 있는* 답이어야 함
- 솔루션의 핵심 용어 (수식, 정의어, 모형명, 검정명 등) 가 본문에 *반드시* 등장해야 함

출력: code/exercise_alignment_report.md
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
EX = Path(r"D:/Research/TSF/exercises")
SOL = Path(r"D:/Research/TSF/solutions")
REPORT = Path(r"D:/Research/TSF/code/exercise_alignment_report.md")

# 챕터별 본문 파일 매핑
chapter_files = {}
for fp in M2.glob("*.md"):
    m = re.match(r"^(\d{2})_ch(\d{2})_", fp.name)
    if m:
        chapter_files[int(m.group(2))] = fp

# 솔루션의 핵심 키워드 추출 함수
def extract_keywords(solution_text):
    """솔루션 텍스트에서 본문에서 찾아야 할 *핵심 용어* 추출."""
    # 우선순위: 영문 모형명/검정명, 한국어 용어, 수식 변수
    keywords = set()

    # 영문 모형명 (대문자 시작 + 약자)
    for m in re.finditer(r"\b([A-Z][A-Za-z]+(?:-?[A-Z][a-z]*)+)\b", solution_text):
        token = m.group(1)
        if len(token) >= 3 and token not in (
            "MAPE", "RMSE", "MAE", "OWA", "AIC", "BIC",  # 검증·평가는 공통이라 제외
            "Python", "Colab", "GitHub",
            "AND", "OR", "NOT", "IF"
        ):
            keywords.add(token)

    # 약자 (예: MAPE, ARIMA, SARIMA, LSTM 등)
    for m in re.finditer(r"\b([A-Z]{3,})\b", solution_text):
        kw = m.group(1)
        if kw not in ("PEFC", "MUST", "EACH", "ONLY"):
            keywords.add(kw)

    # 인용 (Author, Year)
    for m in re.finditer(r"([A-Z][a-zA-Z]+(?:\s+(?:&|and|et\s+al\.|,)\s*[A-Z][a-zA-Z]*)*)\s*\((\d{4})\)", solution_text):
        keywords.add(f"{m.group(1)} ({m.group(2)})")

    # 한국어 *전문 용어 (별표 표시된)*
    for m in re.finditer(r"\*([가-힣]{2,10})\*", solution_text):
        kw = m.group(1)
        # 일반 단어 제외
        if kw not in ("문제", "답", "결과", "비교", "분석", "추정", "결정", "이용"):
            keywords.add(kw)

    return keywords

# 이론 문항 + 솔루션 추출
def extract_theory(ex_text, sol_text, chapter_num):
    """이론 문제와 솔루션을 추출. 각각 {문제번호: 텍스트} 리턴."""
    # 이론 문제 섹션 추출
    # 패턴: "## A. 이론 문제" 부터 "## B." 까지
    ex_theory_match = re.search(r"##\s*A\.\s*이론[^\n]*\n(.*?)(?=##\s*[A-Z]|\Z)", ex_text, re.S)
    if not ex_theory_match:
        return {}, {}
    ex_theory = ex_theory_match.group(1)

    sol_theory_match = re.search(r"##\s*A\.\s*이론[^\n]*\n(.*?)(?=##\s*[A-Z]|\Z)", sol_text, re.S)
    if not sol_theory_match:
        sol_theory = ""
    else:
        sol_theory = sol_theory_match.group(1)

    # 문제 추출: **NN-K.** 또는 **NN-K** (K = 1, 2, ...)
    ex_items = {}
    for m in re.finditer(rf"\*\*{chapter_num}-(\d+)\.?\*\*\s*([^\n]*(?:\n(?!\*\*\d+-\d+).*)*)", ex_theory):
        q_num = int(m.group(1))
        q_text = m.group(2).strip()
        ex_items[q_num] = q_text

    sol_items = {}
    # 솔루션 텍스트는 종종 "**NN-K.**" + 답 (여러 줄)
    for m in re.finditer(rf"\*\*{chapter_num}-(\d+)\.?\*\*\s*((?:[^*\n]|\*[^*]|\n(?!\*\*\d+-\d+))*)", sol_theory):
        q_num = int(m.group(1))
        a_text = m.group(2).strip()
        sol_items[q_num] = a_text

    return ex_items, sol_items

# 점검 실행
findings_by_chapter = {}

for cn in sorted(chapter_files.keys()):
    ex_fp = EX / f"ch{cn:02d}.md"
    sol_fp = SOL / f"ch{cn:02d}.md"
    body_fp = chapter_files[cn]

    if not ex_fp.exists() or not sol_fp.exists():
        continue

    ex_text = ex_fp.read_text(encoding="utf-8")
    sol_text = sol_fp.read_text(encoding="utf-8")
    body_text = body_fp.read_text(encoding="utf-8")
    body_lower = body_text.lower()

    ex_items, sol_items = extract_theory(ex_text, sol_text, cn)

    chapter_findings = []
    for q_num, q_text in sorted(ex_items.items()):
        sol = sol_items.get(q_num, "")
        if not sol:
            chapter_findings.append({
                "q_num": q_num,
                "issue": "missing_solution",
                "question": q_text[:200],
                "missing_kw": [],
            })
            continue

        # 솔루션의 핵심 키워드
        kws = extract_keywords(sol)
        missing_in_body = []
        for kw in kws:
            # 한국어 비교는 정확 match
            if re.search(r"[가-힣]", kw):
                if kw not in body_text:
                    missing_in_body.append(kw)
            else:
                # 영문은 case-insensitive
                if kw.lower() not in body_lower:
                    missing_in_body.append(kw)

        if missing_in_body:
            chapter_findings.append({
                "q_num": q_num,
                "issue": "keywords_not_in_body",
                "question": q_text[:200],
                "solution": sol[:250],
                "missing_kw": sorted(missing_in_body)[:10],
            })

    findings_by_chapter[cn] = {
        "n_theory": len(ex_items),
        "n_solution": len(sol_items),
        "findings": chapter_findings,
    }

# 보고서
out = []
out.append("# 연습문제·솔루션 vs 본문 정합성 점검")
out.append("")
out.append("> 각 챕터의 *이론 문제* 와 *솔루션* 을 추출하여 *솔루션의 핵심 용어가 본문에 등장하는지* 검사.")
out.append("> 미발견 용어가 많으면 *본문에서 답을 찾을 수 없는 문제* 일 가능성.")
out.append("")
out.append("## 챕터별 요약")
out.append("")
out.append("| 챕터 | 이론 문항 | 솔루션 | 발견 이슈 |")
out.append("|---|---:|---:|---:|")
for cn in sorted(findings_by_chapter.keys()):
    info = findings_by_chapter[cn]
    out.append(f"| {cn} | {info['n_theory']} | {info['n_solution']} | {len(info['findings'])} |")
out.append("")
out.append("---")
out.append("")

# 이슈별 상세
total_issues = sum(len(v["findings"]) for v in findings_by_chapter.values())
out.append(f"## 발견 이슈 상세 (총 {total_issues})")
out.append("")
for cn in sorted(findings_by_chapter.keys()):
    info = findings_by_chapter[cn]
    if not info["findings"]:
        continue
    out.append(f"### {cn}장")
    out.append("")
    for f in info["findings"]:
        out.append(f"#### 문제 {cn}-{f['q_num']}")
        if f.get("question"):
            out.append(f"- **문제**: {f['question']}")
        if f["issue"] == "missing_solution":
            out.append(f"- ⚠️ *솔루션 누락*")
        else:
            out.append(f"- **솔루션 (일부)**: {f.get('solution', '')[:200]}")
            out.append(f"- ⚠️ *본문에 없는 키워드*: {', '.join(f['missing_kw'])}")
        out.append("")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report: {REPORT}")
print(f"Total findings: {total_issues}")
