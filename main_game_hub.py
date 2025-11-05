# main_game_hub.py
import streamlit as st
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="SnapQ Arena — Hub", page_icon="🔥", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="hub")
if (p := route_by_query()):
    st.switch_page(p)

st.title("🔥 SnapQ Arena — Main Hub")
st.caption("틀린 문제를 무기로 바꿔라 · PC방보다 재밌는 훈련장")

col1, col2 = st.columns(2)
with col1:
    st.markdown("#### 훈련장")
    st.page_link("pages/p03_reading_p7.py", label="📖 미션 돌입: 독해 전장 (P7)", use_container_width=True)
    st.page_link("pages/p04_listening_p4.py", label="🎧 미션 돌입: 리스닝 전장 (P4)", use_container_width=True)
    st.page_link("pages/p05_vocab_arena.py", label="💡 어휘 아레나 — Rush!", use_container_width=True)
with col2:
    st.markdown("#### 랩/클럽")
    st.page_link("pages/p05_grammar_p5.py", label="⚙️ 문법 공방 — Combo!", use_container_width=True)
    st.page_link("pages/p02_mocktest.py", label="🧾 모의고사 클럽 — Arena", use_container_width=True)
    st.page_link("pages/p08_reports_dashboard.py", label="📊 리포트 센터 — 분석실", use_container_width=True)

st.divider()
st.markdown("#### 📚 작전 지령실")
st.page_link("pages/z99_docs_center.py", label="📖 지령서(가이드) 열기", use_container_width=True)
