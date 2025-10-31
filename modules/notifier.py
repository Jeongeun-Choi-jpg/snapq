# modules/notifier.py
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

KST = timezone(timedelta(hours=9))

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INBOX_DIR = DATA / "inbox"
INBOX_LOG = INBOX_DIR / "inbox_log.json"

def _ensure():
    INBOX_DIR.mkdir(parents=True, exist_ok=True)

def _load(default):
    if not INBOX_LOG.exists():
        return default
    try:
        return json.loads(INBOX_LOG.read_text(encoding="utf-8"))
    except Exception:
        return default

def _dump(payload):
    tmp = INBOX_LOG.with_suffix(INBOX_LOG.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(INBOX_LOG)

def push_message(user_id: str, title: str, body: str, category: str = "GENERAL") -> Dict[str, Any]:
    """
    쪽지 1건 저장(읽지 않음).
    """
    _ensure()
    rows = _load(default=[])
    rec = {
        "user_id": user_id,
        "title": title,
        "body": body,
        "category": category,   # REWARD / BADGE / SYSTEM / GENERAL
        "created_at": datetime.now(KST).isoformat(),
        "read": False,
    }
    rows.append(rec)
    _dump(rows)
    return rec

def get_inbox(user_id: str, unread_only: bool = False) -> List[Dict[str, Any]]:
    rows = _load(default=[])
    mine = [r for r in rows if r.get("user_id") == user_id]
    if unread_only:
        mine = [r for r in mine if not r.get("read")]
    mine.sort(key=lambda r: r.get("created_at",""), reverse=True)
    return mine

def mark_all_read(user_id: str) -> int:
    rows = _load(default=[])
    changed = 0
    for r in rows:
        if r.get("user_id") == user_id and not r.get("read"):
            r["read"] = True
            changed += 1
    if changed:
        _dump(rows)
    return changed
