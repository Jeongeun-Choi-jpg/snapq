# pages/p08_reports_dashboard.py
# ---------------------------------------------------------
# SnapQ | Reports Dashboard (완성본 • 날짜타입 안정화)
# - rewards_log.json 기반 리워드/출석 데이터 시각화
# - 날짜/유저/이벤트 필터, 주간·월간 리포트, 누적 포인트 추이
# - 요일/시간대 히트맵, 최근 30일 캘린더 타일, 상위 유저/이벤트
# - CSV/JSON 내보내기, 데이터 품질 점검
# - ✅ 날짜 타입을 'date'로 강제 통일하여 비교 오류 방지
# ---------------------------------------------------------

from __future__ import annotations
import os
import json
import math
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
import contextlib
from typing import List, Dict, Any

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ---------- 기본 설정 ----------
try:
    st.set_page_config(
        page_title="SnapQ • Reports Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# ---------- 상수 & 경로 ----------
TIMEZONE = ZoneInfo("Asia/Seoul")
DATA_DIR = "snapq_data"
REWARDS_FILE = os.path.join(DATA_DIR, "rewards_log.json")

# ---------- 스타일 ----------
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
      .thin { font-weight: 400; opacity: .85; }
      .subtle { color:#93c5fd; font-size:.9rem; }
      .warn { color:#fca5a5; }
      .ok { color:#86efac; }
      .stPlotlyChart { background: transparent; }
    </style>
    """, unsafe_allow_html=True)

neon_css()

# ---------- 데이터 유틸 ----------
def ensure_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_rows() -> List[Dict[str, Any]]:
    ensure_dir()
    if not os.path.exists(REWARDS_FILE):
        return []
    with contextlib.suppress(Exception):
        with open(REWARDS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    return []

def to_df(rows: List[Dict[str, Any]]) -> pd.DataFrame:
    """파일 → DataFrame 변환 + 타입 정규화(날짜는 'date'로 강제)."""
    if not rows:
        return pd.DataFrame(columns=["ts","date","user","event","points","id","meta"])
    df = pd.DataFrame(rows)

    # points 정수화
    df["points"] = pd.to_numeric(df.get("points", 0), errors="coerce").fillna(0).astype(int)

    # ts: timezone-aware datetime
    def _parse_ts(x):
        with contextlib.suppress(Exception):
            t = datetime.fromisoformat(str(x))
            if t.tzinfo is None:
                return t.replace(tzinfo=TIMEZONE)
            return t.astimezone(TIMEZONE)
        return pd.NaT
    df["ts"] = df["ts"].apply(_parse_ts)

    # date: 문자열/타임스탬프 섞여도 모두 'date'로 통일
    # 1) 명시적 date 필드
    def _coerce_date(d):
        with contextlib.suppress(Exception):
            return datetime.strptime(str(d), "%Y-%m-%d").date()
        return pd.NaT
    raw_date = df.get("date")
    parsed_date = raw_date.apply(_coerce_date) if raw_date is not None else pd.Series([pd.NaT]*len(df))

    # 2) date가 비어 있으면 ts에서 보정
    def _fill_from_ts(d, t):
        if isinstance(d, date):
            return d
        if isinstance(t, datetime):
            return t.date()
        return pd.NaT
    df["date"] = [ _fill_from_ts(d, t) for d, t in zip(parsed_date, df["ts"]) ]

    # 최종: pandas 내부 타입 통일(모두 Python date)
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date

    # 파생 컬럼
    df["yyyy_mm"] = df["date"].apply(lambda d: d.strftime("%Y-%m") if pd.notna(d) else None)
    df["week_start"] = df["date"].apply(lambda d: (d - timedelta(days=d.weekday())) if pd.notna(d) else None)  # 월요일 시작
    df["dow"] = df["date"].apply(lambda d: d.weekday() if pd.notna(d) else None)  # 0=Mon
    df["hour"] = df["ts"].apply(lambda t: t.hour if isinstance(t, datetime) else None)
    return df

def fill_demo_if_empty() -> None:
    """데모 데이터 주입(파일이 없거나 비어있을 때만)."""
    rows = load_rows()
    if rows:
        return
    today = datetime.now(TIMEZONE).date()
    demo = []
    users = ["Player", "Alice", "Bob", "Chris"]
    rng = np.random.default_rng(42)
    for d in range(45):
        day = today - timedelta(days=d)
        for u in users:
            if rng.random() < 0.6:  # 60% 확률로 출석
                ts = datetime.combine(day, datetime.min.time()).replace(tzinfo=TIMEZONE) + timedelta(
                    hours=int(rng.integers(7, 23)), minutes=int(rng.integers(0, 59)))
                demo.append({
                    "ts": ts.isoformat(),
                    "date": day.strftime("%Y-%m-%d"),
                    "user": u,
                    "event": "daily_checkin",
                    "points": 10,
                    "meta": {"src":"demo"},
                    "id": f"demo-{u}-{day.isoformat()}",
                })
    ensure_dir()
    with open(REWARDS_FILE, "w", encoding="utf-8") as f:
        json.dump(demo, f, ensure_ascii=False, indent=2)

# 데모 데이터 필요 시 생성
fill_demo_if_empty()

# ---------- 사이드바 필터 ----------
with st.sidebar:
    st.markdown("## 📊 Reports Dashboard")
    st.caption("rewards_log.json 기반 분석 • 날짜/유저/이벤트 필터")
    rows = load_rows()
    if not rows:
        st.warning("데이터 파일이 비어있습니다. p07에서 출석 찍고 다시 와주세요.")
    df = to_df(rows)

    # 기본 기간: 최근 30일 (df에 실제 데이터가 있으면 그 최댓값 기준)
    if len(df) and df["date"].notna().any():
        max_date = max([d for d in df["date"] if isinstance(d, date)])
        min_date = max_date - timedelta(days=29)
    else:
        max_date = datetime.now(TIMEZONE).date()
        min_date = max_date - timedelta(days=29)

    # Streamlit date_input은 Python date를 반환 → 바로 비교 가능
    date_range = st.date_input("조회 기간", (min_date, max_date))
    if isinstance(date_range, tuple) and len(date_range) == 2:
        d_start, d_end = date_range
    else:
        d_start, d_end = min_date, max_date

    all_users = sorted([u for u in df["user"].dropna().unique().tolist()])
    sel_users = st.multiselect("유저 선택(복수 가능)", options=all_users, default=all_users)
    all_events = sorted([e for e in df["event"].dropna().unique().tolist()])
    sel_events = st.multiselect("이벤트 타입", options=all_events, default=all_events)

    st.markdown("---")
    st.markdown("#### 내보내기")
    export_raw = st.checkbox("필터 적용된 원본만 내보내기", value=True)

# ---------- 필터 적용 (✅ 날짜는 모두 date 타입 사용) ----------
if len(df):
    mask = (
        (df["date"] >= d_start) &
        (df["date"] <= d_end) &
        (df["user"].isin(sel_users) if sel_users else True) &
        (df["event"].isin(sel_events) if sel_events else True)
    )
    fdf = df.loc[mask].copy()
else:
    fdf = df.copy()

# ---------- 헤더 ----------
st.markdown("### 📊 SnapQ Reports Dashboard — 리워드/출석 분석")
st.caption("출석은 기본, 꾸준함은 실력. 기간/유저/이벤트 필터로 리포트를 확인하세요.")

# ---------- 요약 메트릭 ----------
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    total_pts = int(fdf["points"].sum()) if len(fdf) else 0
    st.markdown(f'<div class="metric-lite"><div class="lab">총 포인트(필터)</div><div class="val">{total_pts:,}</div></div>', unsafe_allow_html=True)
with col2:
    total_events = int(fdf.shape[0]) if len(fdf) else 0
    st.markdown(f'<div class="metric-lite"><div class="lab">총 이벤트 수</div><div class="val">{total_events:,}</div></div>', unsafe_allow_html=True)
with col3:
    unique_users = fdf["user"].nunique() if len(fdf) else 0
    st.markdown(f'<div class="metric-lite"><div class="lab">참여 유저 수</div><div class="val">{unique_users}</div></div>', unsafe_allow_html=True)
with col4:
    if len(fdf):
        last7 = fdf[fdf["date"] >= (d_end - timedelta(days=6))]
        last7_sum = int(last7["points"].sum())
    else:
        last7_sum = 0
    st.markdown(f'<div class="metric-lite"><div class="lab">최근 7일 포인트</div><div class="val">{last7_sum:,}</div></div>', unsafe_allow_html=True)
with col5:
    if len(fdf):
        days = max(1, (d_end - d_start).days + 1)
        avg_daily = round(fdf.shape[0] / days, 2)
    else:
        avg_daily = 0
    st.markdown(f'<div class="metric-lite"><div class="lab">일 평균 이벤트</div><div class="val">{avg_daily}</div></div>', unsafe_allow_html=True)

st.divider()

# ---------- 섹션 1: 일별 포인트/이벤트 추이 ----------
st.markdown("#### 📈 일별 추이 (포인트 & 이벤트 수)")
if len(fdf):
    daily = fdf.groupby("date").agg(points=("points","sum"), events=("id","count")).reset_index()
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(x=daily["date"], y=daily["events"], name="이벤트 수", opacity=0.6))
    fig1.add_trace(go.Scatter(x=daily["date"], y=daily["points"], name="포인트(합)", mode="lines+markers"))
    fig1.update_layout(margin=dict(l=10,r=10,t=20,b=10), legend=dict(orientation="h"))
    st.plotly_chart(fig1, use_container_width=True)
else:
    st.info("표시할 데이터가 없습니다. 기간/필터를 조정하세요.")

# ---------- 섹션 2: 주간/월간 리포트 ----------
cA, cB = st.columns(2)
with cA:
    st.markdown("#### 🗓️ 주간 리포트")
    if len(fdf):
        w = fdf.groupby(["week_start"]).agg(points=("points","sum"), events=("id","count")).reset_index()
        w = w.sort_values("week_start")
        fig2 = px.bar(w, x="week_start", y="points", hover_data=["events"], labels={"week_start":"주(월 시작)", "points":"포인트"})
        fig2.update_layout(margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("데이터 없음")

with cB:
    st.markdown("#### 📅 월간 리포트")
    if len(fdf):
        m = fdf.groupby("yyyy_mm").agg(points=("points","sum"), events=("id","count")).reset_index()
        m = m.sort_values("yyyy_mm")
        fig3 = px.line(m, x="yyyy_mm", y="points", markers=True, labels={"yyyy_mm":"월", "points":"포인트"})
        fig3.update_layout(margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("데이터 없음")

# ---------- 섹션 3: 요일/시간대 히트맵 ----------
st.markdown("#### 🔥 요일 × 시간대 히트맵 (이벤트 수)")
if len(fdf) and fdf["hour"].notna().any():
    pivot = fdf.pivot_table(index="dow", columns="hour", values="id", aggfunc="count", fill_value=0)
    pivot = pivot.sort_index()  # 0=Mon
    dow_map = {0:"Mon",1:"Tue",2:"Wed",3:"Thu",4:"Fri",5:"Sat",6:"Sun"}
    pivot.index = [dow_map.get(i,str(i)) for i in pivot.index]
    fig4 = px.imshow(pivot, aspect="auto", labels=dict(x="시간", y="요일", color="이벤트 수"))
    fig4.update_layout(margin=dict(l=10,r=10,t=20,b=10))
    st.plotly_chart(fig4, use_container_width=True)
else:
    st.info("시간 정보가 부족하여 히트맵을 생성할 수 없습니다.")

# ---------- 섹션 4: 최근 30일 캘린더 타일 ----------
st.markdown("#### 🧊 최근 30일 캘린더 타일 (일별 이벤트 수)")
if len(fdf):
    last30 = fdf[fdf["date"] >= (d_end - timedelta(days=29))].copy()
    cal = last30.groupby("date")["id"].count().reindex(
        pd.date_range(d_end - timedelta(days=29), d_end, freq="D").date, fill_value=0
    )
    tile = pd.DataFrame({"date": cal.index, "events": cal.values})
    tile["dow"] = [d.weekday() for d in tile["date"]]
    tile["week"] = (tile["date"] - tile["date"].min()).days // 7
    fig5 = px.scatter(
        tile, x="week", y="dow", size="events", size_max=35, color="events",
        hover_name="date", labels={"week":"주 인덱스","dow":"요일","events":"이벤트 수"},
    )
    fig5.update_yaxes(
        tickmode="array",
        tickvals=[0,1,2,3,4,5,6],
        ticktext=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
        autorange="reversed"
    )
    fig5.update_layout(margin=dict(l=10,r=10,t=20,b=10))
    st.plotly_chart(fig5, use_container_width=True)
else:
    st.info("데이터 없음")

# ---------- 섹션 5: 상위 유저 / 상위 이벤트 ----------
c1, c2 = st.columns(2)
with c1:
    st.markdown("#### 🏆 포인트 TOP 유저")
    if len(fdf):
        top_users = fdf.groupby("user")["points"].sum().sort_values(ascending=False).head(10).reset_index()
        fig6 = px.bar(top_users, x="user", y="points", text="points", labels={"user":"유저","points":"포인트"})
        fig6.update_traces(textposition="outside")
        fig6.update_layout(margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig6, use_container_width=True)
    else:
        st.info("데이터 없음")

with c2:
    st.markdown("#### 🧩 이벤트 유형 분포")
    if len(fdf):
        ev = fdf.groupby("event")["id"].count().sort_values(ascending=False).reset_index()
        fig7 = px.pie(ev, names="event", values="id")
        fig7.update_layout(margin=dict(l=10,r=10,t=20,b=10))
        st.plotly_chart(fig7, use_container_width=True)
    else:
        st.info("데이터 없음")

st.divider()

# ---------- 섹션 6: 테이블 + 내보내기 ----------
st.markdown("#### 📜 상세 테이블")
if len(fdf):
    view_df = fdf[["date","ts","user","event","points","id"]].sort_values("ts", ascending=False)
    view_df = view_df.rename(columns={
        "date":"날짜","ts":"기록시간","user":"유저","event":"이벤트","points":"포인트","id":"기록ID"
    })
    st.dataframe(view_df, use_container_width=True, hide_index=True)

    exp = st.expander("원본(JSON) 보기", expanded=False)
    with exp:
        subset_rows = fdf[["ts","date","user","event","points","meta","id"]].to_dict(orient="records")
        st.code(json.dumps(subset_rows, ensure_ascii=False, indent=2), language="json")

    cdl1, cdl2, cdl3 = st.columns([1,1,2])
    with cdl1:
        st.download_button(
            "CSV 다운로드",
            data=view_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"reports_filtered_{d_start}_{d_end}.csv",
            mime="text/csv",
            use_container_width=True
        )
    with cdl2:
        out_json = json.dumps(subset_rows, ensure_ascii=False, indent=2)
        st.download_button(
            "JSON 다운로드",
            data=out_json,
            file_name=f"reports_filtered_{d_start}_{d_end}.json",
            mime="application/json",
            use_container_width=True
        )
    with cdl3:
        st.info("TIP) 관리자 보고서 공유용으로 CSV/JSON을 활용하세요.", icon="📎")
else:
    st.warning("표시할 데이터가 없습니다.", icon="⚠️")

st.divider()

# ---------- 섹션 7: 데이터 품질 점검(간단) ----------
st.markdown("#### 🧪 데이터 품질 점검")
if len(fdf):
    issues = []
    # 1) ID 중복
    dup_ids = fdf["id"][fdf["id"].duplicated(keep=False)].unique().tolist()
    if dup_ids:
        issues.append(f"ID 중복 의심: {len(dup_ids)}건")

    # 2) 음수 포인트
    neg_points = fdf[fdf["points"] < 0]
    if len(neg_points):
        issues.append(f"음수 포인트 {len(neg_points)}건")

    # 3) 미래 시각(시스템 시간 오차)
    future_ts = fdf[fdf["ts"] > datetime.now(TIMEZONE) + timedelta(minutes=2)]
    if len(future_ts):
        issues.append(f"미래 시각 기록 {len(future_ts)}건")

    if issues:
        st.error("⚠️ 품질 이슈 발견:\n- " + "\n- ".join(issues))
        with st.expander("관련 레코드 보기", expanded=False):
            if dup_ids:
                st.write("중복 ID 샘플")
                st.dataframe(fdf[fdf["id"].isin(dup_ids)][["ts","user","event","points","id"]].head(50), use_container_width=True)
            if len(neg_points):
                st.write("음수 포인트 샘플")
                st.dataframe(neg_points[["ts","user","event","points","id"]].head(50), use_container_width=True)
            if len(future_ts):
                st.write("미래 시각 샘플")
                st.dataframe(future_ts[["ts","user","event","points","id"]].head(50), use_container_width=True)
    else:
        st.success("✅ 특이사항 없음: 중복/음수/미래시각 이상치가 보이지 않습니다.")
else:
    st.info("데이터가 없어 점검을 생략합니다.")

st.caption("© SnapQ Reports — 데이터는 쌓이고, 실력은 오른다. 📈")
