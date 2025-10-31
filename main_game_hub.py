# main_game_hub.py
# ---------------------------------------------------------
# SnapQ • Main Game Hub (완성본)
# - 페이지 허브: p07 Reward Center / p08 Reports / p09 Rankings
# - 오늘 출석/퀘스트 요약, 빠른 이동 링크, 데이터 파일 자동 생성
# - PC방 감성 라이트 네온 스타일
# ---------------------------------------------------------

from __future__ import annotations
import os, json, contextlib
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

import streamlit as st
import pandas as pd

# ---------- 기본 설정 ----------
try:
    st.set_page_config(
        page_title="SnapQ • Main Game Hub",
        page_icon="🎮",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

TIMEZONE = ZoneInfo("Asia/Seoul")
DATA_DIR = "snapq_data"
REWARDS_FILE = os.path.join(DATA_DIR, "rewards_log.json")

# ---------- 스타일 ----------
def neon_css():
    st.markdown("""
    <style>
      .hub-hero {
        background: radial-gradient(60% 80% at 20% 0%, #0ea5e910 0%, transparent 60%),
                    radial-gradient(40% 60% at 100% 20%, #22d3ee10 0%, transparent 60%),
                    linear-gradient(135deg, #0b1220 0%, #0a0f1a 100%);
        border: 1px solid rgba(0,255,255,.14);
        border-radius: 22px; padding: 26px 26px 20px 26px;
        box-shadow: 0 14px 36px rgba(0,0,0,.35), inset 0 0 10px rgba(0,255,255,.06);
      }
      .metric-lite {
        background:#0b1220;border:1px solid rgba(0,255,255,.16);
        border-radius:16px;padding:14px;text-align:center;
      }
      .metric-lite .val {font-size:1.8rem;color:#67e8f9;font-weight:900;}
      .metric-lite .lab {font-size:.9rem;color:#cbd5e1;}
      .pill {
        display:inline-block;padding:6px 10px;border-radius:999px;
        border:1px solid rgba(255,255,255,.12); color:#e5e7eb; font-weight:700;
        background:#0f172a;
      }
      .good { color:#86efac; border-color:#86efac33; background:#052e1a; }
      .warn { color:#fca5a5; border-color:#fca5a533; background:#3a1114; }
      .linkbox {
        display:flex; gap:10px; flex-wrap:wrap; margin-top:8px;
      }
      .linkbox a {
        text-decoration:none; font-weight:800; border:1px solid rgba(0,255,255,.18);
        padding:10px 14px; border-radius:14px; background:#0b1220; color:#7dd3fc;
      }
      .linkbox a:hover { filter:brightness(1.15); }
      .stPlotlyChart { background: transparent; }
    </style>
    """, unsafe_allow_html=True)

neon_css()

# ---------- 공용 유틸 ----------
def ensure_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def now_kr() -> datetime:
    return datetime.now(TIMEZONE)

def today_str() -> str:
    return now_kr().strftime("%Y-%m-%d")

def load_log() -> list[dict]:
    ensure_dir()
    if not os.path.exists(REWARDS_FILE):
        return []
    with contextlib.suppress(Exception):
        with open(REWARDS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    return []

def to_df(rows: list[dict]) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=["ts","date","user","event","points","id","meta"])
    df = pd.DataFrame(rows)
    # 타입 정규화
    df["points"] = pd.to_numeric(df.get("points", 0), errors="coerce").fillna(0).astype(int)
    with contextlib.suppress(Exception):
        df["ts"] = pd.to_datetime(df["ts"], errors="coerce").dt.tz_convert(TIMEZONE)
    # date는 모두 Python date로
    df["date"] = pd.to_datetime(df.get("date"), errors="coerce").dt.date
    # 보조
    if "user" not in df: df["user"] = "Player"
    return df

def get_user() -> str:
    if "user_name" not in st.session_state:
        st.session_state.user_name = "Player"
    return st.session_state.user_name or "Player"

# ---------- 사이드바 ----------
with st.sidebar:
    st.markdown("## 🎮 SnapQ Main Hub")
    st.caption("보상 → 리포트 → 랭킹 • 한 화면 허브")
    st.session_state.user_name = st.text_input("닉네임", get_user()).strip() or "Player"

    st.markdown("---")
    st.markdown("#### 🔗 빠른 이동")
    # Streamlit 1.32+: st.page_link 사용 (낮은 버전도 텍스트 링크로 잘 동작)
    st.page_link("pages/p07_reward_center.py", label="Reward Center", icon="🎁")
    st.page_link("pages/p08_reports_dashboard.py", label="Reports Dashboard", icon="📊")
    st.page_link("pages/p09_rankings.py", label="Rankings", icon="🏆")

    st.markdown("---")
    st.caption("TIP) 좌측 링크로 바로 이동하세요. 버튼 내비게이션은 캐시 이슈 없이 안정적입니다.")

# ---------- 데이터 로드 ----------
rows = load_log()
df = to_df(rows)
user = get_user()
today = today_str()

# ---------- 상단 히어로 ----------
st.markdown(
    f"""
    <div class="hub-hero">
      <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;">
        <div>
          <div style="font-size:1.9rem;font-weight:900;color:#7dd3fc;letter-spacing:.2px;">
            🔥 SnapQ Arena — Main Hub
          </div>
          <div style="color:#93c5fd;opacity:.95;margin-top:6px;">
            {user}님, 오늘도 한 발 전진! 보상 찍고, 분석 보고, 랭킹 확인하세요.
          </div>
        </div>
        <div class="pill">{today}</div>
      </div>
      <div class="linkbox" style="margin-top:14px;">
        <a href="./pages/p07_reward_center.py">🎁 Reward Center</a>
        <a href="./pages/p08_reports_dashboard.py">📊 Reports Dashboard</a>
        <a href="./pages/p09_rankings.py">🏆 Rankings</a>
      </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")

# ---------- 핵심 요약 메트릭 ----------
c1, c2, c3, c4 = st.columns(4)

def claimed_today(user: str, event: str) -> bool:
    if df.empty: return False
    return any((r.get("user")==user and r.get("event")==event and r.get("date")==today) for r in rows)

def total_points(user: str) -> int:
    if df.empty: return 0
    return int(df.loc[df["user"]==user, "points"].sum())

def streak(user: str) -> int:
    if df.empty: return 0
    days = sorted({r.get("date") for r in rows if r.get("user")==user and r.get("event")=="daily_checkin"})
    if not days: return 0
    # 오늘부터 역산
    d = date.fromisoformat(today)
    cnt = 0
    s = set(days)
    while True:
        if (d - timedelta(days=cnt)).strftime("%Y-%m-%d") in s:
            cnt += 1
        else:
            break
    return cnt

with c1:
    st.markdown(f'<div class="metric-lite"><div class="lab">내 총 포인트</div><div class="val">{total_points(user):,}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="metric-lite"><div class="lab">오늘 출석</div><div class="val">{"✅" if claimed_today(user,"daily_checkin") else "—"}</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="metric-lite"><div class="lab">퀘스트 보너스</div><div class="val">{"✅" if claimed_today(user,"quest_bonus") else "—"}</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="metric-lite"><div class="lab">연속 출석</div><div class="val">{streak(user)}일</div></div>', unsafe_allow_html=True)

st.divider()

# ---------- 오늘 해야 할 것 카드 ----------
colA, colB = st.columns([1.2, 1])
with colA:
    st.subheader("🗓️ 오늘 체크리스트")
    ready = []
    if not claimed_today(user, "daily_checkin"):
        ready.append("• 오늘 출석 찍기 (+10P) — Reward Center")
    if not claimed_today(user, "quest_bonus"):
        ready.append("• 데일리 퀘스트 3종 완료 후 보너스 수령 (+20P)")
    if not ready:
        st.success("오늘 보상 루틴 완료! 랭킹/리포트로 가볼까요? 🙌")
    else:
        st.warning("아직 남은 미션이 있어요:", icon="🧨")
        st.write("\n".join(ready))
    st.markdown(
        """
        <div style="margin-top:8px" class="linkbox">
          <a href="./pages/p07_reward_center.py">🎯 지금 보상 찍으러 가기</a>
          <a href="./pages/p08_reports_dashboard.py">📈 내 데이터 보러 가기</a>
          <a href="./pages/p09_rankings.py">🏁 랭킹 확인하러 가기</a>
        </div>
        """, unsafe_allow_html=True
    )

with colB:
    st.subheader("📂 데이터 상태")
    ensure_dir()
    exists = os.path.exists(REWARDS_FILE)
    st.write(f"- rewards_log.json: {'✅ 존재' if exists else '❌ 없음'}")
    if exists:
        try:
            n = len(rows)
            users = sorted({r.get('user','') for r in rows})
            st.write(f"- 기록 수: **{n}**")
            st.write(f"- 참여 유저: **{', '.join(users) if users else '—'}**")
        except Exception:
            st.write("- 파일 읽기 오류가 있습니다.")
    else:
        st.info("Reward Center에서 출석/퀘스트를 한 번 찍으면 자동 생성돼요.", icon="💡")

st.divider()

# ---------- 최근 로그 (내 기록) ----------
st.subheader("📜 내 최근 로그 (상위 20개)")
if df.empty or (df["user"] == user).sum() == 0:
    st.info("아직 내 기록이 없습니다. Reward Center에서 먼저 보상을 찍어보세요.", icon="👋")
else:
    view = df[df["user"] == user].sort_values("ts", ascending=False).head(20)
    view = view[["date","ts","event","points","id"]].rename(columns={
        "date":"날짜","ts":"기록시간","event":"이벤트","points":"포인트","id":"기록ID"
    })
    st.dataframe(view, use_container_width=True, hide_index=True)

st.caption("© SnapQ Main Hub — 보상 찍고, 분석 보고, 랭킹으로 증명한다. ⚡")
