# modules/badge_rules.py
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone, date
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

KST = timezone(timedelta(hours=9))

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROGRESS_DIR = DATA / "progress"
BADGE_DIR = DATA / "badges"
BADGE_LOG = BADGE_DIR / "badge_log.json"

# 진행 로그 후보 경로(호환)
PROGRESS_FILE_CANDIDATES = [
    PROGRESS_DIR / "progress_log.json",
    DATA / "progress_log.json",
    DATA / "mock_tests" / "progress_log.json",
]

# ─────────────────────────────────────────────────────────────
# 모델
# ─────────────────────────────────────────────────────────────
@dataclass
class Badge:
    code: str           # ex) ZERO_CLEAR
    name: str           # ex) –0개 클리어
    desc: str           # 설명
    icon: str           # 이모지/간단 아이콘
    issued_at: str      # ISO (KST)

# ─────────────────────────────────────────────────────────────
# 유틸
# ─────────────────────────────────────────────────────────────
def _ensure_dirs():
    BADGE_DIR.mkdir(parents=True, exist_ok=True)
    PROGRESS_DIR.mkdir(parents=True, exist_ok=True)

def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default

def _dump_json_atomic(path: Path, payload: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)

def _now_iso():
    return datetime.now(KST).isoformat()

def _today():
    return datetime.now(KST).date()

def _find_progress_file() -> Optional[Path]:
    for p in PROGRESS_FILE_CANDIDATES:
        if p.exists():
            return p
    return PROGRESS_FILE_CANDIDATES[0]  # 생성 용도

def _read_progress() -> List[Dict[str, Any]]:
    pf = _find_progress_file()
    data = _load_json(pf, default=[])
    return data if isinstance(data, list) else []

def _read_badge_log() -> List[Dict[str, Any]]:
    return _load_json(BADGE_LOG, default=[])

def _write_badge_log(rows: List[Dict[str, Any]]):
    _dump_json_atomic(BADGE_LOG, rows)

# ─────────────────────────────────────────────────────────────
# 배지 규칙(탄력 해석)
# ─────────────────────────────────────────────────────────────
"""
진행 로그 예시는 다양할 수 있음. 아래 키를 ‘있는 경우만’ 활용해 관대하게 계산.
- user_id, user_name(or username), homework_done (bool), completed_at/finished_at (ISO)
- wrong_first, wrong_second  (숫자)  또는 accuracy_first/accuracy_second (%)
- part (101-130 / 131-147 / 148-175 / 176-200 등 파트 라벨)
- total_questions, wrong_count 등

규칙:
1) ZERO_CLEAR: 첫 시도 오답 0개
2) RETRY_20P: 1차→2차 정확도 20%p 이상 상승(또는 오답 수 20% 이상 감소)
3) STREAK_3: 최근 3일 연속 숙제 완료(homework_done=True)
4) PART_FINISH: 각 파트 첫 완주 기록(완주로 간주: homework_done=True + part 존재)
5) SPEED_TOP10(옵션): 평균 소요시간 상위 10% → 로그에 duration_s 존재 시 판단 (없으면 스킵)
"""

BADGE_DEFS = {
    "ZERO_CLEAR": {"name": "–0개 클리어", "icon": "🧊", "desc": "첫 시도에서 오답 0개"},
    "RETRY_20P": {"name": "재도전 +20%p", "icon": "📈", "desc": "1차→2차 정확도 20%p 이상 상승"},
    "STREAK_3": {"name": "3일 연속 숙제", "icon": "🔥", "desc": "KST 기준 3일 연속 homework_done"},
    "PART_FINISH": {"name": "파트 첫 완주", "icon": "🏁", "desc": "지정 파트 첫 완주 달성"},
    # "SPEED_TOP10": {"name": "스피드 마스터", "icon": "⚡", "desc": "상위 10% 속도"},
}

# ─────────────────────────────────────────────────────────────
# 계산 보조
# ─────────────────────────────────────────────────────────────
def _to_kst_date(iso_str: str) -> Optional[date]:
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z","+00:00")) if iso_str.endswith("Z") else datetime.fromisoformat(iso_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=KST)
        else:
            dt = dt.astimezone(KST)
        return dt.date()
    except Exception:
        return None

def _group_by_user(rows: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    out: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        uid = str(r.get("user_id") or "").strip()
        if not uid: 
            continue
        out.setdefault(uid, []).append(r)
    return out

def _calc_accuracy_from_wrong(total: Optional[int], wrong: Optional[int]) -> Optional[float]:
    try:
        if total and total > 0 and wrong is not None:
            return max(0.0, min(100.0, 100.0 * (total - wrong) / total))
    except Exception:
        pass
    return None

def _extract_first_second_accuracy(r: Dict[str, Any]) -> Tuple[Optional[float], Optional[float]]:
    """
    다양한 키 조합에서 1차/2차 정확도를 최대한 유추.
    우선순위: accuracy_first/second → (total, wrong_first/second) → None
    """
    af = r.get("accuracy_first")
    as_ = r.get("accuracy_second")
    if isinstance(af, (int, float)) or isinstance(as_, (int, float)):
        return float(af) if af is not None else None, float(as_) if as_ is not None else None

    total = r.get("total_questions") or r.get("total") or 0
    wf = r.get("wrong_first")
    ws = r.get("wrong_second")
    a1 = _calc_accuracy_from_wrong(total, wf)
    a2 = _calc_accuracy_from_wrong(total, ws)
    return a1, a2

# ─────────────────────────────────────────────────────────────
# 규칙 판정
# ─────────────────────────────────────────────────────────────
def _rule_zero_clear(user_rows: List[Dict[str, Any]]) -> bool:
    for r in user_rows:
        # 첫 시도 오답 0 또는 정확도 100
        wrong_first = r.get("wrong_first")
        if isinstance(wrong_first, int) and wrong_first == 0:
            return True
        a1, _ = _extract_first_second_accuracy(r)
        if a1 is not None and a1 >= 100.0:
            return True
    return False

def _rule_retry_20p(user_rows: List[Dict[str, Any]]) -> bool:
    for r in user_rows:
        a1, a2 = _extract_first_second_accuracy(r)
        if a1 is not None and a2 is not None and (a2 - a1) >= 20.0:
            return True
        # 오답수 기반(비율) 추정
        total = r.get("total_questions") or r.get("total") or None
        wf = r.get("wrong_first")
        ws = r.get("wrong_second")
        if total and isinstance(wf, int) and isinstance(ws, int):
            try:
                base = 100.0 * (total - wf) / total
                after = 100.0 * (total - ws) / total
                if (after - base) >= 20.0:
                    return True
            except Exception:
                pass
    return False

def _rule_streak_3(user_rows: List[Dict[str, Any]]) -> bool:
    # KST 기준 날짜 set
    days = { _to_kst_date(r.get("completed_at") or r.get("finished_at") or "") 
             for r in user_rows if r.get("homework_done") }
    days.discard(None)
    if not days:
        return False
    # 최근 날짜부터 연속 3일 있는지
    today = _today()
    for start_offset in range(0, 14):  # 최근 2주 범위에서 탐색
        d0 = today - timedelta(days=start_offset)
        if {d0, d0 - timedelta(days=1), d0 - timedelta(days=2)}.issubset(days):
            return True
    return False

def _rule_part_finish(user_rows: List[Dict[str, Any]]) -> bool:
    # 어떤 파트든 첫 완주가 있었는지 (homework_done=True and part exists)
    parts_seen = set()
    for r in user_rows:
        if r.get("homework_done") and r.get("part"):
            parts_seen.add(str(r["part"]))
    return len(parts_seen) > 0

# ─────────────────────────────────────────────────────────────
# 발급/조회 API
# ─────────────────────────────────────────────────────────────
def _already_has(badges: List[Dict[str, Any]], user_id: str, code: str) -> bool:
    return any(b["user_id"] == user_id and b["code"] == code for b in badges)

def evaluate_and_issue_for_user(user_id: str) -> List[Dict[str, Any]]:
    """
    특정 유저의 진행 로그를 읽고 배지를 평가 → 신규만 발급/저장.
    반환: 이번 평가에서 새로 발급된 배지 리스트(레코드 dict).
    """
    _ensure_dirs()
    all_progress = _read_progress()
    user_rows = [r for r in all_progress if str(r.get("user_id") or "") == user_id]
    if not user_rows:
        return []

    existing = _read_badge_log()
    newly: List[Dict[str, Any]] = []
    rules = [
        ("ZERO_CLEAR", _rule_zero_clear),
        ("RETRY_20P", _rule_retry_20p),
        ("STREAK_3", _rule_streak_3),
        ("PART_FINISH", _rule_part_finish),
    ]

    for code, fn in rules:
        try:
            ok = fn(user_rows)
        except Exception:
            ok = False
        if ok and not _already_has(existing, user_id, code):
            meta = BADGE_DEFS[code]
            b = Badge(
                code=code,
                name=meta["name"],
                desc=meta["desc"],
                icon=meta["icon"],
                issued_at=_now_iso(),
            )
            rec = {"user_id": user_id, **asdict(b)}
            existing.append(rec)
            newly.append(rec)

    if newly:
        _write_badge_log(existing)
    return newly

def get_user_badges(user_id: str) -> List[Dict[str, Any]]:
    rows = _read_badge_log()
    mine = [r for r in rows if r.get("user_id") == user_id]
    # 최신순
    mine.sort(key=lambda r: r.get("issued_at",""), reverse=True)
    return mine

def list_all_badge_defs() -> List[Dict[str, Any]]:
    return [
        {"code": c, **v}
        for c, v in BADGE_DEFS.items()
    ]
