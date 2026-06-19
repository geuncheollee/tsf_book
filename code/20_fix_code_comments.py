"""20_fix_code_comments.py - 솔루션 파일 안의 코드 주석 번호 갱신."""
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SOL = Path(r"D:/Research/TSF/solutions")
EX = Path(r"D:/Research/TSF/exercises")

# 매핑: 옛 챕터 → 새 챕터
remaps = {
    "ch08.md": (11, 8),    # Prophet: 옛 11 → 새 8
    "ch09.md": (8, 9),      # 피처: 옛 8 → 새 9
    "ch10.md": (9, 10),     # 트리: 옛 9 → 새 10
    "ch11.md": (10, 11),    # NN: 옛 10 → 새 11
}

for folder in (SOL, EX):
    for fname, (old, new) in remaps.items():
        fp = folder/fname
        if not fp.exists():
            continue
        text = fp.read_text(encoding="utf-8")
        # 코드 주석 안: "# ── 11-5:" -> "# ── 8-5:"
        text = re.sub(rf"(# ── ){old}-(\d+)", rf"\g<1>{new}-\2", text)
        # 또 다른 패턴: 단독 주석 (드물게)
        fp.write_text(text, encoding="utf-8")
        print(f"  fixed: {folder.name}/{fname} ({old}→{new})")

print("DONE.")
