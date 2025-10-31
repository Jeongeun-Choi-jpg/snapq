# pages/p09_inbox.py
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import streamlit as st
from modules.notifier import get_inbox, mark_all_read

st.set_page_config(page_title="📬 쪽지함 | SnapQ", page_icon="📬", layout="centered")

st.title("📬 쪽지함")
st.caption("리워드/배지/시스템 알림을 확인하세요.")

# 세션 사용자
with st.expander("ℹ️ 사용자 확인(없으면 입력)", expanded=False):
    col1, col2, col3 = st.columns([1,1,1])
    with col1:
        if "user_id" not in st.session_state:
            st.session_state["user_id"] = st.text_input("User ID", value="", placeholder="예) s2025_jeong")
        else:
            st.text_input("User ID", value=st.session_state["user_id"], disabled=True)
    with col2:
        if "display_name" not in st.session_state:
            st.session_state["display_name"] = st.text_input("Display Name", value="", placeholder="예) 정은쌤")
        else:
            st.text_input("Display Name", value=st.session_state["display_name"], disabled=True)
    with col3:
        st.write("")
        st.write("")
        if st.button("세션 저장/확인"):
            st.success("세션 상태가 준비되었습니다.")

uid = st.session_state.get("user_id","").strip()
if not uid:
    st.warning("User ID가 없습니다. 상단에서 입력하거나 로그인 후 다시 방문하세요.")
    st.stop()

tabs = st.tabs(["모두", "안읽음만"])
all_msgs = get_inbox(uid, unread_only=False)
unread_msgs = [m for m in all_msgs if not m.get("read")]

with tabs[0]:
    if not all_msgs:
        st.info("쪽지가 없습니다.")
    else:
        for i, m in enumerate(all_msgs, start=1):
            with st.container(border=True):
                st.markdown(f"**[{i}] {m.get('title','(제목 없음)')}**  ·  {m.get('category','GENERAL')}")
                st.caption(m.get("created_at",""))
                st.write(m.get("body",""))

with tabs[1]:
    if not unread_msgs:
        st.info("읽지 않은 쪽지가 없습니다.")
    else:
        for i, m in enumerate(unread_msgs, start=1):
            with st.container(border=True):
                st.markdown(f"**(안읽음) {m.get('title','(제목 없음)')}**")
                st.caption(m.get("created_at",""))
                st.write(m.get("body",""))

st.divider()
if st.button("모두 읽음 처리"):
    n = mark_all_read(uid)
    if n:
        st.success(f"{n}건을 읽음 처리했습니다.")
        st.rerun()
    else:
        st.info("읽을 쪽지가 없습니다.")
