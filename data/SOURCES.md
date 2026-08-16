# 데이터 출처와 재수집 명세

이 문서는 공개 저장소의 가공 데이터 7개에 대한 출처, 기간과 변환 규칙을 기록한다. 분석 결과는 저장소에 포함된 가공 CSV와 `checksums.sha256`을 기준으로 재현한다. 원시 스냅샷은 공개 저장소에 포함하지 않으며, 다시 가공하려면 각 공식 기관의 이용 조건을 확인한 뒤 원자료를 별도로 내려받아야 한다.

## 데이터 계보

| 가공 파일 | 공식 출처와 원자료 | 공개 파일 기간 | 가공·검증 코드 |
|---|---|---|---|
| `kor_monthly_load.csv` | IEA Monthly Electricity Statistics, KMA 서울 ASOS 108, KOSIS 등록 공장 수, WHO COVID-19 Dashboard, KPX/EPSIS, EIA WTI | 2011-01~2024-04, 160개월 | `01_prepare_data.py`, `35_audit_data_reproducibility_v3.py` |
| `busan_container.csv` | 국가물류통합정보센터 부산항 월별 컨테이너 물동량 | 2008-01~2022-12, 180개월 | `11_prepare_extra_datasets.py` |
| `singapore_container.csv` | SingStat `M651101` 계열 4, EIA `RWTC`, FRED `CHNXTEXVA01NCMLM`, WHO | 1995-01~2024-04, 352개월 | `11_prepare_extra_datasets.py`, `36_collect_singstat_sources.py` |
| `singapore_passengers.csv` | SingStat `M650031` 계열 3.1·3.2, EIA·FRED·WHO | 2008-01~2024-04, 196개월 | `11_prepare_extra_datasets.py`, `36_collect_singstat_sources.py` |
| `singapore_visitors.csv` | SingStat `M550001` 계열 1과 Google Trends | 2008-01~2024-12, 204개월 | `11_prepare_extra_datasets.py`, `36_collect_singstat_sources.py` |
| `kr_daily_peak_winter.csv` | 전력데이터 개방포털/KPX와 KMA ASOS | 2010-01-01~2019-12-31, 3,652일 | `11_prepare_extra_datasets.py` |
| `hk_daily_passengers.csv` | Data.gov.hk Daily Passenger Traffic | 2023-01-01~2026-05-31, 1,247일 | 공개 CSV와 `35_audit_data_reproducibility_v3.py` |

`singapore_passengers.csv`의 `passengers`는 공식 표의 입국 여객(3.1)과 출국 여객(3.2)의 합으로, 환승객을 제외한다. SingStat의 `Total Passengers` 계열 3과 정의가 다르므로 혼용하지 않는다.

## 공식 접근점

- IEA Monthly Electricity Statistics: https://www.iea.org/data-and-statistics/data-tools/monthly-electricity-statistics
- KMA 기상자료개방포털: https://data.kma.go.kr/
- KOSIS: https://kosis.kr/
- WHO COVID-19 Dashboard: https://data.who.int/dashboards/covid19/data
- WHO 일별 공식 CSV: https://srhdpeuwpubsa.blob.core.windows.net/whdh/COVID/WHO-COVID-19-global-daily-data.csv
- KPX EPSIS: https://epsis.kpx.or.kr/
- 국가물류통합정보센터: https://www.nlic.go.kr/
- SingStat 개발자 API: https://tablebuilder.singstat.gov.sg/view-api/for-developers
- SingStat 항만 표 `M651101`: https://tablebuilder.singstat.gov.sg/table/TS/M651101
- SingStat 창이공항 표 `M650031`: https://tablebuilder.singstat.gov.sg/table/TS/M650031
- SingStat 국제 방문객 표 `M550001`: https://tablebuilder.singstat.gov.sg/table/TS/M550001
- EIA WTI 월별 현물가격 `RWTC`: https://www.eia.gov/dnav/pet/hist_xls/RWTCm.xls
- FRED 중국 월별 상품 수출액 `CHNXTEXVA01NCMLM`: https://fred.stlouisfed.org/series/CHNXTEXVA01NCMLM
- Google Trends: https://trends.google.com/trends/
- Data.gov.hk Daily Passenger Traffic: https://data.gov.hk/en-data/dataset/hk-immd-set5-statistics-daily-passenger-traffic

## 주요 변환 규칙

- 한국 월별 전력 자료의 분석 구간은 2012-01~2023-12이다. 2011년은 12개월 지연변수 생성에 사용하고 2024년 1~4월은 공통 평가에서 제외한다.
- 한국 기상 변수는 서울 ASOS 108(WMO 47108)의 월자료다.
- 등록 공장 수의 반기 관측값은 월별로 선형 보간한다.
- WHO 일별 확진자 수는 월별로 합산하고 `log(1 + cases)`로 변환한다.
- Google Trends는 지역 `Worldwide`, 카테고리 `Travel`, 월별 빈도의 상대 검색지수다. 재표본추출과 정규화 때문에 현재 내려받은 값이 동결 데이터와 달라질 수 있다.
- Data.gov.hk 원자료에는 모든 출입국 통제 지점이 포함된다. 홍콩공항 가공본은 `Airport` 통제 지점을 선택한 뒤 홍콩 거주자, 중국 본토 방문객과 기타 방문객의 입·출국 건수를 합산한다.
- 홍콩공항 입국 합계는 `AT = HKa + MVa + OVa`, 출국 합계는 `DT = HKd + MVd + OVd`, 목표변수는 `TT = AT + DT`다. 출입국 심사를 거치지 않는 환승객은 포함하지 않는다.
- 홍콩공항 공개 파일의 사전 계산 시차는 `TT_1`~`TT_8`과 `TT_14`다. 11.9절 연구는 2023-03-01~2025-02-28을 최초 학습 구간, 2025-03-01~2026-05-31을 표본 밖 평가 구간으로 사용한다.

## 무결성 검사

공개 CSV의 SHA-256은 `data/checksums.sha256`에 있다.

```bash
python code/35_audit_data_reproducibility_v3.py
```

위 명령은 공개 CSV의 행 수, 기간, 날짜 중복과 SHA-256을 확인한다. 공식 원자료의 현재 값까지 다시 대조하려면 다음 순서로 실행한다.

```bash
python code/36_collect_singstat_sources.py
python code/38_collect_external_sources.py
python code/35_audit_data_reproducibility_v3.py
```

공식 기관은 과거 통계를 사후 정정할 수 있으므로 최신 재수집 값과 출간 당시 동결 데이터가 항상 일치하는 것은 아니다. 이 경우 출간 결과의 재현에는 공개 CSV와 체크섬을 사용하고, 최신 자료를 이용한 갱신 분석은 별도로 수행한다.

## 원시 파일을 다시 가공하는 경우

`01_prepare_data.py`와 `11_prepare_extra_datasets.py`는 한국 월별 전력, 부산·싱가포르 자료와 한국 일별 최대전력 원자료를 직접 확보한 사용자를 위한 변환 코드다. 기본 원시 파일 위치는 저장소 루트의 `raw_data/`이며, 다른 위치는 환경변수 `TSF_RAW_DATA`로 지정한다. 원시 파일명과 필요한 열은 각 스크립트의 설명과 변환 코드를 따른다. 홍콩공항 자료는 공개 가공 CSV와 `35_audit_data_reproducibility_v3.py`의 구조·체크섬 검사를 제공한다.
