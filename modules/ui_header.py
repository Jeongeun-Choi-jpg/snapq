# modules/ui_header.py
import streamlit as st

# 상단 네비 라벨 (게이미피케이션)
PAGES = [
    ("P4", "pages/p04_listening_p4.py", "🎧 리스닝 전장"),
    ("VOCA", "pages/p05_vocab_arena.py", "💡 어휘 아레나"),
    ("Grammar", "pages/p05_grammar_p5.py", "⚙️ 문법 공방"),
    ("P7", "pages/p03_reading_p7.py", "📖 독해 전장"),
    ("Mock", "pages/p02_mocktest.py", "🧾 모의고사 클럽"),
    ("Armory", "pages/p07_reward_center.py", "🗃️ 무기고"),
    ("My Center", "pages/z99_docs_center.py", "📚 작전 지령실"),
]

def _inject_css_compact():
    st.markdown(
        """
        <style>
        /* 사이드바, 접기버튼 제거 */
        [data-testid="stSidebar"], [data-testid="stSidebarNav"], [data-testid="collapsedControl"]{display:none !important;}
        /* 화면 폭을 폰게임 느낌으로 타이트하게 (중앙 정렬) */
        .block-container{max-width:900px; margin:0 auto; padding-top:0.6rem !important;}
        /* 상단 네비를 고정/얇게 */
        .snapq-topnav{position:sticky; top:0; z-index:999; backdrop-filter:saturate(180%) blur(10px);
            background:rgba(255,255,255,.75); border-bottom:1px solid rgba(0,0,0,.06); padding:.35rem .4rem;}
        .snapq-row{display:flex; gap:.45rem; align-items:center; justify-content:space-between; flex-wrap:wrap;}
        .snapq-logo{font-weight:700; letter-spacing:.2px; opacity:.9}
        .snapq-tabs{display:flex; gap:.35rem; flex-wrap:wrap}
        .snapq-tabs a{font-size:.92rem; padding:.3rem .65rem; border:1px solid rgba(0,0,0,.08); border-radius:999px; text-decoration:none}
        .snapq-tabs a:hover{transform:translateY(-1px)}
        .is-active{background:#0ea5e9; color:#fff !important; border-color:#0ea5e9}
        /* 카드 가독성 */
        .snapq-card{border:1px solid rgba(0,0,0,.06); border-radius:14px; padding:12px 14px}
        h1, h2, h3{letter-spacing:.2px}
        </style>
        """,
        unsafe_allow_html=True,
    )

def top_nav(active: str = ""):
    _inject_css_compact()
    key = active.lower()

    # 상단 네비 렌더
    st.markdown('<div class="snapq-topnav"><div class="snapq-row">', unsafe_allow_html=True)
    st.markdown('<div class="snapq-logo">🔥 SnapQ Arena</div>', unsafe_allow_html=True)

    # 탭
    links = []
    for short, path, _full in PAGES:
        is_active = key and (key in short.lower() or key in path.lower() or key in _full.lower())
        cls = "is-active" if is_active else ""
        links.append(f'<a class="{cls}" href="/?page={path}">{short}</a>')
    st.markdown(f'<div class="snapq-tabs">{"".join(links)}</div>', unsafe_allow_html=True)

    st.markdown('</div></div>', unsafe_allow_html=True)

def route_by_query():
    return st.query_params.get("page", None)
