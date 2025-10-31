# 🧠 10_User_Progress_Guide_v3.0 — 학습기록·데이터모델 (Double System)

> **목적:** 운영자는 학습 진행 상황을 자동 관리하고, 연구자는 데이터를 기반으로 학습 효과를 분석한다.

---

## 🧩 Double System 구조
```
[학습 활동] → [Response 로그] → [Metrics 업데이트] → [리포트·보상] → [논문 분석]
```

---

## 1️⃣ 핵심 테이블
| 테이블 | 역할 |
|--------|------|
| users | 이름·전화번호 해시·등록월·is_academy_user |
| sessions | 로그인·기기·시간대 |
| activities | 모듈별 활동(P7/P4/Grammar/Vocab/Mock) |
| responses | 정답/오답·RT·timer·zero_clear |
| rewards | 포인트·배지·쿠폰·발급이유 |
| reports | 리포트URL·기간·생성시각 |

---

## 2️⃣ 주요 변수
| 변수명 | 설명 | 활용 |
|--------|------|------|
| accuracy | 정답률(%) | 학습 효과 |
| rt_ms | 반응시간 | 감각 습득 |
| zero_clear | –0개 달성 여부 | 집중도 |
| growth_week | 주간 상승률 | 향상도 |
| vocab_level | 어휘 난이도 | 단계별 학습 |
| streak_days | 연속 학습일 | 지속성 |
| reward_events | 보상 이벤트 수 | 동기 부여 |

---

## 3️⃣ 이벤트 로그 예시
```json
{
  "user_id": "U123",
  "mode": "P7",
  "round_type": "Boss",
  "item_id": "P7-04521",
  "is_correct": true,
  "rt_ms": 13400,
  "timer_mode": "Fast",
  "zero_clear": false,
  "ts": "2025-11-01T12:40:15+09:00"
}
```

---

## 4️⃣ 저장 포맷
| 형식 | 대상 | 설명 |
|------|------|------|
| CSV | 운영자 | 간단 백업 |
| Parquet | 연구자 | 고속 분석용 |

---

## 5️⃣ 자동화
```python
def log_response(user, item, chosen, correct, rt_ms):
    save("responses", {...})
    update_metrics(user, correct, rt_ms)
    if user.zero_clear: issue_badge(user)
```
- 매일 자정: `parquet_export_job()` 실행 → 논문 분석용 백업 생성

---

## 6️⃣ 윤리·보안
- 전화번호는 해시 저장, 실명 미포함
- IRB: “비식별화 데이터만 사용” 명시

---

## 7️⃣ Double Output
| 관점 | 산출물 | 설명 |
|------|----------|------|
| 운영 | PDF 리포트 | 학원 관리용 |
| 연구 | Parquet 파일 | 논문 분석용 |

---

## 8️⃣ 변경 이력
- v3.0: Double System 구조 통합, 자동화 백업/윤리항목 추가
