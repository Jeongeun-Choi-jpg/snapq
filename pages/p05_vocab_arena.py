# pages/p05_vocab_arena.py
import streamlit as st
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="P5 Vocab", page_icon="💡", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="p5v")
target = route_by_query()
if target:
    st.switch_page(target)

st.title("💡 어휘 아레나 (P5 VOCA)")
st.caption("혼동어 중심 4지선다 · 문장 길이 난이도(10/15/20/25단어) · 시간폭탄(추가 예정)")

c1, c2 = st.columns(2)
with c1:
    level = st.selectbox("난이도(문장 길이 기준)", ["Lv1 (약 10w)", "Lv2 (약 15w)", "Lv3 (약 20w)", "Lv4 (약 25w)"])
with c2:
    set_id = st.selectbox("세트 선택", ["Set A", "Set B", "Set C", "Set D"])

st.divider()
st.subheader("Round 1 (Demo)")

question = "The board asked the manager to provide a detailed ______ of the project’s expenses."
options = ["allocation", "allegation", "alleviation", "allegiance"]

st.write("• 문항:")
st.write(question)
ans = st.radio("정답을 고르세요", options, index=None, key="p5v_q1")

if st.button("제출", use_container_width=True):
    if ans is None:
        st.warning("정답을 선택해주세요.")
    elif ans == "allocation":
        st.success("정답! (데모) — 기록 저장/리워드 연동은 추후 활성화")
    else:
        st.error("오답! (데모) — 무기고에 자동 저장 예정")
        st.info("무기고(비밀무기 리스트)에 단어가 적재되는 흐름은 리워드/진행도 엔진과 연동됩니다.")

st.page_link("pages/z99_docs_center.py", label="📘 VOCA 가이드 열기", use_container_width=True)
