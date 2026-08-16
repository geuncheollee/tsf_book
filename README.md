# 데이터로 미래를 예측하는 시계열 분석과 예측 — 실습 저장소

이 저장소는 도서의 예제 데이터, 장별 Python 실행 코드와 연습문제를 제공한다. 원고, 연습문제 해답과 코드 실행으로 생성되는 그림·결과 파일은 포함하지 않는다.

## 빠른 시작

```bash
git clone https://github.com/geuncheollee/tsf_book.git
cd tsf_book
conda env create -f environment.yml
conda activate tsf-book
python code/03_simple_and_hw.py
```

가공 데이터는 `data/`에 포함되어 있으므로 대부분의 장별 코드는 별도의 데이터 준비 없이 실행할 수 있다. 실행 결과는 로컬의 `figures/`와 `results/`에 생성되며 두 폴더는 Git에 포함되지 않는다.

## Google Colab에서 실행

Colab의 Python·기본 라이브러리는 수시로 변경되므로 로컬 기준 환경과 결과의 마지막 자릿수가 달라질 수 있다.

```python
!git clone https://github.com/geuncheollee/tsf_book.git
%cd tsf_book
%pip install -q -r requirements-colab.txt
```

설치 후 필요한 장별 스크립트를 실행한다.

```python
!python code/03_simple_and_hw.py
```

## 저장소 구성

```text
tsf_book/
├── README.md
├── CITATION.cff
├── requirements.txt
├── requirements-colab.txt
├── environment.yml
├── data/
│   ├── *.csv
│   ├── SOURCES.md
│   └── checksums.sha256
├── code/
│   ├── README.md
│   ├── common.py
│   └── 장별 실행·진단·재수집 스크립트
└── exercises/
    ├── README.md
    └── ch01.md ... ch12.md
```

## 데이터 무결성 확인

```bash
python code/35_audit_data_reproducibility_v3.py
```

또는 `data/checksums.sha256`의 SHA-256 값과 내려받은 파일을 직접 대조할 수 있다. 데이터의 출처, 분석 기간과 변환 규칙은 `data/SOURCES.md`에 정리되어 있다.

## 재현 환경

- 기준 환경: Python 3.10
- 정확한 기준 패키지: `requirements.txt`
- Conda 환경: `environment.yml`
- 현재 Colab용 설치 목록: `requirements-colab.txt`

난수 시드를 고정해도 운영체제, 라이브러리 버전과 CPU/GPU가 달라지면 일부 결과가 달라질 수 있다. 출간 수치의 확인에는 기준 Conda 환경을 권장한다.

## 연습문제

장별 연습문제는 `exercises/`에 있다. 해답은 공개 저장소에 포함하지 않는다.

## 인용

저장소를 연구나 교육에 사용한 경우 `CITATION.cff`와 도서의 서지정보를 참고하여 인용한다.
