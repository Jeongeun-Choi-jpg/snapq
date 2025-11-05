# pages/p00_club_gate.py
from __future__ import annotations
import streamlit as st
from ui_mobile import ui

st.set_page_config(page_title="SnapQ • Club Gate", page_icon="🔒", layout="centered",
                   initial_sidebar_state="collapsed")
ui.inject_base_css()
ui.top_nav(active="club")
ui.page_header("🔒", "Mocktest Club — Members Only", "매월 해커스 최정은 모의고사반 전용 공간")

st.info("담임 선생님이 공지한 **클럽 코드**를 입력하세요.")

code = st.text_input("Club Code", placeholder="예) HACKERS-TOEIC-2025", type="password")
if st.button("입장", use_container_width=True):
    if code.strip().upper() in {"HACKERS-TOEIC-2025", "SNAPQ-CLUB"}:
        st.session_state["club_ok"] = True
        st.success("인증 완료! 전용 메뉴가 열렸습니다.")
    else:
        st.error("코드가 올바르지 않습니다.")

if st.session_state.get("club_ok"):
    st.markdown("### ✅ 멤버 전용 메뉴")
    st.button("모의고사 리허설(비공개)", use_container_width=True)
    st.button("스코어 랩(개인 기록 분석)", use_container_width=True)
    st.button("자료실(다운로드)", use_container_width=True)
else:
    st.caption("※ 접근 권한이 없으면 메뉴가 보이지 않습니다.")
