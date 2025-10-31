# pages/p07_reward_center.py
# ---------------------------------------------------------
# SnapQ | Reward Center (완성본 • 퀘스트 연동 버전)
# - "시리얼 복사하기" 버튼 (클립보드 복사)
# - "오늘 리워드 안내 카드" (일일 출석 보상)
# - "데일리 퀘스트 3종" 완료 시 보너스 +20P (하루 1회)
# - 포인트 요약, 출석/보상 로그, CSV/JSON 내보내기
# - 퀘스트 진행상태 파일로 영구 저장(snapq_data/quest_state.json)
# - p08 리포트, p09 랭킹과 자동 연동
# ---------------------------------------------------------

from __future__ import annotations
import os
import json
import csv
import hashlib
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

import streamlit as st
import pandas as pd
import uuid
import contextlib
import random
import streamlit.components.v1 as components

# ---------- 기본 설정 ----------
try:
    st.set_page_config(
        page_title="SnapQ • Reward Center",
        page_icon="🎁",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# ---------- 경로 & 상수 ----------
DATA_DIR = os.path.join("snapq_data")
REWARDS_FILE = os.path.join(DATA_DIR, "rewards_log.json")
QUEST_STATE_FILE = os.path.join(DATA_DIR, "quest_state.json")
TIMEZONE = ZoneInfo("Asia/Seoul")

POINTS = {
    "daily_checkin": 10,   # 오늘 리워드: 출석 체크
    "quest_bonus": 20,     # 데일리 퀘스트 3종 보너스
}

DAILY_QUESTS = [
    # (id, title, hint)
    ("q_reading", "🧠 독해 미션 1회 클리어", "2→5→8문장 누적 라운드 중 1회 통과"),
    ("q_vocab",   "📕 단어 퀴즈 1회 클리어", "정답률 기록 저장되면 인정"),
    ("q_streak",  "🔥 연속 출석 유지", "오늘 출석 찍기 포함"),
]

# ---------- 유틸 ----------
def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)

def now_kr() -> datetime:
    return datetime.now(TIMEZONE)

def today_str() -> str:
    return now_kr().strftime("%Y-%m-%d")

def load_json(path: str, default):
    ensure_dirs()
    if not os.path.exists(path):
        return default
    with contextlib.suppress(Exception):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(path: str, data):
    ensure_dirs()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_log() -> list[dict]:
    return load_json(REWARDS_FILE, [])

def save_log(rows: list[dict]):
    save_json(REWARDS_FILE, rows)

def add_log(event: str, points: int, user: str, meta: dict | None = None):
    rows = load_log()
    rows.append({
        "ts": now_kr().isoformat(),
        "date": today_str(),
        "user": user,
        "event": event,
        "points": int(points),
        "meta": meta or {},
        "id": str(uuid.uuid4()),
    })
    save_log(rows)

def total_points(user: str) -> int:
    rows = load_log()
    return int(sum(r.get("points", 0) for r in rows if r.get("user") == user))

def claimed_today(user: str, event: str) -> bool:
    rows = load_log()
    t = today_str()
    return any((r.get("user")==user and r.get("date")==t and r.get("event")==event) for r in rows)

def get_streak(user: str) -> int:
    """연속 출석 일수(오늘 포함)."""
    rows = load_log()
    dates = { r["date"] for r in rows if r.get("user")==user and r.get("event")=="daily_checkin" }
    # 오늘을 포함해 역산
    d = now_kr().date()
    streak = 0
    while True:
        dstr = (d - timedelta(days=streak)).strftime("%Y-%m-%d")
        if dstr in dates:
            streak += 1
        else:
            break
    return streak

def generate_serial(user: str) -> str:
    seed = f"{user}|{today_str()}|snapq"
    h = hashlib.sha1(seed.encode("utf-8")).hexdigest()[:6].upper()
    return f"SNAPQ-{now_kr().strftime('%Y%m%d')}-{h}"

# ---------- 퀘스트 상태 저장 ----------
def _quest_key(user: str, dstr: str) -> str:
    return f"{user}::{dstr}"

def load_quest_state() -> dict:
    data = load_json(QUEST_STATE_FILE, {})
    if not isinstance(data, dict):
        data = {}
    return data

def save_quest_state(state: dict):
    save_json(QUEST_STATE_FILE, state)

def get_today_quest_state(user: str) -> dict:
    state = load_quest_state()
    key = _quest_key(user, today_str())
    if key not in state:
        state[key] = {
            "done": {qid: False for qid, _, _ in DAILY_QUESTS},
            "bonus_claimed": False,
            "last_update": now_kr().isoformat(),
        }
        save_quest_state(state)
    return state[key]

def update_today_quest_state(user: str, done_updates: dict | None = None, bonus_claimed: bool | None = None):
    state = load_quest_state()
    key = _quest_key(user, today_str())
    if key not in state:
        state[key] = {
            "done": {qid: False for qid, _, _ in DAILY_QUESTS},
            "bonus_claimed": False,
            "last_update": now_kr().isoformat(),
        }
    if done_updates:
        state[key]["done"].update(done_updates)
    if bonus_claimed is not None:
        state[key]["bonus_claimed"] = bool(bonus_claimed)
    state[key]["last_update"] = now_kr().isoformat()
    save_quest_state(state)

# ---------- 시리얼 복사 ----------
def copy_to_clipboard_button(text: str, label: str = "시리얼 복사하기"):
    safe_text = text.replace("'", "\\'")
    btn_id = f"copy_{hashlib.md5(text.encode()).hexdigest()[:8]}"
    html = f"""
    <div style="display:flex;gap:8px;align-items:center;">
      <input id="{btn_id}_input" value="{text}" readonly
             style="padding:8px;border-radius:10px;border:1px solid #444;background:#111;color:#0ff;width:280px;font-family:monospace;" />
      <button onclick="navigator.clipboard.writeText('{safe_text}');"
              style="padding:8px 12px;border-radius:10px;border:0;background:#13c2c2;color:white;cursor:pointer;">
        {label}
      </button>
    </div>
    """
    components.html(html, height=52)

# ---------- 스타일 ----------
def neon_css():
    st.markdown("""
    <style>
    .snapq-card {
        background: linear-gradient(135deg, #111827 0%, #0b1220 100%);
        border: 1px solid rgba(0,255,255,0.15);
        border-radius: 18px;
        padding: 18px 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,.35), 0 0 10px rgba(0,255,255,0.08) inset;
    }
    .snapq-title {
        font-size: 1.3rem;
        font-weight: 800;
        color: #7dd3fc;
        letter-spacing: .3px;
        margin-bottom: 4px;
    }
    .snapq-subtle {
        color: #93c5fd; opacity: .9; font-size: .9rem;
    }
    .snapq-badge {
        display:inline-block;
        padding: 4px 10px;
        border-radius: 999px;
        background: rgba(34,197,94,.12);
        color: #4ade80;
        font-weight: 700;
        font-size: .8rem;
        border: 1px solid rgba(74,222,128,.35);
        margin-left: 8px;
    }
    .metric-lite {
        background: #0b1220; border: 1px solid rgba(0,255,255,.16);
        border-radius: 16px; padding: 14px 16px; text-align:center;
    }
    .metric-lite .val { font-size: 1.6rem; color: #67e8f9; font-weight: 900; }
    .metric-lite .lab { font-size: .9rem; color: #cbd5e1; }
    .thin { font-weight: 400; opacity: .85; }
    .quest-dot {width:10px;height:10px;border-radius:999px;display:inline-block;margin-right:6px;}
    .done {background:#22c55e;border:1px solid #22c55e55;}
    .todo {background:#64748b;border:1px solid #64748b55;}
    </style>
    """, unsafe_allow_html=True)

# ---------- 세션 ----------
if "user_name" not in st.session_state:
    st.session_state.user_name = "Player"

# ---------- UI 시작 ----------
neon_css()
st.markdown("### 🎁 SnapQ Reward Center — **출석 & 퀘스트 보상**")
st.caption("PC방 감성 보상 허브 • 출석 찍고 퀘스트 클리어해서 포인트를 모으세요!")

with st.sidebar:
    st.markdown("## 👤 플레이어")
    st.session_state.user_name = st.text_input("닉네임(저장)", st.session_state.user_name).strip() or "Player"
    st.write(f"현재 사용자: **{st.session_state.user_name}**")
    st.divider()
    st.markdown("#### ⚙️ 옵션")
    auto_open = st.toggle("페이지 열 때 오늘 카드 자동 펼치기", value=True)
    st.caption("※ 이 설정은 현재 세션에만 적용됩니다.")

user = st.session_state.user_name
serial = generate_serial(user)

# ---------- 상단: 오늘 리워드 안내 카드 ----------
with st.container():
    exp = st.expander("🗓️ 오늘 리워드 안내 카드", expanded=auto_open)
    with exp:
        st.markdown('<div class="snapq-card">', unsafe_allow_html=True)

        already = claimed_today(user, "daily_checkin")
        streak_now = get_streak(user)
        base = POINTS["daily_checkin"]

        st.markdown(f"""
        <div class="snapq-title">오늘({today_str()}) 출석 보상</div>
        <div class="snapq-subtle">출석 체크하면 바로 포인트가 적립됩니다.</div>
        """, unsafe_allow_html=True)

        c1, c2, c3 = st.columns([1,1,1])
        with c1:
            st.markdown('<div class="metric-lite"><div class="lab">기본 보상</div><div class="val">+{} P</div></div>'.format(base), unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="metric-lite"><div class="lab">연속 출석</div><div class="val">{streak_now} 일</div></div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div class="metric-lite"><div class="lab">오늘 상태</div><div class="val">{"✅ 완료" if already else "⏳ 대기"}</div></div>', unsafe_allow_html=True)

        st.write("")
        btn_cols = st.columns([1,1,1.2])
        with btn_cols[0]:
            if not already:
                if st.button("🔥 오늘 도장 찍기 (출석 체크)", type="primary", use_container_width=True):
                    add_log("daily_checkin", POINTS["daily_checkin"], user, {"src": "reward_card"})
                    st.toast(f"출석 완료! +{POINTS['daily_checkin']}P 적립")
                    st.balloons()
                    st.rerun()
            else:
                st.success("오늘 출석 보상을 이미 받았습니다.", icon="✅")
        with btn_cols[1]:
            if st.button("🔁 새로고침", use_container_width=True):
                st.rerun()
        with btn_cols[2]:
            st.info("Tip) 연속 출석을 유지하면 이벤트가 열릴 수 있어요!", icon="💡")

        st.markdown('</div>', unsafe_allow_html=True)

st.write("")

# ---------- 오른쪽: 오늘의 시리얼 ----------
colA, colB = st.columns([1.2, 1])
with colB:
    st.markdown('<div class="snapq-card">', unsafe_allow_html=True)
    st.markdown('<div class="snapq-title">🔑 오늘의 시리얼</div>', unsafe_allow_html=True)
    st.caption("아래 시리얼을 복사해 관리자/이벤트 페이지에 입력하면 특별 보상이 열릴 수 있습니다.")
    copy_to_clipboard_button(serial, "시리얼 복사하기")
    with st.popover("시리얼이 뭐예요?"):
        st.markdown("- 날짜+닉네임 기반 **하루 1회용 코드**예요.\n- 오프라인 이벤트, 출석 점검, 보너스 증빙 등에 사용합니다.")
    st.markdown('</div>', unsafe_allow_html=True)

# ---------- 왼쪽: 데일리 퀘스트 ----------
with colA:
    st.markdown('<div class="snapq-card">', unsafe_allow_html=True)
    st.markdown('<div class="snapq-title">🎯 데일리 퀘스트 3종</div>', unsafe_allow_html=True)
    st.caption("세 가지 모두 완료하면 보너스가 열립니다. (하루 1회)")

    qstate = get_today_quest_state(user)
    done_map = dict(qstate.get("done", {}))
    bonus_claimed = bool(qstate.get("bonus_claimed", False))
    already_bonus = claimed_today(user, "quest_bonus") or bonus_claimed

    # 체크박스(영구 저장)
    new_done = {}
    for qid, title, hint in DAILY_QUESTS:
        colx1, colx2 = st.columns([0.08, 0.92])
        with colx1:
            dot = "done" if done_map.get(qid, False) else "todo"
            st.markdown(f'<span class="quest-dot {dot}"></span>', unsafe_allow_html=True)
        with colx2:
            val = st.checkbox(title, value=done_map.get(qid, False), key=f"{qid}_cb")
            st.caption(hint)
            new_done[qid] = bool(val)

    # 저장 버튼(자동 저장도 함께)
    update_today_quest_state(user, done_updates=new_done)

    # 상태 표시
    all_done = all(new_done.values())
    st.write("")
    cqa, cqb, cqc = st.columns([1,1,1.2])
    with cqa:
        st.markdown(
            f'<div class="metric-lite"><div class="lab">완료 수</div><div class="val">{sum(new_done.values())}/3</div></div>',
            unsafe_allow_html=True
        )
    with cqb:
        st.markdown(
            f'<div class="metric-lite"><div class="lab">보너스 상태</div><div class="val">{"✅ 수령됨" if already_bonus else ("⏳ 대기" if all_done else "—")}</div></div>',
            unsafe_allow_html=True
        )
    with cqc:
        if all_done and not already_bonus:
            if st.button(f"🎉 퀘스트 보너스 받기 (+{POINTS['quest_bonus']}P)", type="primary", use_container_width=True):
                add_log("quest_bonus", POINTS["quest_bonus"], user, {"quests": new_done, "src": "daily_quests"})
                update_today_quest_state(user, bonus_claimed=True)
                st.toast(f"보너스 적립! +{POINTS['quest_bonus']}P")
                st.balloons()
                st.rerun()
        elif already_bonus:
            st.success("오늘 보너스를 이미 수령했습니다.", icon="✅")
        else:
            st.info("세 가지 퀘스트를 모두 완료하면 보너스를 받을 수 있어요.", icon="✨")

    # (선택) 오늘 퀘스트 초기화(관리 편의) — 안전장치
    with st.popover("관리자 • 오늘 퀘스트 초기화"):
        st.caption("※ 보너스를 이미 수령한 경우 로그는 유지됩니다.")
        if st.button("오늘 체크박스 초기화", use_container_width=True):
            update_today_quest_state(user, done_updates={qid: False for qid, _, _ in DAILY_QUESTS})
            st.toast("오늘 퀘스트 체크박스를 초기화했습니다.")
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

st.write("")

# ---------- 요약 메트릭 ----------
m1, m2, m3, m4 = st.columns([1,1,1,1])
with m1:
    st.markdown('<div class="metric-lite"><div class="lab">내 총 포인트</div><div class="val">{}</div></div>'.format(total_points(user)), unsafe_allow_html=True)
with m2:
    st.markdown('<div class="metric-lite"><div class="lab">오늘 출석</div><div class="val">{}</div></div>'.format("✅" if claimed_today(user, "daily_checkin") else "—"), unsafe_allow_html=True)
with m3:
    st.markdown('<div class="metric-lite"><div class="lab">연속 출석</div><div class="val">{}</div></div>'.format(get_streak(user)), unsafe_allow_html=True)
with m4:
    rows = load_log()
    recent_days = len({r["date"] for r in rows if r.get("user")==user and r.get("event")=="daily_checkin"})
    st.markdown('<div class="metric-lite"><div class="lab">누적 출석일</div><div class="val">{}</div></div>'.format(recent_days), unsafe_allow_html=True)

st.divider()

# ---------- 로그 테이블 & 내보내기 ----------
st.subheader("📜 보상 로그")
rows = [r for r in load_log() if r.get("user")==user]
if rows:
    df = pd.DataFrame(rows).sort_values("ts", ascending=False)
    view_df = df[["date","event","points","ts","id"]].rename(columns={
        "date":"날짜","event":"이벤트","points":"포인트","ts":"기록시간","id":"기록ID"
    })
    st.dataframe(view_df, use_container_width=True, hide_index=True)
    exp = st.expander("원본(JSON) 보기", expanded=False)
    with exp:
        st.code(json.dumps(rows, ensure_ascii=False, indent=2), language="json")

    col_dl1, col_dl2, col_dl3 = st.columns([1,1,2])
    with col_dl1:
        st.download_button(
            "CSV 내보내기",
            data=view_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"reward_log_{user}_{today_str()}.csv",
            mime="text/csv",
            use_container_width=True
        )
    with col_dl2:
        st.download_button(
            "JSON 내보내기",
            data=json.dumps(rows, ensure_ascii=False, indent=2),
            file_name=f"reward_log_{user}_{today_str()}.json",
            mime="application/json",
            use_container_width=True
        )
    with col_dl3:
        st.info("TIP) CSV를 관리자 대시보드로 가져오면 분석이 쉬워집니다.", icon="📊")
else:
    st.warning("아직 보상 로그가 없습니다. 오늘 출석부터 찍어볼까요?", icon="👋")

st.write("")
st.caption("© SnapQ Reward Center — 출석은 기본, 퀘스트는 보너스. 오늘도 한 걸음! 🚀")
