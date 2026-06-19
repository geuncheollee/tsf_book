"""33_swap_ch13_ch14.py - 13장과 14장의 위치 교체.

작업:
- D:\\Research\\TSF\\manuscript_v2\\13_ch13_casebook.md  → 14_ch14_casebook.md
- D:\\Research\\TSF\\manuscript_v2\\14_ch14_in_practice.md → 13_ch13_in_practice.md

내부 변경:
- 새 13장 (in_practice, 옛 14장): ## 14.X → ## 13.X, 14장 참고문헌 → 13장 참고문헌, # 14장. → # 13장.
- 새 14장 (casebook, 옛 13장): # 13장. → # 14장., 13장 참고문헌 → 14장 참고문헌

다른 챕터 상호참조:
- "13장" ↔ "14장" 전체 교체 (양 방향, 임시 마커 사용)
- "14.X절" ↔ "13.X절" 도 교체 (단, 같은 챕터 내 자체 참조는 제외 = 새 챕터 내에선 이미 처리됨)

exercises/solutions/data/scripts:
- exercises/ch13.md ↔ exercises/ch14.md
- solutions/ch13.md ↔ solutions/ch14.md

TOC, README, bibliography, references_famous_cases도 갱신.
"""
import re
import sys
import shutil
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")
EX = Path(r"D:/Research/TSF/exercises")
SOL = Path(r"D:/Research/TSF/solutions")

# 1단계: 파일을 임시 이름으로
print("Step 1: 임시 이름으로 이동")
mappings = [
    (M2/"13_ch13_casebook.md",      M2/"14_ch14_casebook.md"),
    (M2/"14_ch14_in_practice.md",   M2/"13_ch13_in_practice.md"),
]
for src, dst in mappings:
    if src.exists():
        tmp = src.parent / ("TMP_" + src.name)
        shutil.move(str(src), str(tmp))
        print(f"  {src.name} → TMP_{src.name}")

# 2단계: 임시 → 최종 이름
print("\nStep 2: 임시 → 최종 이름")
for src, dst in mappings:
    tmp = src.parent / ("TMP_" + src.name)
    if tmp.exists():
        shutil.move(str(tmp), str(dst))
        print(f"  TMP_{src.name} → {dst.name}")

# 3단계: 새 13장 (in_practice) 내부의 14 → 13 변경
print("\nStep 3: 새 13장 (in_practice) 헤더·절 번호 갱신")
new_13 = M2/"13_ch13_in_practice.md"
text = new_13.read_text(encoding="utf-8")
# 챕터 헤더
text = re.sub(r"^# 14장\.", "# 13장.", text, flags=re.M)
# 절 번호 ## 14.X
text = re.sub(r"^(#+)\s+14\.", r"\1 13.", text, flags=re.M)
# 참고문헌 헤더
text = re.sub(r"^## 14장 참고문헌", "## 13장 참고문헌", text, flags=re.M)
# 핵심 정리, 챕터 마무리 등
text = re.sub(r"^## 14장 ", "## 13장 ", text, flags=re.M)
# 자체 참조 (책 본문에서 "14장에서 다룬" 등 이 챕터 내부 참조)
# 14장 내부에서 "본 책 14장" 또는 "14장의" 같은 자체 참조도 변경
text = re.sub(r"\b14장(에서|의|을|를|이|가|과|와|도|은|는)", r"13장\1", text)
text = re.sub(r"본 책\s*14장", "본 책 13장", text)
text = re.sub(r"\b14\.(\d+)절", r"13.\1절", text)
# 14장 비즈니스 인사이트 박스
text = re.sub(r"💡\s*14장", "💡 13장", text)
new_13.write_text(text, encoding="utf-8")
print("  완료")

# 4단계: 새 14장 (casebook) 내부의 13 → 14 변경
print("\nStep 4: 새 14장 (casebook) 헤더 갱신")
new_14 = M2/"14_ch14_casebook.md"
text = new_14.read_text(encoding="utf-8")
text = re.sub(r"^# 13장\.", "# 14장.", text, flags=re.M)
text = re.sub(r"^## 13장 참고문헌", "## 14장 참고문헌", text, flags=re.M)
text = re.sub(r"^## 13장 ", "## 14장 ", text, flags=re.M)
text = re.sub(r"💡\s*13장", "💡 14장", text)
# 케이스북 절은 1A, 1B 형식이라 ## 13.X 형식 절은 거의 없음.
# 그러나 혹시 있다면 변경
text = re.sub(r"^(#+)\s+13\.", r"\1 14.", text, flags=re.M)
# 자체 참조도 13 → 14
text = re.sub(r"\b13장(에서|의|을|를|이|가|과|와|도|은|는)", r"14장\1", text)
text = re.sub(r"본 책\s*13장", "본 책 14장", text)
text = re.sub(r"\b13\.(\d+)절", r"14.\1절", text)
new_14.write_text(text, encoding="utf-8")
print("  완료")

# 5단계: 다른 챕터·부록·toc·readme·bibliography에서 13/14 상호 교체
# 임시 마커 사용 (순환 참조 방지)
print("\nStep 5: 다른 파일들의 상호참조 교체")
other_files = []
for fp in M2.glob("*.md"):
    if fp.name in ("13_ch13_in_practice.md", "14_ch14_casebook.md"):
        continue
    other_files.append(fp)

cross_refs = [
    # 임시 마커로 먼저 변환
    (r"\b14장(?=[에을는의가과와이도]|\s)", "<<NEW13_CHAP>>"),
    (r"\b13장(?=[에을는의가과와이도]|\s)", "<<NEW14_CHAP>>"),
    (r"\b14\.(\d+)절", r"<<NEW13_SEC.\1>>"),
    (r"\b13\.(\d+)절", r"<<NEW14_SEC.\1>>"),
    # bibliography 마커: [N장 NNN]
    (r"— 14장(?=[\],\s])", "— <<NEW13_BIB>>"),
    (r"— 13장(?=[\],\s])", "— <<NEW14_BIB>>"),
    (r"— 14장 1C", "— <<NEW13_BIB>> 1C"),
    (r"— 13장 1C", "— <<NEW14_BIB>> 1C"),
]
# 임시 마커를 최종 값으로
final_refs = [
    ("<<NEW13_CHAP>>", "13장"),
    ("<<NEW14_CHAP>>", "14장"),
    (re.compile(r"<<NEW13_SEC\.(\d+)>>"), r"13.\1절"),
    (re.compile(r"<<NEW14_SEC\.(\d+)>>"), r"14.\1절"),
    ("<<NEW13_BIB>>", "13장"),
    ("<<NEW14_BIB>>", "14장"),
]

for fp in other_files:
    text = fp.read_text(encoding="utf-8")
    orig = text
    # 임시 마커
    for pat, repl in cross_refs:
        if isinstance(pat, str):
            text = re.sub(pat, repl, text)
        else:
            text = pat.sub(repl, text)
    # 최종
    for final in final_refs:
        if isinstance(final[0], str):
            text = text.replace(final[0], final[1])
        else:
            text = final[0].sub(final[1], text)
    if text != orig:
        fp.write_text(text, encoding="utf-8")
        print(f"  {fp.name}: 갱신")

# 6단계: exercises 13 ↔ 14
print("\nStep 6: exercises/ch13.md ↔ ch14.md")
ex13 = EX/"ch13.md"
ex14 = EX/"ch14.md"
if ex13.exists() and ex14.exists():
    tmp13 = EX/"TMP_ch13.md"
    tmp14 = EX/"TMP_ch14.md"
    shutil.move(str(ex13), str(tmp13))
    shutil.move(str(ex14), str(tmp14))
    shutil.move(str(tmp14), str(ex13))
    shutil.move(str(tmp13), str(ex14))
    print(f"  exercises 교체 완료")
    # 내부 헤더 갱신
    for fp, new_n, old_n in ((ex13, 13, 14), (ex14, 14, 13)):
        t = fp.read_text(encoding="utf-8")
        t = re.sub(rf"^# {old_n}장 ", f"# {new_n}장 ", t, flags=re.M)
        t = re.sub(rf"\*\*{old_n}-(\d+)", rf"**{new_n}-\1", t)
        fp.write_text(t, encoding="utf-8")

# 7단계: solutions 13 ↔ 14
print("\nStep 7: solutions/ch13.md ↔ ch14.md")
s13 = SOL/"ch13.md"
s14 = SOL/"ch14.md"
if s13.exists() and s14.exists():
    tmp13 = SOL/"TMP_ch13.md"
    tmp14 = SOL/"TMP_ch14.md"
    shutil.move(str(s13), str(tmp13))
    shutil.move(str(s14), str(tmp14))
    shutil.move(str(tmp14), str(s13))
    shutil.move(str(tmp13), str(s14))
    print(f"  solutions 교체 완료")
    for fp, new_n, old_n in ((s13, 13, 14), (s14, 14, 13)):
        t = fp.read_text(encoding="utf-8")
        t = re.sub(rf"^# {old_n}장 ", f"# {new_n}장 ", t, flags=re.M)
        t = re.sub(rf"\*\*{old_n}-(\d+)", rf"**{new_n}-\1", t)
        # 코드 주석의 번호도 (예: # ── 14-5)
        t = re.sub(rf"(# ── ){old_n}-(\d+)", rf"\g<1>{new_n}-\2", t)
        fp.write_text(t, encoding="utf-8")

print("\nDONE.")
