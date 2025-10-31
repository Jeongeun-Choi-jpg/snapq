# pages/p09_rankings.py
# ---------------------------------------------------------
# SnapQ | Rankings (완성본)
# - rewards_log.json 기반 일/주/월 랭킹
# - 유저 검색, 개인 순위 카드, 상위 N 표, CSV/JSON 내보내기
# - 동점 처리(최근 포인트 합/최근 활동 시각 tie-break)
# - 가벼운 네온 스타일
# ---------------------------------------------------------

from __future__ import annotations
import os
import json
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
import contextlib

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ---------- 기본 설정 ----------
try:
    st.set_page_config(
        page_title="SnapQ • Rankings",
        page_icon="🏆",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

TIMEZONE = ZoneInfo("Asia/Seoul")
DATA_DIR = "snapq_data"
REWARDS_FILE = os.path.join(DATA_DIR, "rewards_log.json")

def neon_css():
    st.markdown("""
    <style>
      .snapq-card {
          background: linear-gradient(135deg, #0b1220 0%, #0a0f1a 100%);
          border: 1px solid rgba(0,255,255,0.15);
          border-radius: 18px; padding: 18px 20px;
          box-shadow: 0 10px 30px rgba(0,0,0,.35), 0 0 10px rgba(0,255,255,0.08) inset;
      }
      .metric-lite {
          background: #0b1220; border: 1px solid rgba(0,255,255,.16);
          border-radius: 16px; padding: 14px 16px; text-align:center;
      }
      .metric-lite .val { font-size: 1.6rem; color: #67e8f9; font-weight: 900; }
      .metric-lite .lab { font-size: .9rem; color: #cbd5e1; }
      .rank-badge {font-weight:900;padding:2px 10px;border-radius:999px;border:1px solid rgba(255,255,255,.15);}
      .gold {color:#fde047;border-color:#fde04733;background:#fde04714;}
      .silver {color:#e5e7eb;border-color:#e5e7eb33;background:#e5e7eb14;}
      .bronze {color:#fbbf24;border-color:#fbbf2433;background:#fbbf2414;}
      .you {color:#86efac;border-color:#86efac33;background:#86efac14;}
      .subtle { color:#93c5fd; font-size:.9rem; }
      .stPlotlyChart { background: transparent; }
    </style>
    """, unsafe_allow_html=True)

neon_css()

# ---------- 데이터 ----------
def ensure_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_rows():
    ensure_dir()
    if not os.path.exists(REWARDS_FILE):
        return []
    with contextlib.suppress(Exception):
        with open(REWARDS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    return []

def to_df(rows: list[dict]) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=["ts","date","user","event","points","id","meta"])
    df = pd.DataFrame(rows)
    df["points"] = pd.to_numeric(df.get("points", 0), errors="coerce").fillna(0).astype(int)

    def _parse_ts(x):
        with contextlib.suppress(Exception):
            return datetime.fromisoformat(str(x)).astimezone(TIMEZONE)
        return pd.NaT
    df["ts"] = df["ts"].apply(_parse_ts)

    def _parse_date(d, ts):
        with contextlib.suppress(Exception):
            return datetime.strptime(str(d), "%Y-%m-%d").date()
        if isinstance(ts, datetime):
            return ts.date()
        return pd.NaT
    df["date"] = [ _parse_date(d, t) for d, t in zip(df.get("date"), df["ts"]) ]
    return df

def period_mask(df: pd.DataFrame, mode: str) -> pd.Series:
    """mode: 'day' | 'week' | 'month'"""
    if df.empty or df["date"].isna().all():
        return pd.Series([], dtype=bool)
    today = datetime.now(TIMEZONE).date()
    if mode == "day":
        start, end = today, today
    elif mode == "week":
        # 월요일 시작
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
    else:  # month
        start = today.replace(day=1)
        # 다음 달 1일 - 1일
        if start.month == 12:
            end = date(start.year + 1, 1, 1) - timedelta(days=1)
        else:
            end = date(start.year, start.month + 1, 1) - timedelta(days=1)
    return (df["date"] >= start) & (df["date"] <= end)

def rank_table(df: pd.DataFrame, mode: str) -> pd.DataFrame:
    """
    동점 처리:
      1) 포인트 합(desc)
      2) 최근 7일 포인트 합(desc)
      3) 최근 활동 시각(desc)
    """
    if df.empty:
        return pd.DataFrame(columns=["순위","유저","포인트","최근7일","최근활동"])
    m = period_mask(df, mode)
    sdf = df[m].copy()
    if sdf.empty:
        return pd.DataFrame(columns=["순위","유저","포인트","최근7일","최근활동"])

    # 핵심 집계
    pts = sdf.groupby("user")["points"].sum()

    # 최근 7일 포인트
    last7 = sdf[sdf["date"] >= (datetime.now(TIMEZONE).date() - timedelta(days=6))]
    last7_sum = last7.groupby("user")["points"].sum()

    # 최근 활동 시각
    last_ts = sdf.groupby("user")["ts"].max()

    tab = (
        pd.DataFrame({"포인트": pts})
        .join(last7_sum.rename("최근7일"), how="left")
        .join(last_ts.rename("최근활동"), how="left")
        .fillna({"최근7일": 0})
    )

    tab = tab.sort_values(
        by=["포인트","최근7일","최근활동"],
        ascending=[False, False, False]
    ).reset_index().rename(columns={"user":"유저"})

    # 순위 부여 (동점 공동순위)
    tab["순위"] = (
        tab["포인트"].rank(method="min", ascending=False).astype(int)
    )
    cols = ["순위","유저","포인트","최근7일","최근활동"]
    tab = tab[cols]
    return tab

def ribbon(rank: int, you: bool=False) -> str:
    cls = "rank-badge "
    if you:
        cls += "you"
    elif rank == 1:
        cls += "gold"
    elif rank == 2:
        cls += "silver"
    elif rank == 3:
        cls += "bronze"
    else:
        cls += ""
    return f'<span class="{cls}">#{rank}</span>'

# ---------- 세션 ----------
if "user_name" not in st.session_state:
    st.session_state.user_name = "Player"

# ---------- UI ----------
st.markdown("### 🏆 SnapQ Rankings — 일·주·월 랭킹")
st.caption("출석·리워드 누적 포인트 기준 랭킹입니다. 오늘/이번 주/이번 달 기준으로 산정됩니다.")

rows = load_rows()
df = to_df(rows)

with st.sidebar:
    st.markdown("## 🔍 랭킹 필터")
    target_user = st.text_input("내 닉네임(개인 순위 표시)", st.session_state.user_name).strip() or "Player"
    top_n = st.slider("표시할 상위 N", min_value=5, max_value=50, value=10, step=1)
    show_charts = st.toggle("막대 그래프 보기", value=True)

# ---------- 요약 메트릭 ----------
c1, c2, c3 = st.columns(3)
for idx, mode in enumerate(["day","week","month"]):
    with [c1,c2,c3][idx]:
        tab = rank_table(df, mode)
        total_users = tab["유저"].nunique() if not tab.empty else 0
        total_pts = int(tab["포인트"].sum()) if not tab.empty else 0
        label = {"day":"오늘","week":"이번 주","month":"이번 달"}[mode]
        st.markdown(
            f'<div class="metric-lite"><div class="lab">{label} 총 포인트</div>'
            f'<div class="val">{total_pts:,}</div>'
            f'<div class="subtle">{label} 참여 유저: {total_users}명</div></div>',
            unsafe_allow_html=True
        )

st.divider()

# ---------- 개인 순위 카드 ----------
st.markdown("#### 🎯 내 순위")
cc1, cc2, cc3 = st.columns(3)
for idx, mode in enumerate(["day","week","month"]):
    tab = rank_table(df, mode)
    label = {"day":"오늘","week":"이번 주","month":"이번 달"}[mode]
    if not tab.empty and target_user in tab["유저"].values:
        row = tab[tab["유저"] == target_user].iloc[0]
        badge = ribbon(int(row["순위"]), you=True)
        with [cc1,cc2,cc3][idx]:
            st.markdown(
                f'<div class="snapq-card">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<div style="font-weight:800;color:#7dd3fc">{label} • {target_user}</div>'
                f'{badge}</div>'
                f'<div class="subtle" style="margin-top:6px;">포인트 {int(row["포인트"]):,} • 최근7일 {int(row["최근7일"]):,}</div>'
                f'</div>',
                unsafe_allow_html=True
            )
    else:
        with [cc1,cc2,cc3][idx]:
            st.info(f"{label} 기준 데이터가 없거나 `{target_user}`가 아직 기록되지 않았어요.", icon="👀")

st.divider()

# ---------- 상위 N 표 & 그래프 ----------
for mode in ["day","week","month"]:
    label = {"day":"오늘 랭킹","week":"이번 주 랭킹","month":"이번 달 랭킹"}[mode]
    st.markdown(f"#### 🏁 {label}")
    tab = rank_table(df, mode)
    if tab.empty:
        st.info("표시할 데이터가 없습니다.")
        continue

    top = tab.sort_values(["순위","포인트"], ascending=[True, False]).head(top_n).copy()
    # 배지 컬럼
    top["배지"] = [ribbon(r, you=(u==target_user)) for r,u in zip(top["순위"], top["유저"])]

    # 보여줄 표
    show = top[["배지","유저","포인트","최근7일","최근활동"]].copy()
    show = show.rename(columns={"최근7일":"최근 7일","최근활동":"최근 활동"})
    st.write(show.to_html(escape=False, index=False), unsafe_allow_html=True)

    # 그래프(옵션)
    if show_charts:
        fig = px.bar(top, x="유저", y="포인트", text="포인트")
        fig.update_traces(textposition="outside")
        fig.update_layout(margin=dict(l=10,r=10,t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    # 다운로드
    cdl1, cdl2, _ = st.columns([1,1,2])
    with cdl1:
        csv_bytes = top.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            f"{label} CSV 다운로드",
            data=csv_bytes,
            file_name=f"rank_{mode}_{date.today().isoformat()}.csv",
            mime="text/csv",
            use_container_width=True
        )
    with cdl2:
        json_str = top.to_json(orient="records", force_ascii=False)
        st.download_button(
            f"{label} JSON 다운로드",
            data=json_str,
            file_name=f"rank_{mode}_{date.today().isoformat()}.json",
            mime="application/json",
            use_container_width=True
        )

st.caption("© SnapQ Rankings — 경쟁은 가볍게, 꾸준함은 진지하게. 🏁")
