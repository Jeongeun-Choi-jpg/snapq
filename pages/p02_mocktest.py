# pages/p02_mocktest.py
import streamlit as st
from modules.ui_header import top_nav, route_by_query

st.set_page_config(page_title="Mocktest Club", page_icon="🧾", layout="wide", initial_sidebar_state="collapsed")
top_nav(active="club")
target = route_by_query()
if target:
    st.switch_page(target)

st.title("🧾 모의고사 Club")
st.caption("첫 제출: 파트별 틀린 개수만 공개 → 재도전: 선택한 파트 정오표 제공 (데모)")

def clean_ans(s: str) -> str:
    return "".join(ch for ch in s.upper() if ch in "ABCD")

def compare(key: str, user: str):
    key = clean_ans(key)
    user = clean_ans(user)
    n = min(len(key), len(user))
    wrong_idx = [i for i in range(n) if key[i] != user[i]]
    return n, wrong_idx

if "mock_first_done" not in st.session_state:
    st.session_state.mock_first_done = False
if "mock_store" not in st.session_state:
    st.session_state.mock_store = {}

st.page_link("pages/z99_docs_center.py", label="📘 모의고사 가이드 열기", use_container_width=True)
st.divider()

PARTS = [
    ("101–130", "p1"),
    ("131–147", "p2"),
    ("148–175", "p3"),
    ("176–200", "p4"),
]

if not st.session_state.mock_first_done:
    st.subheader("① 첫 제출 — 틀린 개수만 공개")
    st.info("정답키와 응시 답안을 각각 붙여 넣으세요. (A/B/C/D만 인식, 공백·줄바꿈 무시)")

    cols = st.columns(4)
    key_inputs, user_inputs = {}, {}
    for (label, pid), c in zip(PARTS, cols):
        with c:
            st.markdown(f"**{label}**")
            key_inputs[pid] = st.text_area("정답키", key=f"key_{pid}", height=120, label_visibility="collapsed")
            user_inputs[pid] = st.text_area("내 답안", key=f"user_{pid}", height=120, label_visibility="collapsed")

    if st.button("제출", use_container_width=True):
        result_rows = []
        for label, pid in PARTS:
            k, u = key_inputs[pid], user_inputs[pid]
            total, wrong_idx = compare(k, u) if (k and u) else (0, [])
            st.session_state.mock_store[pid] = {"key": clean_ans(k), "user": clean_ans(u), "wrong_idx": wrong_idx, "total": total}
            result_rows.append((label, total, len(wrong_idx)))

        st.success("제출 완료! 아래에 파트별 틀린 개수를 표시합니다.")
        st.markdown("### 결과 요약 (틀린 개수)")
        for label, total, wrong in result_rows:
            st.write(f"- **{label}**: 총 {total}문항 중 **{wrong}개 오답**")

        st.session_state.mock_first_done = True
        st.rerun()

else:
    st.subheader("② 재도전 — 선택한 파트 정오표")
    st.info("처음 제출 이후에는, 한 파트를 선택해 **정오표**를 확인할 수 있습니다.")
    part_labels = [label for label, _ in PARTS]
    choice = st.selectbox("파트를 선택하세요", part_labels)
    pid = dict(PARTS)[choice]

    store = st.session_state.mock_store.get(pid, {"key": "", "user": "", "wrong_idx": [], "total": 0})
    k0, u0 = store.get("key", ""), store.get("user", "")

    c1, c2 = st.columns(2)
    with c1:
        new_key = st.text_area("정답키(수정 가능)", value=k0, height=180)
    with c2:
        new_user = st.text_area("내 답안(수정 가능)", value=u0, height=180)

    if st.button("정오표 보기", use_container_width=True):
        total, wrong_idx = compare(new_key, new_user)
        st.session_state.mock_store[pid] = {"key": clean_ans(new_key), "user": clean_ans(new_user), "wrong_idx": wrong_idx, "total": total}

        if total == 0:
            st.warning("비교할 문항이 없습니다. 정답키/내답안을 입력하세요.")
        else:
            wrong = set(wrong_idx)
            st.success(f"{choice}: 총 {total}문항 비교 완료. 오답 {len(wrong)}개")
            st.markdown("#### 정오표 (문항번호 / 정답 / 내답 / 판정)")
            lines, ck, cu = [], clean_ans(new_key), clean_ans(new_user)
            for i in range(total):
                ans_k = ck[i] if i < len(ck) else "-"
                ans_u = cu[i] if i < len(cu) else "-"
                ok = "✅" if i not in wrong else "❌"
                lines.append(f"{i+1:>3}.  {ans_k} / {ans_u}  {ok}")
            st.code("\n".join(lines), language="text")

    st.divider()
    if st.button("처음 상태로 되돌리기", use_container_width=True):
        st.session_state.mock_first_done = False
        st.session_state.mock_store = {}
        st.experimental_rerun()

st.page_link("pages/z99_docs_center.py", label="📘 모의고사 가이드 다시 보기", use_container_width=True)
