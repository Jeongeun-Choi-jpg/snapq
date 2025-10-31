# pages/p07_reward_center.py
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import streamlit as st
from modules.reward_engine import (
    get_user_rewards, run_daily_lottery, get_weekly_summary,
    REWARD_LOG_FILE, REWARDS_DIR, count_candidates_today, add_dummy_completion,
)
from modules.ui_header import render_header  # 🔔 추가

st.set_page_config(page_title="☕ 리워드 센터 | SnapQ", page_icon="☕", layout="centered")

st.title("☕ 리워드 센터")
render_header()  # 🔔 우상단 벨
st.caption("미션 달성 보상을 확인하고 시리얼 코드를 복사하세요.")

with st.expander("ℹ️ 사용자 확인(없으면 간단 입력)", expanded=False):
    col_a, col_b, col_c = st.columns([1,1,1])
    with col_a:
        if "user_id" not in st.session_state:
            st.session_state["user_id"] = st.text_input("User ID", value="", placeholder="예) s2025_jeong")
        else:
            st.text_input("User ID", value=st.session_state["user_id"], disabled=True)
    with col_b:
        if "display_name" not in st.session_state:
            st.session_state["display_name"] = st.text_input("Display Name", value="", placeholder="예) 정은쌤")
        else:
            st.text_input("Display Name", value=st.session_state["display_name"], disabled=True)
    with col_c:
        st.write(""); st.write("")
        if st.button("세션 저장/확인"):
            st.success("세션 상태가 준비되었습니다.")

user_id = st.session_state.get("user_id", "").strip()
display_name = st.session_state.get("display_name", "").strip()
if not user_id:
    st.warning("User ID가 없습니다. 상단 ‘사용자 확인’에서 입력하거나, 로그인 페이지에서 진입해주세요.")
    st.stop()

st.subheader(f"🎁 {display_name or user_id} 님의 보상 내역")
rows = get_user_rewards(user_id=user_id)
if not rows:
    st.info("아직 수령한 보상이 없습니다. 숙제를 완료하고 다시 방문해 보세요!")
else:
    for i, r in enumerate(rows, start=1):
        d = r.get("date","-"); c = r.get("coupon",{})
        with st.container(border=True):
            st.markdown(f"**[{i}] {d} 지급 ({c.get('brand','')}) — {c.get('product','')}**")
            st.write(f"추첨시각(KST): {r.get('picked_at','')}")
            st.code(c.get("serial",""), language=None)
            st.caption("우측 상단 복사 아이콘을 눌러 시리얼을 복사하세요.")
    st.success(f"총 {len(rows)}건의 리워드를 수령했습니다.")

st.sidebar.header("🔧 운영자 도구")
admin_mode = st.sidebar.toggle("운영자 모드", value=False, help="주간 로그 요약, 후보 수 확인, 수동 추첨, 테스트용 완료 로그 추가")
if admin_mode:
    st.sidebar.write(f"Rewards Dir: `{REWARDS_DIR}`")
    st.sidebar.write(f"Reward Log: `{REWARD_LOG_FILE}`")
    st.divider(); st.subheader("🧪 진단 & 테스트")
    st.write(f"👉 오늘(KST) 완료자 후보 수: **{count_candidates_today()}명**")

    with st.form("dummy_add_form"):
        st.caption("테스트용 완료 로그 추가(KST, homework_done=True)")
        duid = st.text_input("테스트 User ID", value=user_id or "test_user_01")
        dname = st.text_input("테스트 이름", value=display_name or "테스트유저")
        if st.form_submit_button("완료 로그 추가"):
            p = add_dummy_completion(duid, dname)
            st.success(f"추가됨 → {p}"); st.rerun()

    if st.button("오늘자 추첨 실행(수동)"):
        result = run_daily_lottery(for_date=None)
        st.json(result)

    st.divider(); st.subheader("📊 이번 주 발송 로그 요약")
    summary = get_weekly_summary()
    st.write(f"기간: {summary['week_start']} ~ {summary['week_end']}")
    st.write(f"발송 건수: {summary['count']}")
    st.json(summary["records"])
