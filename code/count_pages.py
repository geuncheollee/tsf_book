"""원고 분량을 도서 페이지로 환산."""
import re
from pathlib import Path

M2 = Path(r"D:/Research/TSF/manuscript_v2")
files = sorted(M2.glob("*.md"))

# 환산 기준 (학술/교재 기준)
CHARS_PER_PAGE = 1600       # 한글 본문 1쪽 ≈ 1,500~1,800자
FIG_PAGES = 0.7             # 그림 1개 ≈ 0.7쪽 (캡션 포함)
CODE_LINES_PER_PAGE = 35    # 코드 35줄 ≈ 1쪽
TABLE_PAGES = 0.4           # 표 1개 ≈ 0.4쪽 (작은 비교표)

total = {"chars": 0, "figs": 0, "code_lines": 0, "tables": 0, "pages": 0.0}
print(f"{'파일':<40s}  {'글자':>7s}  {'그림':>4s}  {'코드':>5s}  {'표':>3s}  {'페이지':>6s}")
print("-" * 76)
for p in files:
    text = p.read_text(encoding="utf-8")
    # 글자 수: 코드 블록과 그림 라인을 제외한 본문
    body = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    body = re.sub(r"!\[.*?\]\(.*?\)", "", body)
    chars = len(re.sub(r"\s", "", body))

    figs = len(re.findall(r"!\[.*?\]\(.*?\)", text))
    code_blocks = re.findall(r"```(.*?)```", text, flags=re.DOTALL)
    code_lines = sum(len([l for l in cb.split("\n") if l.strip()]) for cb in code_blocks)
    # 마크다운 표 (| ... | ... |)
    tables = len(re.findall(r"^\|.*\|.*\|", text, flags=re.M)) // 4  # 표당 평균 4행

    pages = (chars / CHARS_PER_PAGE
             + figs * FIG_PAGES
             + code_lines / CODE_LINES_PER_PAGE
             + tables * TABLE_PAGES)
    total["chars"] += chars
    total["figs"] += figs
    total["code_lines"] += code_lines
    total["tables"] += tables
    total["pages"] += pages
    print(f"{p.name:<40s}  {chars:>7d}  {figs:>4d}  {code_lines:>5d}  {tables:>3d}  {pages:>6.1f}")

print("-" * 76)
print(f"{'합계':<40s}  {total['chars']:>7d}  {total['figs']:>4d}  "
      f"{total['code_lines']:>5d}  {total['tables']:>3d}  {total['pages']:>6.1f}")
print()
print(f"환산 기준: 본문 {CHARS_PER_PAGE}자/쪽, 그림 {FIG_PAGES}쪽/개, "
      f"코드 {CODE_LINES_PER_PAGE}줄/쪽, 표 {TABLE_PAGES}쪽/개")
