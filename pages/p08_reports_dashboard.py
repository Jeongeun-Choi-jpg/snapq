import streamlit as st
from modules.progress_logger import build_leaderboard, student_weak_sections

st.set_page_config(page_title="SnapQ Reports", layout="wide")

st.header("📊 리포트 대시보드")
st.caption("숙제 완료 순위와 약한 구간·개선도 요약을 확인합니다.")

st.subheader("🏆 숙제 완료 리더보드")
lb = build_leaderboard()
if not lb:
    st.info("아직 숙제 완료로 기록된 학생이 없습니다.")
else:
    for rank, (name, done_at, improvement) in enumerate(lb, start=1):
        st.write(f"**{rank}위** — {name} | 완료시각: {done_at} | 개선문항 합계: +{improvement}")

st.divider()
st.subheader("🧭 개인 약한 구간 탐색")
student = st.text_input("이름을 입력하세요", "").strip()
if student:
    weak = student_weak_sections(student)
    if not weak:
        st.warning("기록이 없습니다.")
    else:
        for sec, wrong, total in weak:
            st.write(f"- {student} | {sec}: 오답 {wrong}/{total}")
