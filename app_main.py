import streamlit as st

# SnapQ Main Hub v1.0 — 첫 실행화면

st.set_page_config(
    page_title="SnapQ Arena 🧠",
    layout="wide",
    page_icon="🔥"
)

# --- 상단 제목 영역 ---
st.markdown("<h1 style='text-align:center; color:#00FFAA;'>🔥 SnapQ Arena Main Hub 🔥</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align:center; color:gray;'>폰게임보다 재밌는 영어 훈련 플랫폼</h4>", unsafe_allow_html=True)
st.divider()

# --- 사이드바 메뉴 ---
st.sidebar.header("🎮 메뉴 선택")
menu = st.sidebar.radio(
    "학습 모듈로 이동",
    [
        "🏠 홈 화면",
        "🧾 모의고사 존 (P5·P6·P7)",
        "📖 독해 전장 (P7 Reading)",
        "🎧 리스닝 전장 (P4 Listening)",
        "⚙️ 문법 훈련소 (Grammar)",
        "💡 어휘 아레나 (Vocab)",
        "🎁 리워드 센터 (Rewards)",
        "📊 리포트 대시보드 (Reports)"
    ]
)

# --- 홈 화면 ---
if menu == "🏠 홈 화면":
    st.success("🎯 환영합니다! SnapQ Arena에 오신 것을 환영합니다!")
    st.write("여기서는 여러분의 영어 감각을 훈련하고, 자동 리포트를 받을 수 있어요.")
    st.info("👆 왼쪽 메뉴에서 모의고사나 훈련존을 선택해 시작하세요.")
    st.image("https://cdn.pixabay.com/photo/2021/10/12/14/49/arcade-6702730_1280.jpg", caption="SnapQ Arena")

# --- 각 모듈별 페이지 연결 자리 (아직 빈 화면) ---
elif menu == "🧾 모의고사 존 (P5·P6·P7)":
    st.header("🧾 모의고사 존")
    st.write("👉 이 화면은 p02_mocktest.py에서 연결됩니다. (다음 단계에서 구현!)")

elif menu == "📖 독해 전장 (P7 Reading)":
    st.header("📖 독해 전장")
    st.write("👉 이 화면은 p03_reading_p7.py와 연결됩니다.")

elif menu == "🎧 리스닝 전장 (P4 Listening)":
    st.header("🎧 리스닝 전장")
    st.write("👉 이 화면은 p04_listening_p4.py와 연결됩니다.")

elif menu == "⚙️ 문법 훈련소 (Grammar)":
    st.header("⚙️ 문법 훈련소")
    st.write("👉 이 화면은 p05_grammar_arena.py에서 연결됩니다.")

elif menu == "💡 어휘 아레나 (Vocab)":
    st.header("💡 어휘 아레나")
    st.write("👉 이 화면은 p06_vocab_arena.py와 연결됩니다.")

elif menu == "🎁 리워드 센터 (Rewards)":
    st.header("🎁 리워드 센터")
    st.write("👉 이 화면은 p07_reward_center.py에서 연결됩니다.")

elif menu == "📊 리포트 대시보드 (Reports)":
    st.header("📊 리포트 대시보드")
    st.write("👉 이 화면은 p08_reports_dashboard.py에서 연결됩니다.")

st.divider()
st.caption("© 2025 SnapQ Arena | Designed by 최샘")
