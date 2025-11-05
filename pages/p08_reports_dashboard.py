# pages/p08_reports_dashboard.py
import json
from pathlib import Path
import streamlit as st
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="Reports Center", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="report")
target = route_by_query()
if target:
    st.switch_page(target)

st.title("📊 리포트 센터")
st.caption("일간 / 주간 / 월간 요약 + 최근 10회 기록 (데모)")

def load_json(path: Path):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        st.error(f"데이터 로드 오류: {e}")
    return []

DATA_DIR = Path("snapq_data")
STATS_PATH = DATA_DIR / "quiz_stats.json"

rows = load_json(STATS_PATH)
if not isinstance(rows, list):
    rows = []

total = len(rows)
avg_rate = sum(r.get("correct_rate", 0) for r in rows) / total if total else 0
avg_score = sum(r.get("score", 0) for r in rows) / total if total else 0

c1, c2, c3 = st.columns(3)
with c1:
    st.metric("총 활동 횟수", total)
with c2:
    st.metric("평균 정답률", f"{avg_rate:.1f}%")
with c3:
    st.metric("평균 점수", f"{avg_score:.1f}")

st.divider()
st.subheader("🗂️ 최근 10회 기록")
if total == 0:
    st.info("기록이 아직 없습니다. 먼저 VOCA나 P7을 플레이해보세요.")
else:
    st.dataframe(rows[-10:], use_container_width=True, hide_index=True)

st.page_link("pages/z99_docs_center.py", label="📘 리포트 대시보드 가이드 열기", use_container_width=True)
