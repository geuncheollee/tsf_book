"""colab_header.py — Colab 또는 대화형 Python에서 사용할 공통 초기화 예제.

Colab에서는 먼저 저장소를 복제하고 requirements-colab.txt를 설치한다.
이 파일은 일반 Python으로도 실행할 수 있다.
"""
from pathlib import Path
import hashlib
import os
import platform
import random
import sys

import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

try:
    import torch

    torch.manual_seed(SEED)
    torch.cuda.manual_seed_all(SEED)
    torch.use_deterministic_algorithms(True, warn_only=True)
except ImportError:
    pass

print(f"Python: {sys.version}")
print(f"Platform: {platform.platform()}")
print(f"PYTHONHASHSEED: {os.environ.get('PYTHONHASHSEED', 'not set before launch')}")

DATA_PATH = Path("data/kor_monthly_load.csv")
DATA_URL = (
    "https://raw.githubusercontent.com/geuncheollee/tsf_book/"
    "main/data/kor_monthly_load.csv"
)
source = DATA_PATH if DATA_PATH.exists() else DATA_URL
df = pd.read_csv(source, parse_dates=["date"]).set_index("date")

if DATA_PATH.exists():
    data_hash = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()
    print(f"File SHA-256: {data_hash}")

required = {"consumption", "avg_temp", "n_factories", "log_covid"}
assert required.issubset(df.columns), "필수 열 누락"
assert len(df.loc["2012":"2021"]) == 120, "학습 구간은 120개월이어야 함"

train = df.loc["2012":"2021", "consumption"]
test = df.loc["2022":"2023", "consumption"]
print(f"data: {df.index.min().date()}..{df.index.max().date()}, rows={len(df)}")
print(f"train={len(train)}, test={len(test)}")
