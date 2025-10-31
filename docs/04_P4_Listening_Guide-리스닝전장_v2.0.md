# 📘 04_P4_Listening_Guide-리스닝전장_v2.0
> **버전:** v2.0  
> **작성일:** 2025-10-31  
> **핵심 업그레이드:** 랜덤 순환형 리스닝 전장 + 문제유형 11종 + 속도조절 + 배지 시스템 완전 통합  

---

## 🎯 1) 콘셉트 개요

| 항목 | 내용 |
|------|------|
| **모드 이름** | 🎧 **Listening Battlefield (리스닝 전장)** |
| **기반 데이터** | P7 Passage 전체 (8문장 구조) |
| **플레이 흐름** | ① 2문장 듣기 → 문제1 / ② 3문장 듣기 → 문제2 / ③ 3문장 듣기 → 문제3 |
| **출제 방식** | 11유형 중 랜덤 출제 |
| **순환 구조** | 광고 → 기사 → 메모 → 정보문 → 이메일 → 문자 → 양식 (랜덤 순서 순환) |
| **재생 기능** | 반복 듣기 가능 (Phase별) |
| **속도 조절** | 0.9×, 1.0×, 1.1×, 1.2×, 1.3× 선택 가능 |
| **보상 구조** | 5세트 연속 –0개 클리어 시 배지 1개, 5배지마다 칭호 업그레이드 |

---

## 🧩 2) 문제 유형 (11가지 랜덤 출제)

| 번호 | 유형 | 예시 질문 |
|------|------|-----------|
| 1 | Who is the speaker? | 남자의 직업이나 정체 파악 |
| 2 | What is the speaker mainly discussing? | 주요 주제 |
| 3 | What are the listeners instructed to do? | 청취자 행동 지시 내용 |
| 4 | What type of event is being held? | 행사/세미나 구분 |
| 5 | What is the topic of the talk? | 대화 주제 |
| 6 | What type of business does the speaker work for? | 회사 성격 |
| 7 | What type of product is being advertised? | 광고 상품 |
| 8 | Where most likely are the listeners? | 장소 추론 |
| 9 | Why is the speaker saying this? | 발화 의도 |
| 10 | What is mentioned about [고유명사]? | 특정 이름·단체 언급 내용 |
| 11 | What is suggested about [고유명사]? | 추론형 문제 |

> ⚙️ 각 Phase마다 문제 1개씩 자동 선택 (Phase1–2–3 순으로 총 3문제)

---

## 🔊 3) 리스닝 플레이 흐름

| 단계 | 구성 | 학습자 행동 | 결과 |
|-------|--------|----------------|---------|
| **Phase 1** | 2문장 듣기 | 듣기 후 문제 1개 | 정답 시 Phase 2 해금 |
| **Phase 2** | 3문장 듣기 | 듣기 후 문제 1개 | 정답 시 Phase 3 해금 |
| **Phase 3** | 3문장 듣기 | 듣기 후 문제 1개 | 3문항 정답 시 전체 스크립트 공개 |

> 💬 “3문제 –0개 성공 시” → 영어 스크립트 + 한글 번역 + 단어 5개 + 정답 해석 자동 표시  

---

## ⚙️ 4) 학습 기능

| 기능 | 설명 |
|------|------|
| 🔁 **반복 듣기** | Phase별로 개별 반복 가능 |
| 🎚 **속도 조절** | 0.9×~1.3× (버튼 또는 슬라이더) |
| ⏱ **타이머 모드** | 제한시간 모드 ON/OFF 선택 |
| 📖 **스크립트 공개** | 3문항 정답 시 자동 표시 |
| 🧠 **단어 저장** | 스크립트 내 단어 클릭 시 ‘나의 단어 저장소’로 자동 전송 |

---

## 🧱 5) 문제·음성 데이터 구조

```python
LISTENING_PHASES = {
  "passage_id": {
    "phase1": {
      "audio": "phase1.mp3",
      "question": "Who is the speaker?",
      "choices": ["A", "B", "C", "D"],
      "answer": "C"
    },
    "phase2": {
      "audio": "phase2.mp3",
      "question": "What is the speaker mainly discussing?",
      "choices": ["A", "B", "C", "D"],
      "answer": "B"
    },
    "phase3": {
      "audio": "phase3.mp3",
      "question": "Where most likely are the listeners?",
      "choices": ["A", "B", "C", "D"],
      "answer": "A"
    },
    "scripts": {
      "english": ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"],
      "korean": ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8"]
    }
  }
}
```

---

## 🏆 6) 배지 & 칭호 시스템

| 조건 | 보상 |
|------|------|
| 5세트 연속 –0개 클리어 | “🎧 Listening Combo Badge” 1개 |
| 배지 5개 누적 | 칭호: Bronze Listener |
| 배지 10개 누적 | 칭호: Silver Listener |
| 배지 15개 누적 | 칭호: Gold Listener |
| 배지 20개 이상 | 칭호: Diamond Ear Master |

> 칭호는 메인 허브에서 “나의 프로필”에 표시됨  

---

## 🔁 7) 랜덤 순환 구조 예시

| 순서 | 지문 유형 | 예시 Phase 조합 |
|------|------------|----------------|
| 1 | 광고 (Promotion Rush) | Phase1~3 (8문장) |
| 2 | 기사 (Report Arena) | Phase1~3 |
| 3 | 메모 (Office Whisper) | Phase1~3 |
| 4 | 정보문 (Info Quest) | Phase1~3 |
| 5 | 이메일 (Mail Combat) | Phase1~3 |
| 6 | 문자 (Chat Battle) | Phase1~3 |
| 7 | 양식 (Form Mission) | Phase1~3 |
| → 반복 | 랜덤 순환 (유형 중복 없이 자동 배치) |

---

## 📊 8) 연구 데이터 활용

| 변수 | 설명 |
|------|------|
| accuracy_rate | 리스닝 정답률 |
| playback_speed | 청취 속도 선택 |
| replay_count | 반복 청취 횟수 |
| phase_time | 각 Phase별 소요 시간 |
| badge_count | 누적 배지 개수 |
| honor_title | 현재 칭호 |
| rotation_index | 순환 위치 |
| vocab_click | 단어 저장 클릭 수 |

> 💡 연구 주제 예시  
> “**속도 조절과 리스닝 정확도의 상관관계 분석**”  
> “**랜덤 순환형 듣기 노출이 청취 감각 유지에 미치는 효과**”

---

## 🧾 변경 이력

| 버전 | 날짜 | 주요 변경 내용 |
|------|------|----------------|
| v1.0 | 2025-10-31 | 초기 구조 (P7→TTS 변환) |
| **v2.0** | **2025-10-31** | **랜덤 순환형 + 문제유형 11종 + 배지·속도 시스템 완성** |
