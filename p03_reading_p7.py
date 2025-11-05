# pages/p03_reading_p7.py
import streamlit as st, random
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="P7 Battlefield", page_icon="📖", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="P7")
if (p := route_by_query()):
    st.switch_page(p)

st.header("📖 TOEIC P7 — Reading Battlefield")
st.caption("Phase 1 → 2 → 3. Clear all to unlock translation.")

# ----- 데모용 자료 (임시) -----
PASSAGES = {
    "Advertisement": "Our spring promotion launches next Monday with bundle pricing. Customers who subscribe this week will receive a 15% discount.",
    "Notice": "The cafeteria will be closed on Friday for equipment maintenance. Please use the food court on the second floor.",
    "Email": "Thank you for your interest in the workshop. Please confirm your attendance by Wednesday so we can finalize the headcount.",
}
QSETS = [
    ("Who is writing to whom, and why?",
     ["A sales representative writing to clients to promote a new product.",
      "A teacher writing to students to explain a class assignment.",
      "A government officer writing to citizens to provide safety information.",
      "A customer writing to a company to request a refund.",
      "A manager writing to employees to announce a schedule change."],
     0),
    ("When will the event take place?", ["Mon", "Tue", "Wed", "Fri"], 0),
    ("Which of the following is NOT mentioned?", ["Venue", "Fee", "Deadline", "Dress code"], 3),
]

# ----- 좌측 컨트롤 -----
colA, colB = st.columns([2,1])
with colA:
    text_type = st.selectbox("Text Type", list(PASSAGES.keys()))
with colB:
    pace = st.selectbox("⏱ Pace (seconds)", ["60s","45s","30s"])

st.progress(0.33, text="Phase 1/3")

# 본문
st.subheader("📰 Passage")
st.write(PASSAGES[text_type])

# ---- Phase 1
st.markdown("---")
st.subheader("❓ Who is writing to whom, and why?")
ans1 = st.radio("Select one", QSETS[0][1], index=None, key="p7_q1")
c1, c2 = st.columns(2)
if c1.button("Submit", use_container_width=True):
    if ans1 is None:
        st.warning("Select one.")
    elif QSETS[0][1].index(ans1) == QSETS[0][2]:
        st.success("Correct. Phase 2 unlocked!")
        st.progress(0.66, text="Phase 2/3")
        st.session_state["p7_unlock2"] = True
    else:
        st.error("Try again! (데모)")
c2.button("Stop", use_container_width=True)

# ---- Phase 2
if st.session_state.get("p7_unlock2"):
    st.markdown("---")
    st.subheader("🧩 Phase 2 — Detail")
    ans2 = st.radio("According to the text, when will the promotion start?", QSETS[1][1], index=None, key="p7_q2")
    if st.button("Submit Phase 2", use_container_width=True, key="p7_btn2"):
        if ans2 and QSETS[1][1].index(ans2) == QSETS[1][2]:
            st.success("Correct. Phase 3 unlocked!")
            st.progress(1.0, text="Phase 3/3")
            st.session_state["p7_unlock3"] = True
        else:
            st.error("Not quite. (데모)")

# ---- Phase 3
if st.session_state.get("p7_unlock3"):
    st.markdown("---")
    st.subheader("🏁 Phase 3 — Inference/NOT")
    ans3 = st.radio("Which is NOT mentioned?", QSETS[2][1], index=None, key="p7_q3")
    if st.button("Finish", use_container_width=True, key="p7_btn3"):
        if ans3 and QSETS[2][1].index(ans3) == QSETS[2][2]:
            st.success("3/3 Clear! — Translation unlocked (데모)")
            st.info("번역: 다음 주 월요일부터 프로모션이 시작되며, 이번 주 구독 고객에게 15% 할인을 제공합니다.")
        else:
            st.error("Almost there. (데모)")
