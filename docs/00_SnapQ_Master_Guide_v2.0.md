# 📘 00_SnapQ_Master_Guide_v2.0 — SnapQ 전체 통합 마스터 가이드
### (논문 + 운영 이중 구조 통합본)

> **작성일:** 2025-11-01  
> **핵심 목표:**  
> SnapQ 전체 플랫폼의 **기능 흐름·데이터 구조·자동화 루프**를 논문용 설계와 실제 운영 환경 모두에서 재현 가능한 형태로 정리.  
>  
> **핵심 개념:**  
> - Double System (연구용 + 운영용 통합 구조)  
> - 이름+전화번호 인증 / 월 단위 접근 자동화  
> - 학습 → 기록 → 리포트 → 보상 → 분석의 완전 자동화 루프  

---

## 1️⃣ SnapQ 비전 (Vision)
| 항목 | 내용 |
|------|------|
| 플랫폼 이름 | **SnapQ (Smart Nurture Adaptive Practice for Quick learners)** |
| 핵심 목표 | 반복 → 감각 → 성장 중심의 AI 영어 훈련 플랫폼 |
| 콘셉트 | “📱 폰게임보다 재밌게! –0개 될 때까지 클리어!” |
| 철학 | 해석보다 ‘이해력’, 평가보다 ‘성장’, 반복보다 ‘감각’ |
| 기술 스택 | Python · Streamlit · Plotly · Pandas · gTTS |
| 시스템 구조 | `[로그인] → [학습] → [기록] → [리포트] → [보상] → [분석]` |

---

## 2️⃣ 폴더 구조 (Double System 반영)
```
snapq/
 ├─ main_game_hub.py                 ← 첫 화면 (허브)
 ├─ pages/
 │   ├─ 02_MockTest_Training_Guide.py
 │   ├─ 03_P7_Reading_Guide.py
 │   ├─ 04_P4_Listening_Guide.py
 │   ├─ 05_Grammar_Training_Guide.py
 │   ├─ 06_Vocab_Arena_Guide.py
 │   ├─ 07_Reward_System_Guide.py
 │   └─ 08_Report_Dashboard_Guide.py
 ├─ modules/
 │   ├─ 09_Student_Access_Guide.py
 │   ├─ 10_User_Progress_Guide.py
 │   └─ snapq_engine.py             ← 논문용 데이터 자동화 파이프라인
 └─ data/
     ├─ reading_passages.py
     ├─ vocab/
     ├─ mock_test_sets/
     ├─ audio/
     └─ reports/
```

---

## 3️⃣ 메인 허브 UI (01_v4.0 반영)
- 상단: 닉네임·포인트·배지·랭킹  
- 중앙: 주요 모듈 버튼  
  - 📘 독해전장 (P7)  
  - 🎧 리스닝전장 (P4)  
  - ⚙️ 문법 훈련소 (P5·P6)  
  - 💡 어휘 아레나  
  - 🧾 모의고사 존  
  - 📊 리포트 센터  
- 하단: 보상·쪽지·랭킹 패널  

> ⚡ **자동화 구조**: 학습 후 기록이 즉시 저장 → 다음날 자동 리포트 생성 → 포인트/배지 부여.

---

## 4️⃣ Double System 구조 요약
| 운영자 측면 | 연구자 측면 |
|--------------|--------------|
| 수강생 인증, 리포트, 보상 관리 | 데이터 수집, 변수 계산, 분석 |
| 월 단위 접근 자동화 | IRB/비식별 데이터 관리 |
| CSV 기반 사용자 관리 | Parquet 기반 연구데이터 생성 |
| PDF 리포트 생성 | Plotly 통계 시각화 |

---

## 5️⃣ 핵심 모듈 기능 요약

| 모듈 | 기능 | 논문 데이터 연계 |
|------|------|----------------|
| 02_MockTest_Training | 주 1회 모의고사, 자동 채점, 숙제 순위 | 실수율, 재도전율 |
| 03_P7_Reading_Guide | 2→5→8문장 독해, 13유형 랜덤 | RT, Accuracy |
| 04_P4_Listening_Guide | 2→3→3 리스닝, 속도조절 | RT, Correct Count |
| 05_Grammar_Training | Warm/Battle/Boss 단계형 문법 | ZeroClear, TimerMode |
| 06_Vocab_Arena | 문장 길이 기반 난이도(10~25단어) | WordLevel, ErrorType |
| 07_Reward_System | 자동 배지, 쿠폰, 포인트 지급 | RewardEvent, GrowthWeek |
| 08_Report_Dashboard | 자동 PDF/메일/쪽지 + Plotly 시각화 | ReportScore, GrowthRate |
| 09_Student_Access | 이름+전화번호 인증 / 월단위 접근 | AccessMonth, AuthLog |
| 10_User_Progress | 학습데이터 자동 저장 / 백업 | CSV+Parquet / StreakDays |

---

## 6️⃣ 데이터 자동화 루프
```
[이름+전화 인증] 
   ↓
[학습 활동 로그 기록] 
   ↓
[매일 리포트 생성]
   ↓
[보상·배지 자동 지급]
   ↓
[연구 데이터 백업 (Parquet)]
```

---

## 7️⃣ 보상 시스템 (Double Reward Loop)
- **자동 추첨 비율:** 참여자 대비 5% (1명 이상 보장)
- **중복 방지:** 7일 쿨타임 (Anti-Repeat Rule)
- **보상 발송:** 시리얼 쿠폰 자동 생성 → 쪽지 발송
- **누적 배지:** 5세트 클리어 시 랭킹 상승
- **리워드 데이터:** `reward_events`, `rank_position` 자동 기록

---

## 8️⃣ 논문용 변수 사전 (Research Variables)
| 변수명 | 설명 | 활용 |
|--------|------|------|
| acc_overall | 전체 정답률 | 성취도 분석 |
| rt_median | 반응시간 중앙값 | 속도·효율성 |
| zero_clear | –0개 달성 여부 | 집중도 |
| streak_days | 연속 학습일 | 지속성 |
| growth_week | 주간 성장률 | 감각적 향상 |
| time_on_task | 총 학습시간 | 몰입도 |
| reward_events | 보상 획득 수 | 동기 변수 |

---

## 9️⃣ 리포트·시각화 (08_v3.0 연동)
- 일간/주간/월간 자동 PDF 생성  
- 이메일·쪽지·Plotly 시각화 동시 출력  
- CSV(운영용) + Parquet(연구용) 이중 저장  
- IRB 기준의 데이터 수집 및 폐기 루틴 명시  

---

## 🔟 버전 기록
| 버전 | 날짜 | 주요 내용 |
|------|------|-----------|
| v1.0 | 2025-10-31 | 최초 통합 구조 |
| **v2.0** | **2025-11-01** | **Double System 기반 재설계 + 02~10 모듈 완전 통합** |

---

📥 **다운로드:**  
👉 [00_SnapQ_Master_Guide_v2.0.md](sandbox:/mnt/data/00_SnapQ_Master_Guide_v2.0.md)

---

**설명:**  
이 문서는 전체 플랫폼의 핵심 흐름을 집약한 ‘운영+연구 통합형 마스터 가이드’입니다.  
- 🎓 논문용 설계서(`SnapQ_Research_Engine_Guide_v1.0`)와 완전 호환  
- ⚙️ 실제 학원 운영용 시스템 코드 구조 반영  
- 📊 IRB·리포트·보상·데이터 자동화 루프 포함
