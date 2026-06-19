"""v2.1 원고·연습문제·솔루션 분량 측정."""
import re
from pathlib import Path

ROOT = Path(r"D:/Research/TSF")
M2  = ROOT/"manuscript_v2"
EX  = ROOT/"exercises"
SOL = ROOT/"solutions"

CHARS_PER_PAGE = 1600
FIG_PAGES = 0.7
CODE_LINES_PER_PAGE = 35
TABLE_PAGES = 0.4

def measure(p):
    text = p.read_text(encoding="utf-8")
    body = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    body = re.sub(r"!\[.*?\]\(.*?\)", "", body)
    chars = len(re.sub(r"\s", "", body))
    figs = len(re.findall(r"!\[.*?\]\(.*?\)", text))
    code_blocks = re.findall(r"```(.*?)```", text, flags=re.DOTALL)
    code_lines = sum(len([l for l in cb.split("\n") if l.strip()]) for cb in code_blocks)
    tables = len(re.findall(r"^\|.*\|.*\|", text, flags=re.M)) // 4
    pages = (chars/CHARS_PER_PAGE + figs*FIG_PAGES
             + code_lines/CODE_LINES_PER_PAGE + tables*TABLE_PAGES)
    return chars, figs, code_lines, tables, pages

def report(folder, title):
    files = sorted(folder.glob("*.md"))
    tot_c = tot_f = tot_l = tot_t = 0; tot_p = 0.0
    print(f"\n===== {title} =====")
    print(f"{'파일':<35s} {'글자':>7s} {'그림':>4s} {'코드':>5s} {'표':>3s} {'페이지':>7s}")
    print("-" * 70)
    for p in files:
        c, f, l, t, pg = measure(p)
        tot_c+=c; tot_f+=f; tot_l+=l; tot_t+=t; tot_p+=pg
        print(f"{p.name:<35s} {c:>7d} {f:>4d} {l:>5d} {t:>3d} {pg:>7.1f}")
    print("-" * 70)
    print(f"{'합계':<35s} {tot_c:>7d} {tot_f:>4d} {tot_l:>5d} {tot_t:>3d} {tot_p:>7.1f}")
    return tot_p

p_man = report(M2,  "본문 (manuscript_v2)")
p_ex  = report(EX,  "연습문제 (exercises)")
p_sol = report(SOL, "솔루션 (solutions)")

print("\n" + "="*70)
print(f"본문:       {p_man:>6.1f} 쪽")
print(f"연습문제:    {p_ex:>6.1f} 쪽")
print(f"솔루션:      {p_sol:>6.1f} 쪽")
print(f"합계:        {p_man + p_ex + p_sol:>6.1f} 쪽")
print()
print(f"환산 기준: 1,600자/쪽 + 그림 0.7쪽 + 코드 35줄/쪽 + 표 0.4쪽")
print(f"실제 출간본 추정 (×1.3-1.5):")
print(f"  본문만:     약 {p_man*1.3:.0f}~{p_man*1.5:.0f} 쪽")
print(f"  본문+문제집:  약 {(p_man+p_ex+p_sol)*1.3:.0f}~{(p_man+p_ex+p_sol)*1.5:.0f} 쪽")
