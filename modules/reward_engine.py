# modules/reward_engine.py  (v1.2 전체 교체)
from __future__ import annotations

import json
import random
import secrets
import string
from dataclasses import dataclass, asdict
from datetime import datetime, date, timedelta, timezone
from pathlib import Path
from typing import List, Dict, Any, Optional

# 🔔 알림 모듈 추가
try:
    from modules.notifier import push_message
except Exception:
    def push_message(*args, **kwargs):
        return None

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
PROGRESS_DIR = DATA_DIR / "progress"
REWARDS_DIR = DATA_DIR / "rewards"
PROGRESS_FILE_CANDIDATES = [
    PROGRESS_DIR / "progress_log.json",
    DATA_DIR / "progress_log.json",
    DATA_DIR / "mock_tests" / "progress_log.json",
]
REWARD_LOG_FILE = REWARDS_DIR / "reward_log.json"

KST = timezone(timedelta(hours=9))  # Asia/Seoul

@dataclass
class RewardCoupon:
    brand: str = "Starbucks"
    product: str = "Tall Americano"
    serial: str = ""
    issued_at: str = ""     # ISO8601 (KST)
    expires_at: str = ""    # ISO8601 (KST)

@dataclass
class RewardRecord:
    date: str
    picked_at: str
    winner_user_id: str
    winner_user_name: str
    coupon: RewardCoupon
    policy: Dict[str, Any]

def _ensure_dirs() -> None:
    REWARDS_DIR.mkdir(parents=True, exist_ok=True)
    PROGRESS_DIR.mkdir(parents=True, exist_ok=True)

def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default

def _dump_json_atomic(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)

def _find_progress_file() -> Optional[Path]:
    for p in PROGRESS_FILE_CANDIDATES:
        if p.exists():
            return p
    return PROGRESS_FILE_CANDIDATES[0]

def _parse_iso_to_kst(iso_str: str) -> Optional[datetime]:
    try:
        if iso_str.endswith("Z"):
            dt = datetime.fromisoformat(iso_str.replace("Z","+00:00")).astimezone(KST)
        else:
            dt = datetime.fromisoformat(iso_str)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=KST)
            else:
                dt = dt.astimezone(KST)
        return dt
    except Exception:
        return None

def _today_kst() -> date:
    return datetime.now(KST).date()

def _yymm(d: date) -> str:
    return f"{str(d.year)[2:]}{d.month:02d}"

def _generate_serial(prefix: str = "STB", today: Optional[date] = None) -> str:
    if today is None:
        today = _today_kst()
    b1 = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    b2 = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    return f"{prefix}-{_yymm(today)}-{b1}-{b2}"

def _coupon(today: Optional[date] = None) -> RewardCoupon:
    now_iso = datetime.now(KST).isoformat()
    expires = (datetime.now(KST) + timedelta(days=60)).replace(hour=23, minute=59, second=59, microsecond=0).isoformat()
    return RewardCoupon(
        brand="Starbucks",
        product="Tall Americano",
        serial=_generate_serial("STB", today=today),
        issued_at=now_iso,
        expires_at=expires
    )

def load_progress_entries_for_date(target_date: date) -> List[Dict[str, Any]]:
    pf = _find_progress_file()
    data = _load_json(pf, default=[])
    out = []
    for row in (data if isinstance(data, list) else []):
        if not isinstance(row, dict) or not row.get("homework_done"):
            continue
        uid = str(row.get("user_id") or "").strip()
        uname = str(row.get("user_name") or row.get("username") or "").strip()
        completed = str(row.get("completed_at") or row.get("finished_at") or "")
        if not (uid and uname and completed):
            continue
        dt = _parse_iso_to_kst(completed)
        if dt and dt.date() == target_date:
            out.append({"user_id": uid, "user_name": uname, "completed_at": dt.isoformat(), "raw": row})
    return out

def load_reward_log() -> List[Dict[str, Any]]:
    return _load_json(REWARD_LOG_FILE, default=[])

def save_reward_log(records: List[Dict[str, Any]]) -> None:
    _ensure_dirs()
    _dump_json_atomic(REWARD_LOG_FILE, records)

def pick_winner(candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not candidates:
        return None
    try:
        return secrets.choice(candidates)
    except Exception:
        return random.choice(candidates)

def run_daily_lottery(for_date: Optional[date] = None) -> Dict[str, Any]:
    _ensure_dirs()
    if for_date is None:
        for_date = _today_kst()

    logs = load_reward_log()
    for rec in logs:
        if rec.get("date") == for_date.isoformat():
            return {"status": "skipped", "message": f"{for_date.isoformat()} 이미 추첨됨.", "record": rec}

    cands = load_progress_entries_for_date(for_date)
    if not cands:
        return {"status": "empty", "message": f"{for_date.isoformat()} 완료자 없음.", "record": None}

    winner = pick_winner(cands)
    if not winner:
        return {"status": "empty", "message": "후보가 비어 있습니다.", "record": None}

    coupon = _coupon(today=for_date)
    record = RewardRecord(
        date=for_date.isoformat(),
        picked_at=datetime.now(KST).isoformat(),
        winner_user_id=winner["user_id"],
        winner_user_name=winner["user_name"],
        coupon=coupon,
        policy={"rule": "homework_done=True (해당일) 중 1명 랜덤", "timezone": "KST"}
    )
    logs.append(asdict(record))
    save_reward_log(logs)

    # 🔔 당첨자 쪽지 자동 발송
    try:
        push_message(
            user_id=winner["user_id"],
            title="☕ 리워드 도착",
            body=f"{winner['user_name']}님 축하합니다!\n스타벅스 쿠폰이 발급되었습니다.\n시리얼: {coupon.serial}\n유효기간: {coupon.expires_at}",
            category="REWARD"
        )
    except Exception:
        pass

    return {"status": "ok", "message": "추첨/발급 완료", "record": asdict(record)}

def get_user_rewards(user_id: str) -> List[Dict[str, Any]]:
    logs = load_reward_log()
    me = [r for r in logs if r.get("winner_user_id") == user_id]
    me.sort(key=lambda r: r.get("picked_at",""), reverse=True)
    return me

def get_weekly_summary(week_start: Optional[date] = None) -> Dict[str, Any]:
    if week_start is None:
        today = _today_kst()
        week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    logs = load_reward_log()
    rows = []
    for r in logs:
        d = r.get("date")
        try:
            dd = datetime.fromisoformat(d).date()
        except Exception:
            continue
        if week_start <= dd <= week_end:
            rows.append(r)
    return {"week_start": week_start.isoformat(), "week_end": week_end.isoformat(), "count": len(rows), "records": rows}

# ── 진단/테스트 유틸
def count_candidates_today() -> int:
    return len(load_progress_entries_for_date(_today_kst()))

def add_dummy_completion(user_id: str, user_name: str) -> Path:
    pf = _find_progress_file()
    data = _load_json(pf, default=[])
    now_iso = datetime.now(KST).isoformat()
    row = {"user_id": user_id, "user_name": user_name, "homework_done": True, "completed_at": now_iso, "source": "dummy_test"}
    if not isinstance(data, list):
        data = []
    data.append(row)
    _dump_json_atomic(pf, data)
    return pf

if __name__ == "__main__":
    import sys
    _ensure_dirs()
    target = None
    if len(sys.argv) >= 2:
        try:
            target = datetime.fromisoformat(sys.argv[1]).date()
        except Exception:
            print("[!] 날짜 형식은 YYYY-MM-DD")
            sys.exit(1)
    result = run_daily_lottery(for_date=target)
    print(json.dumps(result, ensure_ascii=False, indent=2))
