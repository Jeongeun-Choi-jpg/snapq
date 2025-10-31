# modules/ui_header.py
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import streamlit as st
from modules.notifier import get_inbox

def render_header():
    uid = st.session_state.get("user_id","").strip()
    if not uid:
        return
    unread = len([m for m in get_inbox(uid, unread_only=True)])
    with st.container():
        cols = st.columns([6,1])
        with cols[1]:
            if st.page_link is not None:
                # Streamlit 1.40+ page_link 사용 가능 시
                st.page_link("pages/p09_inbox.py", label=f"🔔 {unread}", use_container_width=True)
            else:
                st.markdown(f"**🔔 {unread}**")
