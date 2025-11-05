# 📘 03_P7_Reading_Guide — TOEIC P7 Battlefield (SnapQ Integrated)
> **Version:** v4.0  
> **Date:** 2025-11-02 (KST)  
> **Purpose:** Unified design for SnapQ’s TOEIC P7 reading system (Phases 1–3).  
> **Includes:** Phase 1 fixed question + Phase 2–3 standard question types (#2 · #3 · #9) + code-ready templates.

---

## ⚙️ Phase Overview (SnapQ 구조 요약)

| Phase | 문장 수 | 주요 유형 | 난이도 | 목표 |
|:------|:--------|:----------|:--------|:------|
| **Phase 1** | 2 sentences | Who is writing to whom, and why? *(고정)* | ⭐ Basic | 관계·의도 파악 |
| **Phase 2** | +3 (= 5 sentences) | Detail · Inference · Not Mentioned | ⚡ Intermediate | 세부 정보·추론 |
| **Phase 3** | +3 (= 8 sentences) | Detail · Inference · Not Mentioned | 🔥 Advanced | 종합 추론·오답구별 |

---

## 🧭 Phase 1 — Fixed Question (Who–Whom–Why)

> **❓ Who is writing to whom, and why?**

Phase 1 always asks the **writer–audience–purpose** triad in concise TOEIC P7 style.

### ✅ Standard Answer Choices (5)

| 선택지 | English Expression | Context Type |
|:--:|:--|:--|
| **A** | A manager writing to employees to announce a schedule change. | Internal notice |
| **B** | A customer writing to a company to request a refund. | Customer → Company inquiry |
| **C** | A teacher writing to students to explain a class assignment. | Educational notice |
| **D** | A sales representative writing to clients to promote a new product. | Sales / Promotion |
| **E** | A government officer writing to citizens to provide safety information. | Public information |

---

## 🎯 TOEIC P7 — Top 10 Question Types (English Templates)

| No | Type | Sample Question | Focus |
|----|------|-----------------|--------|
| 1 | **Main Purpose** | What is the main purpose of this message / article / notice? | Identify purpose or goal |
| 2 | **Detail Information** | According to the passage, when will the training session take place? | Confirm specific facts |
| 3 | **Inference / Implied Meaning** | What can be inferred about the speaker / company / customer? | Draw logical inference |
| 4 | **Vocabulary in Context** | The word *“acknowledge”* in paragraph 2 is closest in meaning to _____. | Lexical meaning |
| 5 | **Reference / Cohesion** | The word *“it”* in line 7 refers to _____. | Pronoun reference |
| 6 | **Sentence Insertion** | Where would the following sentence best fit in the passage? | Logical placement |
| 7 | **Cross-Passage Relationship** | What is the relationship between the two emails / articles? | Compare across texts |
| 8 | **Next Action / Recommendation** | What should the reader do next? | Required action |
| 9 | **Negative Fact / Not Mentioned** | Which of the following is NOT mentioned in the notice? | Find missing detail |
| 10 | **Tone / Writer’s Attitude** | What is the writer’s attitude toward the new policy? | Tone / attitude analysis |

---

## 🧩 SnapQ Integration Plan

| Phase | Description | Focus Types | Example Questions |
|:------|:-------------|:-------------|:------------------|
| **Phase 1** | 2-sentence intro | **Fixed:** Who is writing to whom, and why? | • A manager writing to employees to announce a schedule change. |
| **Phase 2** | 5-sentence detail | **#2 Detail · #3 Inference · #9 Not Mentioned** | • According to the passage, when is the meeting scheduled?<br>• What can be inferred about the customer?<br>• Which of the following is NOT mentioned in the notice? |
| **Phase 3** | 8-sentence advanced | **Same (#2 · #3 · #9)** with higher complexity | • According to the article, what must the reader do by Friday?<br>• What can be inferred about the manager’s opinion?<br>• Which statement is NOT true according to the text? |

---

## 🎮 Reading Battlefield Types (8)

| Category | Game Name | Real World Type | Focus |
|-----------|------------|-----------------|--------|
| **Promotion Rush** | Advertisement | 광고 / Event | Product value / offer |
| **Notice Strike** | Notice / Announcement | 공지 / 안내 | Date · Condition |
| **Office Whisper** | Memo | 내부 연락 | Team task · Request |
| **Info Quest** | Information | 안내문 | Facts · Procedure |
| **Mail Combat** | Email / Letter | 이메일 | Sender → Receiver purpose |
| **Report Arena** | Article / Report | 기사 | Logic · Flow |
| **Chat Battle** | Text Messages | 문자 대화 | Context 추론 |
| **Form Mission** | Forms | 양식 문서 | Matching · Details |

---

## 🧱 Code Template — `reading_passages.py` (for all Phases)

```python
# reading_passages.py — unified template for SnapQ TOEIC P7

READING_TYPES = [
    "Promotion Rush", "Notice Strike", "Office Whisper", "Info Quest",
    "Mail Combat", "Report Arena", "Chat Battle", "Form Mission"
]
LEVELS = ["Lv1", "Lv2", "Lv3", "Lv4", "Lv5"]

PHASE1_FIXED = {
    "question": "Who is writing to whom, and why?",
    "options": [
        "A manager writing to employees to announce a schedule change.",
        "A customer writing to a company to request a refund.",
        "A teacher writing to students to explain a class assignment.",
        "A sales representative writing to clients to promote a new product.",
        "A government officer writing to citizens to provide safety information."
    ]
}

PHASE2_3_TYPES = {
    2: [  # Detail
        {"question": "According to the passage, when will the training session take place?"},
        {"question": "According to the notice, who must approve the request?"},
    ],
    3: [  # Inference
        {"question": "What can be inferred about the customer?"},
        {"question": "What can be inferred about the manager’s decision?"},
    ],
    9: [  # Not mentioned
        {"question": "Which of the following is NOT mentioned in the email?"},
        {"question": "Which statement is NOT true according to the article?"},
    ],
}

def choose_phase2_3_question():
    import random
    qtype = random.choice([2, 3, 9])
    return random.choice(PHASE2_3_TYPES[qtype])

# Example structure for one reading type × level
PASSAGES = {
    "Mail Combat": {
        "Lv1": {
            "sentences": [
                "... sentence 1 ...", "... sentence 2 ...", "... sentence 3 ...",
                "... sentence 4 ...", "... sentence 5 ...", "... sentence 6 ...",
                "... sentence 7 ...", "... sentence 8 ..."
            ],
            "translations": ["... 번역1 ...", "... 번역2 ...", "... 번역3 ...", "... 번역4 ...",
                             "... 번역5 ...", "... 번역6 ...", "... 번역7 ...", "... 번역8 ..."],
            "questions": [
                # Phase 1 (fixed)
                {
                    "stage": 2,
                    "question": PHASE1_FIXED["question"],
                    "options": PHASE1_FIXED["options"],
                    "answer": "A sales representative writing to clients to promote a new product."
                },
                # Phase 2 / 3 (random types #2 · #3 · #9)
                {
                    "stage": 5,
                    **choose_phase2_3_question()
                },
                {
                    "stage": 8,
                    **choose_phase2_3_question()
                }
            ]
        },
        # "Lv2": {...}, "Lv3": {...}
    },
    # Add more reading types...
}
```

---

## 🔧 Integration Notes (`p03_reading_p7.py`)
- **Phase 1:** always fixed to “Who is writing to whom, and why?”  
- **Phase 2 & 3:** randomly select among question types #2 · #3 · #9  
- Keep all stems, options, and answers in **English**  
- Each passage = 8 sentences + 8 translations + 3 questions  
- Phases render as 2 / 3 / 3 paragraphs (0.5 cm spacing)

---

## ✅ Quick Checklist
- [x] 8 reading types covered  
- [x] Phase 1 fixed question included  
- [x] Phase 2 · 3 use types #2 · #3 · #9  
- [x] English-only standardization maintained  
- [x] Code template verified for SnapQ integration  

---

## 🧾 Changelog
| Version | Date | Notes |
|----------|------|-------|
| **v3.1** | 2025-11-02 | Added Phase 1 fixed question and 5 English options |
| **v4.0** | 2025-11-02 | Unified Phase 1 + Phase 2–3 templates (#2, #3, #9) and SnapQ integration guide |
