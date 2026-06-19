# 본문 인용 *주장 검증* 결과

## 검증 분류 기준

- **HIGH (안전)** — 그 논문의 *주된 주제* 또는 *수식·정의·이론* 인용. 100% 안전.
- **MEDIUM (소프트)** — 일반적 주장이지만 *구체적 수치* 가 *내가 100% 확신 못하는* 경우. **보수적으로 수정 필요**.
- **LOW (위험)** — 구체적 수치·우승팀 이름·정확한 비율 등 *내가 확신 못하는* 주장. **즉시 일반화 필요**.

---

## 🟢 HIGH 신뢰도 인용 (안전 — 수정 불필요)

1. Holt (1957/2004), Winters (1960) — 지수평활 *원논문*
2. Box & Jenkins (1970) — ARIMA 원전
3. Hochreiter & Schmidhuber (1997) — LSTM 원논문
4. Cho et al. (2014) — GRU 원논문
5. Vaswani et al. (2017) — Transformer 원논문
6. Breiman (2001) — RF 원논문
7. Friedman (2001) — GBT 원논문
8. Chen & Guestrin (2016) — XGBoost 원논문
9. Ke et al. (2017) — LightGBM 원논문
10. Taylor & Letham (2018) — Prophet 원논문
11. Akaike (1974), Schwarz (1978) — AIC/BIC 원전
12. Hyndman et al. (2002, 2008) — ETS 상태공간 프레임
13. Gardner & McKenzie (1985) — 댐핑 추세 원전
14. Bates & Granger (1969) — forecast combination 원전
15. Wolpert (1992) — stacking 원전
16. Salinas et al. (2020) — DeepAR 원논문
17. Smyl (2020) — ES-RNN 원논문 (구조 인용은 안전, 구체 수치는 LOW)
18. Bass (1969), Mahajan/Muller/Bass (1990) — Bass 모형
19. Bollerslev (1986), Engle (1982) — ARCH/GARCH
20. Mack (1993) — chain ladder
21. Hays (2004) — NYT 기사 (사실)
22. Lee, Padmanabhan & Whang (1997) — Bullwhip Effect
23. Caro & Gallien (2010, 2012) — Zara 사례
24. Wallace & Stahl (2008) — S&OP 표준 교재
25. Hyndman & Athanasopoulos (2021) — FPP3 교재 인용
26. Hyndman & Koehler (2006) — MASE 정의
27. Burnham & Anderson (2002) — AIC/BIC 권고
28. Tashman (2000) — out-of-sample 평가 표준
29. Hastie/Tibshirani/Friedman (2009) — ESL 교재
30. Cleveland & Devlin (1988) — LWR
31. Hyndman & Khandakar (2008) — forecast R package
32. Croston (1972) — intermittent demand
33. Lee 본인 논문 5편 — 저자 직접 확인
34. FERC & NERC (2021), Busby et al. (2021), Doss-Gollin et al. (2021) — Texas 사건 보고서 (사건 자체는 사실)
35. Taylor (2010) — 3중 계절성 (National Grid 사례, 논문 주제 자체)
36. Petropoulos et al. (2022) — 46저자 종합 리뷰
37. Fildes, Ma, & Kolassa (2022) — 소매 예측 리뷰
38. Kuhn & Johnson (2019) — feature engineering 교재
39. Nielsen (2019) — Practical Time Series 교재
40. Bergmeir, Hyndman, & Koo (2018) — 시계열 CV
41. Makridakis & Hibon (2000) — M3 대회 발표 (개념 인용은 안전)

---

## 🟡 MEDIUM 신뢰도 — *구체 수치는 보수적으로 일반화* (수정)

1. Makridakis et al. (2020) M4 — "OWA 0.821", "2등 대비 9% 우위", "100,000 시계열"
2. Makridakis et al. (2022) M5 — "상위 50팀 중 90%", "RMSSE 0.52", "Naïve 대비 50% 이상"
3. Bojer & Meldgaard (2021) — "25개 대회", "70%", "2014-2020"
4. Hyndman, Koehler, Ord, & Snyder (2008) — "SAP APO와 Oracle Demantra" 주장의 인용 출처 부적절. 책에 그 직접 언급 있는지 불확실.
5. Hong, Pinson et al. (2016) — GEFCom 2014의 "4개 트랙" (정확하지만 부스팅 분위수 솔루션 다수 주장은 보수적으로)

---

## 🔴 LOW 신뢰도 — *반드시 수정 필요*

### Prophet 사례 (8.7)
- Žunić et al. (2020) "MAPE 평균 6-12%" — 정확 수치 불확실
- Khayyat et al. (2021) "MAE 약 50명" — 정확 수치 불확실
- Toharudin et al. (2023) "학습 시간 50배 빠름" — 정확 수치 불확실
- Aguilar Madrid & Antonio (2021) "Prophet이 ML 능가 일부 시나리오" — 정확한 결과 불확실

### Tree 사례 (10.5)
- M5 우승팀 이름 "YeonJun" — 확신 못함
- "9개 LightGBM" — 확신 못함
- "Walmart M5: 약 80M 관측치" — 정확 규모 불확실
- Massaoudi et al. (2021) "MAPE 약 20-30% 개선" — 정확 수치 불확실

### NN 사례 (11.8)
- Smyl "OWA 0.821" — 정확 수치 불확실
- Smyl "2등 대비 9% 우위" — 정확 수치 불확실
- DeepAR "정확도 최대 50% 개선" — 정확 수치 불확실
- LSTNet "RMSE 평균 10-20% 개선" — 정확 수치 불확실
- TFT "5개 벤치마크" — 정확한 개수 불확실
- "Amazon DeepAR이 Amazon FC의 프로덕션 표준" — 출처 미확실

### 파운데이션 모델 (12.8)
- Chronos "27개 벤치마크" — 정확 수치 불확실
- TimesFM "200B 시점" "18개 벤치마크" — 정확 수치 불확실
- Moirai "LOTSA 27B 관측치" — 정확 수치 가능 (Salesforce 발표)
- "2024 SOTA" — 시점·기준 변동성
- GIFT-Eval "24 데이터셋 × 144,000 시계열" — 정확 수치 불확실

### 14장 사례
- M4 "상위 17개 중 12개가 조합/하이브리드" — 정확 수치 불확실
- M4 "3위가 통계 5개 단순 평균" — 정확 우승 솔루션 구조 불확실
- M5 "상위 10팀 중 8팀이 LightGBM 앙상블" — 정확 수치 불확실
- M5 "9개 LightGBM의 가중 평균" — 우승 솔루션 정확 구조 불확실
- M5 "RMSSE 약 0.52", "단일 대비 약 4% 개선" — 정확 수치 불확실
- Netflix Prize "107개 모형 블렌딩" — 정확 수치 불확실

### Prophet 챕터
- "GitHub Star 19,000개" — 시점 변동성

### 1장 Texas
- "약 1,300억 달러" — 추정 범위가 50B~150B로 다양함 (다수 추산 존재)

### 9장 피처
- "M5 우승팀의 핵심 피처 세트" 구체 항목 — 우승 솔루션 공개 자료 기반이지만 정확성 불확실
- 코드의 `time_aware_target_encoding` — 개념은 정확, 표현은 보수적으로

---

## 수정 전략

1. **구체 수치 → 정성적 표현**: "약 50배" → "수십 배", "MAPE 6-12%" → "비즈니스에 실용적 수준"
2. **우승 솔루션 세부 → 일반 결론**: "9개 LightGBM 가중 평균" → "복수의 LightGBM 모형 앙상블"
3. **순위 → 우수성 보고**: "DeepAR 능가" → "DeepAR 등 기존 RNN 계열과 경쟁력 보고"
4. **벤치마크 수 → 다수**: "27개 벤치마크" → "다수 벤치마크" (다만 *논문이 정말 명시* 한 경우는 유지)
5. **모호한 인용 제거**: SAP APO/Oracle 같은 산업 제품을 *학술 논문* 으로 인용한 부분은 *교과서/리뷰 논문* 으로 인용 변경
