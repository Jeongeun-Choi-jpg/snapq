# pages/p05_vocab_quiz.py
from __future__ import annotations
import json, random
from datetime import datetime, timedelta
from pathlib import Path
import streamlit as st
from ui_mobile import ui

st.set_page_config(page_title="SnapQ • Vocab Lab", page_icon="🧠", layout="centered",
                   initial_sidebar_state="collapsed")
ui.inject_base_css()
ui.top_nav(active="p5v")
ui.page_header("🧠", "P5: Vocab Lab", "틀린 단어는 Armory(무기고)에 자동 저장됩니다.")

APP = Path(__file__).resolve().parents[1]
DATA = APP / "data" / "user"; DATA.mkdir(parents=True, exist_ok=True)
WB = DATA / "secret_weapon_words.json"
STATS = DATA / "quiz_stats.json"
KST = timedelta(hours=9)

def load_json(p, d):
    try:
        if p.exists(): return json.load(p.open("r", encoding="utf-8"))
    except: pass
    return d
def save_json(p, x): json.dump(x, p.open("w", encoding="utf-8"), ensure_ascii=False, indent=2)

POOL = [
    ("resilient","회복력 있는"), ("mitigate","완화하다"), ("burgeoning","급증하는"),
    ("meticulous","세심한"), ("feasible","실현 가능한"), ("alleviate","완화하다"),
    ("pledge","서약하다"), ("scarcity","부족, 희소"), ("albeit","비록 ~일지라도"),
    ("pragmatic","실용적인"),
]

ss = st.session_state
ss.v_idx = ss.get("v_idx", 0)
ss.v_score = ss.get("v_score", 0)
ss.v_seed = ss.get("v_seed", random.randint(0,999999))
random.seed(ss.v_seed)
ITEMS = random.sample(POOL, k=min(8, len(POOL)))

def ask(i:int):
    w, m = ITEMS[i]
    wrong = [mm for _,mm in POOL if mm != m]
    opts = random.sample(wrong, 3) + [m]; random.shuffle(opts)
    st.markdown(f"#### Q{i+1}. **{w}** 의 의미는?")
    ans = st.radio("보기", opts, index=None, key=f"r{i}")
    if st.button("제출", use_container_width=True, key=f"s{i}"):
        if ans is None: st.warning("보기 하나를 선택하세요.")
        else:
            if ans == m:
                st.success("정답!")
                ss.v_score += 1
            else:
                st.error(f"오답! 정답: {m}")
                wb = load_json(WB, [])
                wb.append({"word":w, "meaning":m, "note":"Vocab 오답",
                           "added_at":(datetime.utcnow()+KST).strftime("%Y-%m-%d")})
                save_json(WB, wb)
            ss.v_idx = i+1
            st.rerun()

if ss.v_idx < len(ITEMS):
    ask(ss.v_idx)
else:
    total = len(ITEMS)
    st.success(f"점수: {ss.v_score}/{total}")
    rows = load_json(STATS, [])
    rows.append({
        "date": (datetime.utcnow()+KST).strftime("%Y-%m-%d"),
        "module":"Vocab","category":"공통","level":1,
        "correct_rate": int(ss.v_score/total*100),"score":500+ss.v_score*10})
    save_json(STATS, rows)

    c1,c2 = st.columns(2)
    with c1:
        if st.button("다시 풀기", use_container_width=True):
            ss.v_idx, ss.v_score, ss.v_seed = 0,0,random.randint(0,999999); st.rerun()
    with c2:
        st.page_link("pages/p07_reward_center.py", label="Armory로", icon="🧰", use_container_width=True)
