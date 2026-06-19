"""각 v2 챕터 파일 끝에 '## 연습문제' 절을 추가."""
from pathlib import Path

M2 = Path(r"D:/Research/TSF/manuscript_v2")
# 챕터 번호 → 파일명
ch_files = {
    1: "01_ch01_why_forecast.md",
    2: "02_ch02_time_series_face.md",
    3: "03_ch03_project_and_evaluation.md",
    4: "04_ch04_simple_methods.md",
    5: "05_ch05_holt_winters.md",
    6: "06_ch06_regression.md",
    7: "07_ch07_arima_family.md",
    8: "08_ch08_feature_engineering.md",
    9: "09_ch09_tree_models.md",
    10: "10_ch10_neural_nets.md",
    11: "11_ch11_prophet.md",
    12: "12_ch12_foundation_models.md",
    13: "13_ch13_casebook.md",
    14: "14_ch14_in_practice.md",
}

for ch, fname in ch_files.items():
    p = M2/fname
    text = p.read_text(encoding="utf-8")
    marker = "## 연습문제"
    if marker in text:
        print(f"ch{ch:02d}: 이미 연습문제 절 있음")
        continue
    snippet = f"""

---

## 연습문제

본 챕터의 연습문제는 별도 파일로 제공됩니다.

- **문제**: `exercises/ch{ch:02d}.md` — 이론 문제 (앞부분) + 실습 문제 (뒷부분)
- **솔루션**: `solutions/ch{ch:02d}.md` — 이론 답 + Colab Python 코드 + 예상 결과

실습 문제는 본 책의 GitHub 저장소 `data/` 폴더의 데이터를 사용합니다. 모든 코드는 Colab에서 그대로 실행 가능합니다.
"""
    p.write_text(text + snippet, encoding="utf-8")
    print(f"ch{ch:02d}: 연습문제 절 추가됨")

print("\nDone.")
