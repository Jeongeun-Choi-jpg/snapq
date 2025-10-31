# pages/p06_badges.py
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import streamlit as st
from modules.badge_rules import evaluate_and_issue_for_user, get_user_badges, list_all_badge_defs
from modules.notifier import push_message
from modules.ui_header import render_header  # 🔔 추가

st.set_page_config(page_title="🏅 배지 센터 | SnapQ", page_icon="🏅", layout="wide")

st.title("🏅 배지 센터")
render_header()  # 🔔 우상단 벨
st.caption("학습 성취에 따라 자동 발급되는 배지를 모아보세요.")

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
        st.write(""); st.write("")
        if st.button("세션 저장/확인"):
            st.success("세션 상태가 준비되었습니다.")

uid = st.session_state.get("user_id","").strip()
if not uid:
    st.warning("User ID가 없습니다. 상단에서 입력하거나 로그인 후 다시 방문하세요.")
    st.stop()

newly = evaluate_and_issue_for_user(uid)
if newly:
    for n in newly:
        push_message(uid, f"🏅 배지 획득: {n['name']}", f"{n['icon']} {n['name']} — {n['desc']}\n발급 시각: {n['issued_at']}", "BADGE")
    st.success(f"새로 발급된 배지 {len(newly)}개! 쪽지함을 확인해 보세요.")

mine = get_user_badges(uid)
defs = {d["code"]: d for d in list_all_badge_defs()}
st.subheader(f"내 배지 ({len(mine)}/{len(defs)})")
cols = st.columns(4)

owned_codes = {m["code"] for m in mine}
ordered_codes = list(defs.keys())
for i, code in enumerate(ordered_codes):
    meta = defs[code]; col = cols[i % 4]
    with col:
        with st.container(border=True):
            st.markdown(f"### {meta['icon']} {meta['name']}")
            st.caption(meta["desc"])
            if code in owned_codes:
                got = next(m for m in mine if m["code"] == code)
                st.success(f"획득일: {got['issued_at']}")
            else:
                st.info("아직 획득 전")
