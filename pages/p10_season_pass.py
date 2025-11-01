# pages/p10_season_pass.py
# SnapQ Season Pass — 완전 교체본 (기존 코드 모두 삭제 후 이 파일 그대로 붙여 쓰세요)
# 데이터 저장 위치: data/seasons.json, data/reward_logs.json
# 활성 시즌이 없으면 '이번 달 시즌'을 자동 생성·활성화합니다.

import os
import json
import uuid
from datetime import datetime, date, timedelta
from collections import defaultdict

import streamlit as st

# ─────────────────────────────────────────────────────────────
# 경로/상수
# ─────────────────────────────────────────────────────────────
DATA_DIR = "data"
SEASONS_FILE = os.path.join(DATA_DIR, "seasons.json")
REWARD_LOGS_FILE = os.path.join(DATA_DIR, "reward_logs.json")

KST_OFFSET = timedelta(hours=9)  # Asia/Seoul

TIERS = [
    {"name": "Bronze", "min": 0},
    {"name": "Silver", "min": 500},
    {"name": "Gold", "min": 1200},
    {"name": "Platinum", "min": 2500},
    {"name": "Diamond", "min": 5000},
    {"name": "Master", "min": 8000},
    {"name": "Grandmaster", "min": 12000},
]

# ─────────────────────────────────────────────────────────────
# 파일 IO 유틸
# ─────────────────────────────────────────────────────────────
def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def _load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def _save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ─────────────────────────────────────────────────────────────
# 시즌 데이터
# ─────────────────────────────────────────────────────────────
def _empty_seasons_state():
    return {"seasons": [], "active_season_id": None}

def load_seasons():
    _ensure_data_dir()
    return _load_json(SEASONS_FILE, _empty_seasons_state())

def save_seasons(state):
    _ensure_data_dir()
    _save_json(SEASONS_FILE, state)

def month_range(d: date):
    start = d.replace(day=1)
    if start.month == 12:
        nxt = start.replace(year=start.year + 1, month=1, day=1)
    else:
        nxt = start.replace(month=start.month + 1, day=1)
    end = nxt - timedelta(days=1)
    return start, end

def create_season(name: str, start_d: date, end_d: date, activate=False):
    state = load_seasons()
    season_id = str(uuid.uuid4())
    season = {
        "id": season_id,
        "name": name,
        "start_date": start_d.isoformat(),
        "end_date": end_d.isoformat(),
        "is_active": bool(activate),
        "created_at": datetime.utcnow().isoformat(),
    }
    if activate:
        for s in state["seasons"]:
            s["is_active"] = False
        state["active_season_id"] = season_id
    state["seasons"].append(season)
    save_seasons(state)
    return season

def activate_season(season_id: str):
    state = load_seasons()
    ok = False
    for s in state["seasons"]:
        if s["id"] == season_id:
            s["is_active"] = True
            ok = True
            state["active_season_id"] = season_id
        else:
            s["is_active"] = False
    if ok:
        save_seasons(state)
    return ok

def get_active_season():
    state = load_seasons()
    active_id = state.get("active_season_id")
    if not active_id:
        return None
    for s in state["seasons"]:
        if s["id"] == active_id and s.get("is_active"):
            return s
    return None

def get_or_bootstrap_current_month_season():
    active = get_active_season()
    if active:
        return active
    today = (datetime.utcnow() + KST_OFFSET).date()
    s, e = month_range(today)
    name = f"{today.year}-{today.month:02d} 시즌"
    return create_season(name, s, e, activate=True)

# ─────────────────────────────────────────────────────────────
# 리워드 로그
# ─────────────────────────────────────────────────────────────
def load_reward_logs():
    _ensure_data_dir()
    return _load_json(REWARD_LOGS_FILE, [])

def parse_ts(ts_str: str):
    try:
        return datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
    except Exception:
        return datetime.utcnow()

def _in_range(ts: datetime, start_d: date, end_d: date):
    d = (ts + KST_OFFSET).date()
    return start_d <= d <= end_d

def filter_logs_for_season(all_logs, season):
    sid = season["id"]
    start_d = date.fromisoformat(season["start_date"])
    end_d = date.fromisoformat(season["end_date"])
    out = []
    for log in all_logs:
        meta = log.get("meta") or {}
        ts = parse_ts(log.get("timestamp") or datetime.utcnow().isoformat())
        if meta.get("season_id"):               # 명시 시즌 매칭 우선
            if meta["season_id"] == sid:
                out.append(log)
        else:                                   # 과거 로그 호환: 날짜 범위로 판단
            if _in_range(ts, start_d, end_d):
                out.append(log)
    return out

# ─────────────────────────────────────────────────────────────
# 랭킹/티어 계산
# ─────────────────────────────────────────────────────────────
def aggregate_points_by_user(season_logs):
    score_by = defaultdict(int)
    name_by = {}
    for lg in season_logs:
        uid = str(lg.get("user_id") or "unknown")
        uname = lg.get("user_name") or uid
        pts = int(lg.get("points") or 0)
        score_by[uid] += pts
        name_by[uid] = uname
    items = [{"user_id": u, "user_name": name_by.get(u, u), "points": p}
             for u, p in score_by.items()]
    items.sort(key=lambda x: x["points"], reverse=True)
    rank = 1
    prev = None
    for i, r in enumerate(items):
        if prev is None or r["points"] < prev:
            rank = i + 1
        r["rank"] = rank
        prev = r["points"]
    return items

def pick_tier(points: int):
    cur = TIERS[0]
    for t in TIERS:
        if points >= t["min"]:
            cur = t
        else:
            break
    nxt = None
    for t in TIERS:
        if points < t["min"]:
            nxt = t
            break
    return cur, nxt

def current_user_identity():
    uid = st.session_state.get("user_id") or "guest"
    uname = st.session_state.get("user_name") or "Guest"
    return str(uid), str(uname)

# ─────────────────────────────────────────────────────────────
# UI 파트
# ─────────────────────────────────────────────────────────────
def ui_header(season):
    c1, c2, c3 = st.columns([3, 2, 2])
    with c1:
        st.subheader(f"🔥 Season Pass — {season['name']}")
        st.caption(
            f"기간: {season['start_date']} ~ {season['end_date']}  |  "
            + ("상태: ✅ 활성화됨" if season.get("is_active") else "상태: ⏸ 비활성")
        )
    with c2:
        if st.button("새로고침 / Recalc", use_container_width=True):
            st.rerun()
    with c3:
        st.info("리워드 적립 후 이 페이지에서 시즌 포인트/랭킹/티어가 즉시 반영됩니다.", icon="📈")

def ui_my_panel(season_logs, leaderboard):
    uid, _ = current_user_identity()
    mine = next((r for r in leaderboard if r["user_id"] == uid), None)
    my_pts = mine["points"] if mine else 0
    my_rank = mine["rank"] if mine else "—"
    cur_tier, next_tier = pick_tier(my_pts)

    st.markdown("### 🧑‍🚀 내 시즌 현황")
    a, b, c = st.columns(3)
    a.metric("내 포인트", f"{my_pts:,}")
    b.metric("내 랭크", f"{my_rank}")
    c.metric("내 티어", cur_tier["name"])

    if next_tier:
        need = max(0, next_tier["min"] - my_pts)
        # st.progress: value는 0~1
        denom = max(next_tier["min"], 1)
        st.progress(min(1.0, my_pts / denom), text=f"다음 티어 {next_tier['name']} 까지 {need:,}점 남음")
    else:
        st.success("최고 티어 달성! 🎉", icon="🏆")

    st.markdown("#### 🗒️ 최근 내 적립 로그")
    my_logs = [l for l in season_logs if str(l.get("user_id") or "unknown") == uid]
    if not my_logs:
        st.caption("최근 적립 로그가 없습니다.")
    else:
        my_logs.sort(key=lambda x: parse_ts(x.get("timestamp", "")), reverse=True)
        for lg in my_logs[:15]:
            ts = parse_ts(lg.get("timestamp", "")).astimezone()
            pts = int(lg.get("points") or 0)
            reason = lg.get("reason") or "No reason"
            st.write(f"- **{ts.strftime('%Y-%m-%d %H:%M')}**  +{pts}점 · {reason}")

def ui_leaderboard(leaderboard):
    st.markdown("### 🏁 시즌 랭킹")
    if not leaderboard:
        st.caption("아직 시즌 포인트가 없습니다. 보상 미션을 수행해 포인트를 획득하세요!")
        return
    rows = [{"🏅": r["rank"], "Player": r["user_name"], "Points": f"{r['points']:,}"} for r in leaderboard[:20]]
    st.dataframe(rows, use_container_width=True, hide_index=True)

def ui_admin(season):
    st.divider()
    with st.expander("🛠️ 시즌 관리 (운영용)", expanded=False):
        st.caption("새 시즌 추가/활성화, 기간 조정 등")

        state = load_seasons()
        seasons = state["seasons"]

        if seasons:
            st.markdown("#### 시즌 목록")
            for s in sorted(seasons, key=lambda x: x["start_date"], reverse=True):
                badge = "✅" if s.get("is_active") else "⏸"
                st.write(f"- {badge} **{s['name']}** ({s['start_date']} ~ {s['end_date']}) — ID: `{s['id']}`")
            st.markdown("---")

        # 새 시즌 추가
        today = (datetime.utcnow() + KST_OFFSET).date()
        sdef, edef = month_range(today)
        name = st.text_input("시즌 이름", value=f"{today.year}-{today.month:02d} 시즌-보조")
        c1, c2 = st.columns(2)
        with c1:
            start_d = st.date_input("시작일", value=sdef)
        with c2:
            end_d = st.date_input("종료일", value=edef)
        activate = st.checkbox("추가 후 바로 활성화", value=False)

        if st.button("➕ 시즌 추가", type="primary"):
            if end_d < start_d:
                st.error("종료일이 시작일보다 빠를 수 없습니다.")
            else:
                new_s = create_season(name, start_d, end_d, activate=activate)
                st.success(f"시즌 생성 완료: {new_s['name']} (ID={new_s['id']})")
                st.rerun()

        st.markdown("---")

        # 시즌 활성화
        if seasons:
            options = {f"{s['name']} ({s['start_date']}~{s['end_date']})": s["id"] for s in seasons}
            pick = st.selectbox("활성화할 시즌 선택", list(options.keys()))
            if st.button("✅ 이 시즌 활성화"):
                if activate_season(options[pick]):
                    st.success("활성화 완료!")
                    st.rerun()
                else:
                    st.error("활성화 실패: 시즌 ID를 찾을 수 없습니다.")

# ─────────────────────────────────────────────────────────────
# 메인
# ─────────────────────────────────────────────────────────────
def main():
    st.markdown("## 🎟️ 시즌 패스 (Season Pass)")

    # 1) 활성 시즌 확보 (없으면 이번 달 시즌 자동 생성)
    season = get_or_bootstrap_current_month_season()

    # 2) 헤더
    ui_header(season)

    # 3) 데이터 집계
    logs_all = load_reward_logs()
    season_logs = filter_logs_for_season(logs_all, season)
    leaderboard = aggregate_points_by_user(season_logs)

    # 4) 내 패널
    ui_my_panel(season_logs, leaderboard)

    # 5) 랭킹
    ui_leaderboard(leaderboard)

    # 6) 시즌 관리
    ui_admin(season)

if __name__ == "__main__":
    main()
