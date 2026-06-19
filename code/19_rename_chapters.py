"""19_rename_chapters.py - Prophet을 8장으로 이동하는 파일/번호/참조 재배치."""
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

# 매핑: (old name, new name, old ch num, new ch num)
moves = [
    ("11_ch11_prophet.md", "08_ch08_prophet.md", 11, 8),
    ("08_ch08_feature_engineering.md", "09_ch09_feature_engineering.md", 8, 9),
    ("09_ch09_tree_models.md", "10_ch10_tree_models.md", 9, 10),
    ("10_ch10_neural_nets.md", "11_ch11_neural_nets.md", 10, 11),
]

# 1단계: 임시 이름으로 이동
print("Step 1: move to temporary names")
for old, new, _, _ in moves:
    src = M2/old
    tmp = M2/("TMP_" + old)
    if src.exists():
        shutil.move(str(src), str(tmp))
        print(f"  {old} -> TMP_{old}")

# 2단계: 임시 → 새 이름
print("Step 2: move from temp to new names")
for old, new, _, _ in moves:
    tmp = M2/("TMP_" + old)
    dst = M2/new
    if tmp.exists():
        shutil.move(str(tmp), str(dst))
        print(f"  TMP_{old} -> {new}")

# 3단계: 각 파일의 헤더와 절 번호 갱신
print("\nStep 3: update headers and section numbers")
for old, new, old_ch, new_ch in moves:
    fp = M2/new
    if not fp.exists():
        continue
    text = fp.read_text(encoding="utf-8")
    # 챕터 헤더 갱신: "# 11장." -> "# 8장."
    text = re.sub(rf"^# {old_ch}장\.", f"# {new_ch}장.", text, flags=re.M)
    # 절 번호 갱신: ## 11.X.Y -> ## 8.X.Y
    text = re.sub(rf"^## {old_ch}\.", f"## {new_ch}.", text, flags=re.M)
    text = re.sub(rf"^### {old_ch}\.", f"### {new_ch}.", text, flags=re.M)
    text = re.sub(rf"^#### {old_ch}\.", f"#### {new_ch}.", text, flags=re.M)
    # 절 안의 자기 참조 갱신: "## N장 참고문헌" -> "## new_ch장 참고문헌"
    text = re.sub(rf"## {old_ch}장 참고문헌", f"## {new_ch}장 참고문헌", text)
    text = re.sub(rf"## {old_ch}장 핵심 정리", f"## {new_ch}장 핵심 정리", text)
    text = re.sub(rf"💡 {old_ch}장 ", f"💡 {new_ch}장 ", text)
    # exercises/chXX.md, solutions/chXX.md 참조 갱신
    text = re.sub(rf"`exercises/ch{old_ch:02d}\.md`", f"`exercises/ch{new_ch:02d}.md`", text)
    text = re.sub(rf"`solutions/ch{old_ch:02d}\.md`", f"`solutions/ch{new_ch:02d}.md`", text)
    fp.write_text(text, encoding="utf-8")
    print(f"  {new}: ch{old_ch} -> ch{new_ch}, sections renumbered")

# 4단계: 다른 챕터의 상호 참조 갱신
# "본 책 11장", "11장에서", "11장의" 패턴
print("\nStep 4: update cross-references in OTHER chapters")
# 신중하게 매핑 정의 (양방향 충돌 방지를 위해 임시 표시 사용)
cross_refs = [
    # 임시 표시로 먼저 변환
    (r"\b11장\b", "<<NEW8>>"),       # 11(Prophet) -> 8
    (r"\b8장\b", "<<NEW9>>"),         # 8(피처) -> 9
    (r"\b9장\b", "<<NEW10>>"),        # 9(트리) -> 10
    (r"\b10장\b", "<<NEW11>>"),       # 10(NN) -> 11
]
# 임시 표시를 최종 값으로
final_refs = [
    ("<<NEW8>>", "8장"),
    ("<<NEW9>>", "9장"),
    ("<<NEW10>>", "10장"),
    ("<<NEW11>>", "11장"),
]

other_files = [p for p in M2.glob("*.md") if p.name not in (
    "08_ch08_prophet.md", "09_ch09_feature_engineering.md",
    "10_ch10_tree_models.md", "11_ch11_neural_nets.md",
    "bibliography.md", "references_famous_cases.md", "00_toc.md", "README.md"
)]

for fp in other_files:
    text = fp.read_text(encoding="utf-8")
    orig = text
    for pat, repl in cross_refs:
        text = re.sub(pat, repl, text)
    for tmp, final in final_refs:
        text = text.replace(tmp, final)
    if text != orig:
        fp.write_text(text, encoding="utf-8")
        print(f"  {fp.name}: cross-references updated")

# 5단계: 00_toc.md, README.md, references_famous_cases.md, bibliography.md 갱신
print("\nStep 5: update TOC, README, biblio cross-refs")
for fname in ("00_toc.md", "README.md", "references_famous_cases.md", "bibliography.md"):
    fp = M2/fname
    if not fp.exists():
        continue
    text = fp.read_text(encoding="utf-8")
    orig = text
    for pat, repl in cross_refs:
        text = re.sub(pat, repl, text)
    for tmp, final in final_refs:
        text = text.replace(tmp, final)
    if text != orig:
        fp.write_text(text, encoding="utf-8")
        print(f"  {fname}: updated")

# 6단계: exercises, solutions 파일 이동
print("\nStep 6: move exercises and solutions files")
for folder in (EX, SOL):
    if not folder.exists():
        continue
    # 임시 이동
    for old, new, old_ch, new_ch in moves:
        old_name = f"ch{old_ch:02d}.md"
        if (folder/old_name).exists():
            shutil.move(str(folder/old_name), str(folder/f"TMP_ch{old_ch:02d}.md"))
    for old, new, old_ch, new_ch in moves:
        tmp_name = f"TMP_ch{old_ch:02d}.md"
        new_name = f"ch{new_ch:02d}.md"
        if (folder/tmp_name).exists():
            shutil.move(str(folder/tmp_name), str(folder/new_name))
            print(f"  {folder.name}/ch{old_ch:02d}.md -> ch{new_ch:02d}.md")

# 7단계: exercises/solutions 내부의 챕터 번호 갱신
print("\nStep 7: update chapter numbers inside exercises/solutions")
for folder in (EX, SOL):
    if not folder.exists():
        continue
    for old, new, old_ch, new_ch in moves:
        new_name = f"ch{new_ch:02d}.md"
        fp = folder/new_name
        if not fp.exists():
            continue
        text = fp.read_text(encoding="utf-8")
        # 제목 헤더
        text = re.sub(rf"^# {old_ch}장 ", f"# {new_ch}장 ", text, flags=re.M)
        # 문제 번호: "**{old_ch}-1.**" -> "**{new_ch}-1.**"
        text = re.sub(rf"\*\*{old_ch}-(\d+)", rf"**{new_ch}-\1", text)
        fp.write_text(text, encoding="utf-8")
        print(f"  {folder.name}/{new_name}: numbers updated")

print("\nDONE.")
