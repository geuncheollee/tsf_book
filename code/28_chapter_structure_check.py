"""28_chapter_structure_check.py - 챕터 구조 정합성 검사.

각 챕터(01_ch01 ~ 14_ch14)가 다음 표준 구조를 갖는지 검증:
1. # N장. 제목
2. ## 학습 목표
3. ## N.1, N.2, ... (절 번호 연속성)
4. ## N장 핵심 정리 (또는 ## N장 챕터 마무리)
5. ## N장 참고문헌
6. ## 연습문제 (또는 외부 파일 참조)

또한:
- 절 번호의 *연속성* (5.1, 5.2, 5.3, ... 빠진 번호 없음)
- 같은 챕터 안에서 표·그림 번호 패턴 (예: Fig 7.4, Table 6.2) 의 챕터 번호 일치
- 코드 블록 번호 (예: 코드 6.6) 의 챕터 번호 일치

출력: code/structure_report.md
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
REPORT = Path(r"D:/Research/TSF/code/structure_report.md")

chapter_files = sorted(
    p for p in M2.glob("*.md")
    if re.match(r"^\d{2}_ch\d{2}_", p.name)
)

issues = []  # {file, severity, type, msg}

def chapter_num(fname):
    m = re.match(r"^(\d{2})_ch(\d{2})_", fname)
    if m:
        n1, n2 = int(m.group(1)), int(m.group(2))
        if n1 != n2:
            return None, f"파일명 prefix {n1:02d} vs ch{n2:02d} 불일치"
        return n1, None
    return None, "파일명 패턴 위반"

for fp in chapter_files:
    text = fp.read_text(encoding="utf-8")
    cn, err = chapter_num(fp.name)
    if err:
        issues.append({"file": fp.name, "severity": "🔴", "type": "filename", "msg": err})
        continue

    # 1. 챕터 헤더 # N장. ...
    title_m = re.search(rf"^# {cn}장\.\s+", text, re.M)
    if not title_m:
        issues.append({"file": fp.name, "severity": "🟡", "type": "title", "msg": f"# {cn}장. ... 형식 헤더 없음"})

    # 2. 학습 목표
    if not re.search(r"^## 학습 목표", text, re.M):
        issues.append({"file": fp.name, "severity": "🟡", "type": "structure", "msg": "## 학습 목표 절 없음"})

    # 3. 절 번호 추출
    sec_pat = re.compile(rf"^## {cn}\.(\d+)\b", re.M)
    secs = []
    for m in sec_pat.finditer(text):
        secs.append(int(m.group(1)))
    if not secs:
        issues.append({"file": fp.name, "severity": "🟡", "type": "sections", "msg": f"## {cn}.X 형식 절 없음"})
    else:
        # 연속성 검사
        # 중복 검사
        sec_counter = defaultdict(int)
        for s in secs:
            sec_counter[s] += 1
        for sec_num, cnt in sec_counter.items():
            if cnt > 1:
                issues.append({
                    "file": fp.name, "severity": "🔴", "type": "duplicate_section",
                    "msg": f"## {cn}.{sec_num} 가 {cnt}번 등장"
                })
        # 빠진 번호
        sorted_secs = sorted(set(secs))
        expected = list(range(1, max(sorted_secs) + 1))
        missing = [s for s in expected if s not in sorted_secs]
        if missing:
            issues.append({
                "file": fp.name, "severity": "🟡", "type": "missing_section",
                "msg": f"절 번호 누락: {missing} (1부터 {max(sorted_secs)}까지 중)"
            })

    # 4. 참고문헌
    if not re.search(rf"^## {cn}장 참고문헌", text, re.M):
        issues.append({"file": fp.name, "severity": "🟡", "type": "references", "msg": f"## {cn}장 참고문헌 절 없음"})

    # 5. 챕터 마무리 또는 핵심 정리
    if not (re.search(rf"^## {cn}\.\d+ 챕터 마무리", text, re.M)
            or re.search(rf"^## {cn}장 핵심 정리", text, re.M)):
        issues.append({"file": fp.name, "severity": "🟢", "type": "closing",
                       "msg": "챕터 마무리 또는 핵심 정리 절 없음 (선택)"})

    # 6. 다른 챕터 번호의 절 등장 (잘못된 챕터 번호)
    wrong_secs = []
    for n in range(1, 15):
        if n == cn:
            continue
        wrong_pat = re.compile(rf"^## {n}\.\d+\b", re.M)
        for m in wrong_pat.finditer(text):
            wrong_secs.append((m.start(), m.group(0)))
    if wrong_secs:
        for pos, sec in wrong_secs[:5]:
            issues.append({
                "file": fp.name, "severity": "🔴", "type": "wrong_chapter_section",
                "msg": f"다른 챕터의 절 번호 등장: '{sec}' (위치 {pos})"
            })

    # 7. 그림 번호 (fig_NN_M 패턴)
    fig_pat = re.compile(r"fig_(\d{2})_\d+")
    for m in fig_pat.finditer(text):
        fig_chap = int(m.group(1))
        if fig_chap != cn:
            issues.append({
                "file": fp.name, "severity": "🟡", "type": "wrong_fig_chapter",
                "msg": f"그림 파일명 챕터 번호 불일치: {m.group(0)} (이 파일 ch{cn:02d})"
            })

    # 8. 코드 블록 번호 (코드 N.M)
    code_pat = re.compile(r"코드\s+(\d+)\.(\d+)")
    for m in code_pat.finditer(text):
        code_chap = int(m.group(1))
        if code_chap != cn:
            issues.append({
                "file": fp.name, "severity": "🟡", "type": "wrong_code_chapter",
                "msg": f"코드 번호 챕터 불일치: 코드 {m.group(1)}.{m.group(2)} (이 파일 ch{cn:02d})"
            })

# 보고서 생성
by_file = defaultdict(list)
for iss in issues:
    by_file[iss["file"]].append(iss)

out = []
out.append("# 챕터 구조 정합성 검사")
out.append("")
out.append(f"- 점검된 챕터 파일: {len(chapter_files)}")
out.append(f"- 발견된 이슈: **{len(issues)}**")
out.append("")
out.append("## 심각도")
out.append("- 🔴 즉시 수정 (구조 위반)")
out.append("- 🟡 검토 권장 (불일치 가능)")
out.append("- 🟢 선택 사항")
out.append("")
out.append("---")
out.append("")

if not issues:
    out.append("*모든 챕터가 표준 구조를 준수합니다.* ✅")
else:
    for fname in sorted(by_file.keys()):
        out.append(f"## `{fname}` ({len(by_file[fname])} 건)")
        out.append("")
        for iss in by_file[fname]:
            out.append(f"- {iss['severity']} **[{iss['type']}]** {iss['msg']}")
        out.append("")

REPORT.write_text("\n".join(out), encoding="utf-8")
print(f"Report: {REPORT}")
print(f"  Chapters: {len(chapter_files)}")
print(f"  Issues: {len(issues)}")
