# 실행 코드 안내

대부분의 스크립트는 저장소 루트에서 다음과 같이 실행한다.

```bash
python code/03_simple_and_hw.py
```

`common.py`는 데이터 경로, 학습·검증 기간, 평가 지표와 출력 폴더를 공통으로 관리한다. 실행 중 생성되는 `figures/`와 `results/`는 공개 저장소에 포함되지 않는다.

## 주요 스크립트

- `02_eda_figures.py`: 탐색적 분석 그림
- `03_simple_and_hw.py`: 단순법과 Holt–Winters
- `04_regression.py`: R1~R5 회귀 모형
- `05_arima_family.py`: ARIMA·SARIMA·SARIMAX
- `06_ml_models.py`: 랜덤 포레스트·XGBoost·LightGBM
- `07_prophet.py`: Prophet
- `08_rnn_lstm.py`: RNN·LSTM
- `09_ensemble_and_summary.py`: 앙상블과 종합 비교
- `12_busan_singapore_cases.py`: 부산항·싱가포르 사례
- `15_chapter7_figures.py`: ARIMA 계열 보조 실습
- `16_interaction_rf_shap.py`: 상호작용·변수 중요도·SHAP
- `27_regression_diagnostics.py`: R5 회귀 진단

## 데이터 준비·검증

가공 CSV는 `data/`에 이미 포함되어 있다. `01_prepare_data.py`와 `11_prepare_extra_datasets.py`는 별도로 확보한 원시 스냅샷을 다시 가공할 때만 사용한다. 원시 파일은 재배포하지 않으며 기본 위치는 `raw_data/`이다. 다른 위치를 사용하려면 환경변수 `TSF_RAW_DATA`를 지정한다.

- `35_audit_data_reproducibility_v3.py`: 기간·행 수·SHA-256 검사
- `36_collect_singstat_sources.py`: SingStat 공식 계열 재수집
- `38_collect_external_sources.py`: EIA·FRED·WHO 공식 계열 재수집

원자료의 공식 접근점과 변환 규칙은 `data/SOURCES.md`를 참고한다.
