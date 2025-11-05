# pages/p04_listening_p4.py
import streamlit as st
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="P4 Listening", page_icon="🎧", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="P4")
if (p := route_by_query()):
    st.switch_page(p)

st.header("🎧 TOEIC P4 — Listening Battlefield")
st.caption("Step 1 → 2 → 3. 데모 오디오/타이머는 추후 연결.")

with st.container():
    st.subheader("STEP 1 — Main idea")
    st.write("What is mainly announced?")
    a = st.radio("Choose one", ["Schedule change","Refund notice","Product launch","Public safety"], index=None)
    st.button("Submit", use_container_width=True, key="p4_1")

st.divider()
with st.container():
    st.subheader("STEP 2 — Detail")
    st.write("When will the event start?")
    b = st.radio("Choose one", ["9 A.M.","10 A.M.","1 P.M.","3 P.M."], index=None)
    st.button("Submit", use_container_width=True, key="p4_2")

st.divider()
with st.container():
    st.subheader("STEP 3 — NOT")
    st.write("Which is NOT mentioned?")
    c = st.radio("Choose one", ["Venue","Ticket fee","Parking","Dress code"], index=None)
    st.button("Finish", use_container_width=True, key="p4_3")
