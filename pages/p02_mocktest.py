import streamlit as st
import json
import os

from modules.progress_logger import (
    record_first_attempt, record_second_attempt,
    is_homework_done, mark_homework_done
)

st.set_page_config(page_title="SnapQ Mock Test", layout="centered")

st.header("🧾 SnapQ 모의고사 존 (클릭 선택형)")
st.caption("1️⃣ 첫 시도: 4구간 오답 개수만 표시  |  2️⃣ 재도전: 선택 구간 문항별 정오 표시 + 개선 기록")

# 파일 경로
json_path = os.path.join("data", "mock_tests", "toeic_demo.json")

if not os.path.exists(json_path):
    st.error("⚠️ 모의고사 세트를 찾을 수 없습니다.")
    st.stop()

with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

answers = data["questions"]

# 섹션 정의(101-200 기준)
sections = {
    "101-130": [str(i) for i in range(101, 131)],
    "131-147": [str(i) for i in range(131, 148)],
    "148-175": [str(i) for i in range(148, 176)],
    "176-200": [str(i) for i in range(176, 201)]
}

st.divider()
student_name = st.text_input("👤 이름을 입력하세요", "").strip()
if not student_name:
    st.warning("이름을 입력해야 기록이 저장됩니다.")
    st.stop()

st.divider()
mode = st.radio("📚 시도 선택", ["1️⃣ 첫 시도 (통계만)", "2️⃣ 재도전 (정답 공개)"])

selected_section = None
if mode == "2️⃣ 재도전 (정답 공개)":
    selected_section = st.selectbox("다시 풀 파트를 선택하세요", list(sections.keys()))

st.divider()
st.markdown("### ✏️ 정답 선택 (클릭하세요)")

# 공통 옵션
choice_options = ["", "A", "B", "C", "D"]  # 맨 앞 공백은 '미선택'
user_answers = {}

def answer_key(name: str, q: str, suffix: str) -> str:
    # Streamlit 위젯 key 고유화
    return f"{name}__{q}__{suffix}"

if mode == "1️⃣ 첫 시도 (통계만)":
    # 섹션별 접기/펼치기로 입력 피로도 감소
    for sec, q_nums in sections.items():
        with st.expander(f"📘 {sec} 구간 입력하기", expanded=False):
            # 빠른 채우기(선택지 동일 적용) 유틸
            fill_col1, fill_col2 = st.columns([1, 3])
            with fill_col1:
                bulk = st.selectbox("빠른 채우기", choice_options, key=f"{sec}_bulk")
            with fill_col2:
                if bulk:
                    st.info(f"'{sec}' 구간을 임시로 '{bulk}'로 채운 후 개별 수정하세요.")

            for q in q_nums:
                if q in answers:
                    default_val = bulk if bulk else ""
                    user_answers[q] = st.radio(
                        f"{q}번",
                        choice_options,
                        index=choice_options.index(default_val) if default_val in choice_options else 0,
                        horizontal=True,
                        key=answer_key(student_name, q, "first")
                    )

elif mode == "2️⃣ 재도전 (정답 공개)":
    if selected_section:
        with st.expander(f"📘 {selected_section} 구간 입력하기", expanded=True):
            bulk = st.selectbox("빠른 채우기", choice_options, key=f"{selected_section}_bulk2")
            for q in sections[selected_section]:
                if q in answers:
                    default_val = bulk if bulk else ""
                    user_answers[q] = st.radio(
                        f"{q}번",
                        choice_options,
                        index=choice_options.index(default_val) if default_val in choice_options else 0,
                        horizontal=True,
                        key=answer_key(student_name, q, "second")
                    )

# -----------------------
# 채점 로직
# -----------------------
if st.button("✅ 채점하기"):
    if mode == "1️⃣ 첫 시도 (통계만)":
        result_summary = {}
        for sec, q_nums in sections.items():
            total = 0
            wrong = 0
            for q in q_nums:
                if q in answers:
                    total += 1
                    user_pick = (user_answers.get(q) or "").upper()
                    if user_pick == "" or user_pick != answers[q]:
                        wrong += 1
            result_summary[sec] = {"total": total, "wrong": wrong}

        st.subheader("📊 첫 시도 결과")
        for sec, stats in result_summary.items():
            st.write(f"{sec} → ❌ {stats['wrong']}개 오답 (총 {stats['total']}문항)")

        # ⬇️ 저장
        record_first_attempt(student_name, result_summary)
        st.success("✔️ 1차 결과가 저장되었습니다. (이제 2️⃣ 재도전을 진행하세요)")

    elif mode == "2️⃣ 재도전 (정답 공개)":
        if not selected_section:
            st.warning("다시 풀 파트를 먼저 선택하세요.")
            st.stop()

        correct = 0
        total = len(sections[selected_section])

        st.subheader(f"📘 {selected_section} 구간 채점 결과")
        for q in sections[selected_section]:
            if q not in answers:
                continue
            user_pick = (user_answers.get(q) or "").upper()
            correct_answer = answers[q]
            if user_pick == correct_answer:
                correct += 1
                st.success(f"{q}번 정답 ✅ ({correct_answer})")
            else:
                st.error(f"{q}번 오답 ❌ (정답: {correct_answer})")

        st.divider()
        st.subheader(f"🎯 이번 구간 점수: {correct} / {total}")
        st.progress(correct / total if total else 0)

        # ⬇️ 저장
        record_second_attempt(student_name, selected_section, correct, total)

        # 숙제 완료 체크(1차 + 2차 중 하나 이상 있으면 완료)
        mark_homework_done(student_name)
        if is_homework_done(student_name):
            st.success("🏁 주간 숙제 완료로 기록되었습니다! (리더보드에 반영)")
        else:
            st.info("ℹ️ 아직 1차 결과가 없거나 저장되지 않았습니다.")
