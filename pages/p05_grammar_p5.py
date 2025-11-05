# pages/p05_grammar_p5.py
import streamlit as st
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="P5 Grammar", page_icon="⚙️", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="grammar")
target = route_by_query()
if target:
    st.switch_page(target)

st.title("⚙️ 문법 공방 (P5 Grammar)")
st.caption("Warm → Battle → Boss 단계 / 시간폭탄(추가 예정)")

col1, col2 = st.columns(2)
with col1:
    theme = st.selectbox("테마", ["접속부사", "관계사", "시제/수일치", "분사/부사절", "전치사"])
with col2:
    difficulty = st.selectbox("난이도", ["하", "중", "상"])

st.divider()
st.subheader("Warm-up (Demo)")

q = "_____ you have any questions, please contact the HR office before Friday."
opts = ["Unless", "Despite", "Although", "Since"]
ans = st.radio("정답을 고르세요", opts, index=None, key="p5g_q1")
explain_box = st.empty()

if st.button("제출", use_container_width=True):
    if ans is None:
        st.warning("정답을 선택해주세요.")
    elif ans == "If" or ans == "Unless":
        st.success("정답 처리(데모). 실제 세트에서는 보기/정답 로드됩니다.")
        explain_box.info("해설(데모): 조건절에는 접속사 If/Unless가 자연스럽습니다. 실전 세트에서는 정확한 보기·정답이 로드됩니다.")
    else:
        st.error("오답(데모). 무기고에 저장 예정.")
        explain_box.info("해설(데모): 접속부사/부사절 vs 조건접속사 구분.")

st.page_link("pages/z99_docs_center.py", label="📘 문법 훈련소 가이드 열기", use_container_width=True)
