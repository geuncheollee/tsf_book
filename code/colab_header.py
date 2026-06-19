"""
colab_header.py — 모든 챕터 노트북의 첫 셀로 사용할 수 있는 Colab 환경 셋업 스니펫.

Colab에서 사용하려면 이 파일을 노트북의 첫 셀로 복사하여 붙여넣으세요.
로컬에서는 `requirements.txt`로 환경을 잡으면 됩니다.
"""
# ────────────────────────────────────────────────────────────────
# Cell 1: Colab 환경 셋업 (Colab에서 한 번만 실행)
# ────────────────────────────────────────────────────────────────
"""
!pip install -q pandas==2.2.* numpy==1.26.* matplotlib==3.8.* seaborn
!pip install -q statsmodels==0.14.*
!pip install -q scikit-learn==1.4.*
!pip install -q xgboost==2.0.* lightgbm==4.3.* shap
!pip install -q prophet
!pip install -q torch
"""

# ────────────────────────────────────────────────────────────────
# Cell 2: 시드 고정 + 한글 폰트 설정
# ────────────────────────────────────────────────────────────────
import numpy as np, random, os, sys
import matplotlib
import matplotlib.pyplot as plt

SEED = 42
np.random.seed(SEED); random.seed(SEED)
os.environ["PYTHONHASHSEED"] = str(SEED)
try:
    import torch
    torch.manual_seed(SEED); torch.cuda.manual_seed_all(SEED)
except ImportError:
    pass

# 한글 폰트 (Colab은 NanumGothic 설치 필요)
# !apt-get install -y fonts-nanum > /dev/null 2>&1
# !fc-cache -fv > /dev/null
from matplotlib import font_manager
for fname in ("Malgun Gothic", "AppleGothic", "NanumGothic"):
    if any(f.name == fname for f in font_manager.fontManager.ttflist):
        matplotlib.rcParams["font.family"] = fname; break
matplotlib.rcParams["axes.unicode_minus"] = False

# ────────────────────────────────────────────────────────────────
# Cell 3: 데이터 로드
# ────────────────────────────────────────────────────────────────
import pandas as pd
URL = "https://raw.githubusercontent.com/<repo>/data/kor_monthly_load.csv"
# 로컬 사용 시:
# df = pd.read_csv("D:/Research/TSF/data/kor_monthly_load.csv",
#                  parse_dates=["date"]).set_index("date")
df = pd.read_csv(URL, parse_dates=["date"]).set_index("date")
print(f"data shape: {df.shape}")
print(f"date range: {df.index.min().date()} → {df.index.max().date()}")
assert df.shape == (160, 25), "데이터 형상이 예상과 다릅니다"

# 표준 분할
TRAIN_START, TRAIN_END = "2012-01-01", "2021-12-01"
VAL_START,   VAL_END   = "2022-01-01", "2023-12-01"
train = df.loc[TRAIN_START:TRAIN_END, "consumption"]
test  = df.loc[VAL_START:VAL_END,     "consumption"]
print(f"train: {len(train)} months, test: {len(test)} months")
