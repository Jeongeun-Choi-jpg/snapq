# pages/p07_reward_center.py
import json
from pathlib import Path
import streamlit as st
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="Armory", page_icon="🗃️", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="arm")
target = route_by_query()
if target:
    st.switch_page(target)

st.title("🗃️ 무기저장고 (My Arsenal)")
st.caption("틀린 단어 / 문장 / 보상 아이템 관리 — 비밀무기 리스트")

DATA_PATH = Path("snapq_data/secret_weapon_words.json")

def load_weapons():
    try:
        if DATA_PATH.exists():
            return json.loads(DATA_PATH.read_text(encoding="utf-8"))
    except Exception as e:
        st.error(f"데이터 불러오기 오류: {e}")
    return []

def save_weapons(data):
    try:
        DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return True
    except Exception as e:
        st.error(f"저장 실패: {e}")
        return False

weapons = load_weapons()
st.markdown(f"### 현재 무기 수: **{len(weapons)}**개")

if not weapons:
    st.info("아직 저장된 무기가 없습니다. (VOCA / P7 등에서 오답 시 자동 저장 예정)")
else:
    for i, item in enumerate(weapons):
        with st.expander(f"🔹 {i+1}. {item.get('word','(단어 없음)')}"):
            st.write(f"📖 예문: {item.get('sentence','(없음)')}")
            st.write(f"💡 의미: {item.get('meaning','(없음)')}")
            if st.button("🧹 삭제", key=f"del_{i}", use_container_width=True):
                weapons.pop(i)
                save_weapons(weapons)
                st.rerun()

st.divider()
with st.expander("➕ 테스트용 무기 추가"):
    w = st.text_input("단어", key="add_word")
    s = st.text_area("예문", key="add_sent")
    m = st.text_input("의미", key="add_mean")
    if st.button("추가", use_container_width=True):
        if not w:
            st.warning("단어를 입력해주세요.")
        else:
            weapons.append({"word": w, "sentence": s, "meaning": m})
            if save_weapons(weapons):
                st.success("✅ 저장 완료! 목록이 갱신됩니다.")
                st.rerun()

st.page_link("pages/z99_docs_center.py", label="📘 리워드·무기고 가이드 열기", use_container_width=True)
