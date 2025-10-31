# 🎮 07_Reward_System_Guide-포인트·배지·랭킹·보상 시스템_v2.1
> **버전:** v2.1  
> **작성일:** 2025-10-31  
> **핵심:** **완전 자동화(Autopilot)** 리워드 엔진 — *운영자는 확인만!*  
> (리워드 비율 가이드 + 중복 방지 로직 + 쿠폰 자동 발송 알고리즘 + 시리얼 생성기 + 데이터 흐름 구조도)

---

## 🌟 1) 시스템 개요 (Autopilot Reward Engine)
SnapQ는 **학습-포인트-배지-랭킹-보상**이 모두 자동으로 순환하는 구조입니다.  
운영자는 **대시보드에서 승인/검수만 가끔** 하면 됩니다.

- **핵심 자동화 파이프라인:**  
  1) 활동 로그 수집 → 2) 스코어 계산 → 3) 랭킹 산출 → 4) **보상 대상 자동선정**  
  → 5) **쿠폰 시리얼 자동 발급** → 6) **쪽지 발송** → 7) 로그/영수증 저장

---

## ⚡ 2) 포인트 구조 (요약)
| 활동 | 조건 | 포인트 |
|------|------|---------|
| P7 독해전장 Phase3 –0개 | 실전 완벽 정답 | +100P |
| P4 리스닝전장 1세트 –0개 | 듣기 완벽 정답 | +80P |
| 문법존 한 구역 MASTER | Boss Round 클리어 | +200P |
| 모의고사 100문항 –0개 | Full Test Clear | +300P |
| 어휘전장 30문항 –0개 | Lv4 완벽 클리어 | +150P |
| 하루 로그인 | 일일 접속 보너스 | +20P |
| 5일 연속 학습 | Streak Bonus | +100P |

> 포인트는 “학습시간 + 정확도 + 난이도” 가중치를 반영.

---

## ☕ 3) SnapQ **리워드 비율 가이드** (참여자 대비 쿠폰 지급비율)
| 참여자 수 | **추천 지급 비율** | 일일 지급 수량(예시) | 비고 |
|-----------|--------------------|-----------------------|------|
| ~30명 | **5% (최소 1명)** | 1명 | ‘행운의 1인’ 보장 |
| 31~100명 | **3~4%** | 2~4명 | 체감 기회 유지 |
| 101~300명 | **2~3%** | 3~8명 | 랭킹/성장형 보상 병행 |
| 301~1000명 | **1.5~2%** | 5~20명 | 일간 1% + 주간 1% |
| 1000명~ | **1% 고정 + 주간 성장형 추가** | 10명+ | 대규모 확률형 적합 |

> **권장 운영안 (100~150명 기준)**: **일간 2% + 주간 1% ≈ 총 3%** 수준.  
> 비용 가시성 + 동기 최대화의 균형.

---

## 🛡 4) “중복 방지 로직 (Anti-Repeat Rule)”
- **원칙 1 — 7일 쿨타임:** 동일 학습자는 **7일 이내 중복 수상 불가**  
- **원칙 2 — Reward Shift:** 동일 주간 2회 이상 당첨 시, **두 번째 보상은 차순위자에게 이동**  
- **원칙 3 — Monthly Reset:** 매월 1일 **쿨타임/추첨 이력 초기화**  
- **원칙 4 — 월간 보상 예외:** 월간 1위(누적 포인트)는 **반복 수상 가능** (실력 보상 성격)  
- **선택 옵션:** *Fresh Face Bonus* (첫 수상자 확률 1.2×), *Under-dog Boost* (하위 30% 확률 +15%)

---

## 🤖 5) Starbucks **Reward Automation** (쿠폰 자동 발송 + 시리얼 생성기)

### 5.1 데이터 스키마(요약)
```yaml
users:
  - user_id, nickname, email, join_date, last_reward_at, total_points, weekly_growth

activity_logs:
  - user_id, mode(P7/P4/Grammar/Vocab/Mock), score, correct_rate, duration, ts

daily_rankings:
  - date, user_id, day_points, accuracy, t_solved, rank

weekly_growth_board:
  - week, user_id, growth_delta, accuracy_avg, rank

reward_issuance:
  - reward_id, date, type(Daily/Weekly/Monthly), user_id, serial_id, status(sent|fail), ts

serial_pool:
  - serial_id, vendor(Starbucks), code, expiry, is_used, issued_to, issued_at
```

### 5.2 **일간 자동 추첨 의사코드**
```python
def daily_reward_job(date):
    participants = get_active_users(date)
    ratio = get_reward_ratio(participants)     # 위 표 가이드 기반 (ex. 2%)
    n_rewards = max(1, round(len(participants) * ratio))

    eligible = [u for u in participants if not in_cooldown(u, days=7)]
    scored = score_today(eligible)             # 포인트 + 정확도 + 시간 가중치
    winners = pick_top(scored, n=n_rewards)    # 동점 시 풀이시간 짧은 순

    for w in winners:
        serial = fetch_unused_serial("Starbucks")
        send_dm_coupon(w.user_id, serial.code, expiry=serial.expiry)
        log_reward(date, "Daily", w.user_id, serial.serial_id)
        set_cooldown(w.user_id, days=7)
```

### 5.3 **주간 성장형 보상(Improver) 의사코드**
```python
def weekly_improver_job(week):
    candidates = calc_weekly_growth(week)      # 전주 대비 정답률/점수 상승폭
    topN = 3                                   # 운영자가 조정 가능
    winners = apply_fairness_filters(candidates, topN)
    for w in winners:
        serial = fetch_unused_serial("Starbucks")
        send_dm_coupon(w.user_id, serial.code, expiry=serial.expiry)
        log_reward(week_end_date(week), "Weekly", w.user_id, serial.serial_id)
        set_cooldown(w.user_id, days=7)
```

### 5.4 **시리얼 생성기 & 재고 관리**
```python
import secrets, string

def generate_serial(prefix="SB", year=2025, length=8):
    alphabet = string.ascii_uppercase + string.digits
    body = "".join(secrets.choice(alphabet) for _ in range(length))
    return f"{prefix}-{year}-{body}"

def preload_serial_pool(vendor, count=500, expiry="2026-12-31"):
    for _ in range(count):
        code = generate_serial()
        save_serial(vendor, code, expiry)

def fetch_unused_serial(vendor):
    serial = db.serial_pool.find_one({"vendor": vendor, "is_used": False})
    if not serial:
        alert_admin("Serial pool empty! Please reload.")
        raise RuntimeError("No serial available")
    db.serial_pool.update_one({"serial_id": serial["serial_id"]}, {"$set": {"is_used": True}})
    return serial
```

### 5.5 **쪽지 발송(DM) 포맷**
```
🎉 축하합니다, {nickname}님!
오늘의 SnapQ 보상으로 ☕ 스타벅스 아메리카노 쿠폰을 받으셨습니다.
시리얼: {SERIAL_CODE}
유효기간: {EXPIRY}
※ 본 코드는 1회용이며, 양도는 자제 부탁드려요.
```

---

## 🔁 6) **운영 주기 & 크론 스케줄**
- **일간 작업:** `daily_reward_job` — 매일 22:00 실행  
  `0 22 * * *  snapq-reward daily`
- **주간 작업:** `weekly_improver_job` — 매주 일요일 21:00 실행  
  `0 21 * * SUN  snapq-reward weekly`
- **월간 초기화:** `monthly_reset_job` — 매월 1일 03:00 실행  
  `0 3 1 * *  snapq-reward monthly-reset`

---

## 🔒 7) **중복 방지 & 공정성 필터** (상세)
```python
def in_cooldown(user, days=7):
    return (today() - user.last_reward_at).days < days

def apply_fairness_filters(candidates, topN):
    # 1) 최근 7일 수상자 제거
    cand = [c for c in candidates if not in_cooldown(c.user, 7)]
    # 2) Fresh Face 가중치
    cand = weight_boost_new_faces(cand, factor=1.2)
    # 3) Under-dog Boost (하위 30%)
    cand = weight_boost_underdogs(cand, factor=1.15)
    # 4) 상위 10% 3회 연속 유지자는 일간 추첨 제외(선택)
    cand = exclude_chronic_tops(cand, top_percent=10, streak=3)
    return pick_weighted(cand, n=topN)
```

---

## 🗺 8) **데이터 흐름 구조도 (ASCII)**

```
[User Actions]
   │ (독해/리스닝/문법/보카/모의고사)
   ▼
[Activity Logs] ──▶ [Scoring Engine] ──▶ [Daily/Weekly Ranking]
                                         │
                                         ▼
                                [Fairness Filters]
                                         │
                                         ▼
                             [Winner Selector (Ratio)]
                                         │
                                         ▼
                               [Serial Pool Manager]
                                         │
                                         ▼
                      [DM Sender] ──▶ 사용자 쪽지/이메일 발송
                                         │
                                         ▼
                          [Reward Ledger + Admin Dashboard]
```

---

## 📊 9) **관리자 대시보드 (확인만!)**
- **오늘 지급/오류**: 성공/실패 건수, 재발송 버튼
- **시리얼 재고**: 잔여 수량, 임박 만료 알림
- **일/주/월 랭킹**: 닉네임·포인트·성장률 시각화
- **감사 로그**: 보상 발송 이력(누가, 언제, 무엇을)

---

## ✅ 10) 보안 · 개인정보 · 감수 가이드
- 닉네임 공개 원칙, 실명 노출 금지
- 시리얼 코드는 **서버 측 단방향 저장(토큰화)** 권장
- DM 발송 실패시 **자동 재시도(최대 3회)** + 관리자 알림
- 월 1회 **감사 리포트(PDF)** 자동 생성

---

## 🧾 변경 이력
| 버전 | 날짜 | 주요 내용 |
|------|------|-----------|
| v2.0 | 2025-10-31 | 기본 리워드/랭킹/보상 구조 |
| **v2.1** | **2025-10-31** | **리워드 비율 가이드 + Anti-Repeat + 자동 발송 알고리즘 + 시리얼 생성기 + 데이터 흐름도 + 크론 스케줄** |

---

📥 **파일명:** `07_Reward_System_Guide_v2.1.md`
