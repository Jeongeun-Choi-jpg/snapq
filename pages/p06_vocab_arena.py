# pages/p05_vocab_arena.py
import streamlit as st, random
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="P5 Vocab", page_icon="💡", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="VOCA")
if (p := route_by_query()):
    st.switch_page(p)

st.header("💡 P5 — Vocab Arena (Rush!)")
st.caption("혼동어 4지선다 · 길이 난이도(10/15/20/25w)")

c1, c2 = st.columns(2)
with c1:
    level = st.selectbox("난이도", ["Lv1 (10w)","Lv2 (15w)","Lv3 (20w)","Lv4 (25w)"])
with c2:
    set_id = st.selectbox("세트", ["A","B","C","D"])

st.divider()
st.subheader("Round 1")

ITEMS = [
    ("The board asked the manager to provide a detailed ______ of the project’s expenses.",
     ["allocation","allegation","alleviation","allegiance"], 0),
    ("The city will ______ the park to include more seating areas and trees.",
     ["expand","expend","expose","expel"], 0),
    ("Employees must ______ their ID at the reception every morning.",
     ["present","prevent","preserve","preside"], 0),
]
q, choices, idx = random.choice(ITEMS)
st.write(q)
pick = st.radio("정답 선택", choices, index=None)
if st.button("제출", use_container_width=True):
    if pick is None:
        st.warning("정답을 선택하세요.")
    elif choices.index(pick) == idx:
        st.success("정답! (데모)")
    else:
        st.error("오답! (데모) — 무기고 적재 예정")
