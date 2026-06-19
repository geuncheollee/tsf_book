"""31_rename_figures.py - 챕터 재배치 후속: 그림 파일명 + 본문 참조 일괄 갱신.

옛 챕터 번호 → 새 챕터 번호:
- 옛 11 Prophet  → 새 8
- 옛 9  트리      → 새 10
- 옛 10 NN       → 새 11

매핑:
  fig_11_01_prophet.png       → fig_08_01_prophet.png
  fig_09_01_tree_models.png   → fig_10_01_tree_models.png
  fig_09_02_xgb_importance    → fig_10_02_xgb_importance
  fig_09_03_variable_importance → fig_10_03_variable_importance (이미 09_03 있으나 새 10_03 자리)
  fig_09_04_partial_dependence  → fig_10_04_partial_dependence
  fig_10_01_rnn_lstm           → fig_11_01_rnn_lstm
  fig_10_02_lstm_gates         → fig_11_02_lstm_gates
  fig_10_03_shap_bar           → fig_11_03_shap_bar
  fig_10_04_shap_summary       → fig_11_04_shap_summary
  fig_10_05_shap_waterfall     → fig_11_05_shap_waterfall

충돌 방지: 옛 10_XX 파일들을 *임시 이름* 으로 이동 후 새 위치로.
"""
import re
import sys
import shutil
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIG = Path(r"D:/Research/TSF/figures")
M2 = Path(r"D:/Research/TSF/manuscript_v2")

# (old, new) 매핑
renames = [
    ("fig_11_01_prophet.png",            "fig_08_01_prophet.png"),
    ("fig_09_01_tree_models.png",        "fig_10_01_tree_models.png"),
    ("fig_09_02_xgb_importance.png",     "fig_10_02_xgb_importance.png"),
    ("fig_09_03_variable_importance.png","fig_10_03_variable_importance.png"),
    ("fig_09_04_partial_dependence.png", "fig_10_04_partial_dependence.png"),
    ("fig_10_01_rnn_lstm.png",           "fig_11_01_rnn_lstm.png"),
    ("fig_10_02_lstm_gates.png",         "fig_11_02_lstm_gates.png"),
    ("fig_10_03_shap_bar.png",           "fig_11_03_shap_bar.png"),
    ("fig_10_04_shap_summary.png",       "fig_11_04_shap_summary.png"),
    ("fig_10_05_shap_waterfall.png",     "fig_11_05_shap_waterfall.png"),
]

# Step 1: 옛 10_XX (NN) 파일들을 임시 이름으로
print("Step 1: 옛 10_XX → temp")
old_10 = [o for (o, n) in renames if o.startswith("fig_10_")]
for o in old_10:
    src = FIG / o
    tmp = FIG / ("TMP_" + o)
    if src.exists():
        shutil.move(str(src), str(tmp))
        print(f"  {o} → TMP_{o}")

# Step 2: 옛 09_XX (트리), 옛 11_01 (Prophet) 을 새 이름으로
print("\nStep 2: 옛 09 → 새 10, 옛 11_01 → 새 08")
for old, new in renames:
    if old.startswith("fig_10_"):
        continue
    src = FIG / old
    dst = FIG / new
    if src.exists():
        if dst.exists():
            print(f"  skip {old} → {new} (target exists)")
            continue
        shutil.move(str(src), str(dst))
        print(f"  {old} → {new}")

# Step 3: 임시 (TMP_fig_10_XX) → 새 11_XX
print("\nStep 3: TMP → 새 11_XX")
for old, new in renames:
    if not old.startswith("fig_10_"):
        continue
    tmp = FIG / ("TMP_" + old)
    dst = FIG / new
    if tmp.exists():
        if dst.exists():
            print(f"  skip TMP_{old} → {new} (target exists)")
            continue
        shutil.move(str(tmp), str(dst))
        print(f"  TMP_{old} → {new}")

# Step 4: 본문 참조 일괄 갱신
print("\nStep 4: 본문 참조 갱신")
# 매핑 dict — basename without extension
ref_map = {}
for old, new in renames:
    old_stem = old.replace(".png", "")
    new_stem = new.replace(".png", "")
    ref_map[old_stem] = new_stem

md_files = (
    list(M2.glob("*.md"))
    + list((Path(r"D:/Research/TSF/exercises")).glob("*.md"))
    + list((Path(r"D:/Research/TSF/solutions")).glob("*.md"))
)
for fp in md_files:
    text = fp.read_text(encoding="utf-8")
    orig = text
    for old_stem, new_stem in ref_map.items():
        text = text.replace(old_stem, new_stem)
    if text != orig:
        fp.write_text(text, encoding="utf-8")
        print(f"  updated: {fp.name}")

print("\nDONE.")
