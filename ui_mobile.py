# ui_mobile.py
from __future__ import annotations
import streamlit as st
from dataclasses import dataclass

NAV = [
    ("/pages/p04_listening_p4",     "🎧 P4: Listening Lounge",      "p4"),
    ("/pages/p05_vocab_quiz",       "🧠 P5: Vocab Lab",             "p5v"),
    ("/pages/p05_grammar_arena",    "🛠️ P5: Grammar Forge",         "p5g"),
    ("/p03_reading_p7",             "📚 P7: Reading Battlefield",   "p7"),
    ("/pages/p00_club_gate",        "🔒 Mocktest Club",             "club"),
    ("/pages/p07_reward_center",    "🧰 Armory",                    "arm"),
    ("/pages/p08_reports_dashboard","🧭 My Center",                 "center"),
]

@dataclass
class UI:
    def inject_base_css(self):
        st.markdown("""
        <style>
          [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"]{display:none!important;}
          header [data-testid="stToolbar"]{display:none!important;}
          :root{ --sq-primary:#0f172a; --sq-accent:#6C5CE7; --sq-muted:#667085; --sq-pill:#F2F4F7; }
          html,body,[class*="css"]{font-size:16px;}
          .block-container{padding-top:74px; padding-bottom:5.5rem;}
          h1,h2,h3{color:var(--sq-primary); letter-spacing:-.2px;}
          .sq-title{font-size:28px;font-weight:800;margin:.25rem 0 .5rem;}
          .sq-sub{color:var(--sq-muted);font-size:13px;margin-bottom:.5rem;}

          .sq-topdock{position:fixed;top:0;left:0;right:0;z-index:10000;
                      background:#ffffffcc;backdrop-filter:blur(8px);border-bottom:1px solid #eef2f7;}
          .sq-topnav{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:10px 16px;}
          .sq-topnav a{ text-decoration:none;font-weight:800;color:#111827;background:var(--sq-pill);
                        border:1px solid #e5e7eb;padding:8px 12px;border-radius:999px;white-space:nowrap;}
          .sq-topnav a.active{ background:#0f172a;color:#fff;border-color:#0f172a;}
          .sq-badge{font-size:11px;margin-left:6px;padding:2px 6px;border-radius:999px;background:#fee2e2;color:#991b1b;}
          .sq-badge.ok{ background:#dcfce7;color:#166534; }

          .stButton>button{height:48px;border-radius:14px;font-weight:800;}
          .sq-card{background:#fff;border-radius:16px;padding:12px 14px;box-shadow:0 1px 6px rgba(0,0,0,.06);}
          @media (min-width:768px){ .sq-title{font-size:30px;} html,body,[class*="css"]{font-size:17px;} }
        </style>
        """, unsafe_allow_html=True)

    def top_nav(self, active:str):
        club_ok = st.session_state.get("club_ok", False)
        chips = []
        for href, label, key in NAV:
            cls = "active" if key==active else ""
            if key == "club":
                badge = f"<span class='sq-badge {'ok' if club_ok else ''}'>{'OPEN' if club_ok else 'LOCKED'}</span>"
            else:
                badge = ""
            chips.append(f"<a class='{cls}' href='{href}' target='_self'>{label}{badge}</a>")
        st.markdown("<div class='sq-topdock'><div class='sq-topnav'>"+ " ".join(chips) +"</div></div>", unsafe_allow_html=True)

    def page_header(self, emoji:str, title:str, subtitle:str=""):
        st.markdown(f"<div class='sq-title'>{emoji} {title}</div>", unsafe_allow_html=True)
        if subtitle: st.markdown(f"<div class='sq-sub'>{subtitle}</div>", unsafe_allow_html=True)

ui = UI()
