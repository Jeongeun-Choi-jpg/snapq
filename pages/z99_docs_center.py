# pages/z99_docs_center.py
import streamlit as st
from pathlib import Path
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="My Center — Docs", page_icon="📖", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="center")
target = route_by_query()
if target:
    st.switch_page(target)

DOCS_DIR = Path("snapq_docs")

st.title("📖 작전 지령실 — Docs")
st.caption("SnapQ 운영·학습 가이드를 한 곳에서 보기 (폴더 자동 스캔)")

if not DOCS_DIR.exists():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DOCS_DIR.glob("*.md"))
if not files:
    st.warning("`snapq_docs` 폴더에 .md 파일을 넣어주세요. (12개 가이드)")
else:
    names = [f.name for f in files]
    choice = st.selectbox("문서를 선택하세요", names)
    path = DOCS_DIR / choice
    st.divider()
    try:
        text = path.read_text(encoding="utf-8")
        st.markdown(text)
    except Exception as e:
        st.error(f"문서를 불러오지 못했습니다: {e}")
