# modules/progress_logger.py

import os
import json
from datetime import datetime

RESULT_PATH = os.path.join("data", "results", "student_results.json")

def _now_iso():
    return datetime.now().isoformat(timespec="seconds")

def _load_all():
    if os.path.exists(RESULT_PATH):
        with open(RESULT_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def _save_all(data):
    os.makedirs(os.path.dirname(RESULT_PATH), exist_ok=True)
    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def record_first_attempt(student_name: str, summary: dict):
    """
    summary 예:
    {
      "101-130": {"total": 30, "wrong": 5},
      "131-147": {"total": 17, "wrong": 4},
      "148-175": {"total": 28, "wrong": 6},
      "176-200": {"total": 25, "wrong": 3}
    }
    """
    all_results = _load_all()
    entry = all_results.get(student_name, {})
    entry["first_attempt"] = summary
    entry.setdefault("timestamps", {})["first_attempt"] = _now_iso()
    all_results[student_name] = entry
    _save_all(all_results)

def record_second_attempt(student_name: str, section: str, correct: int, total: int):
    all_results = _load_all()
    entry = all_results.get(student_name, {})
    second = entry.get("second_attempt", {})
    second[section] = {"correct": correct, "total": total}
    entry["second_attempt"] = second
    entry.setdefault("timestamps", {})["second_attempt_last"] = _now_iso()
    all_results[student_name] = entry
    _save_all(all_results)

def is_homework_done(student_name: str) -> bool:
    """ 1차 채점 + 2차(아무 한 구간) 재도전 완료 시 True """
    all_results = _load_all()
    entry = all_results.get(student_name, {})
    return bool(entry.get("first_attempt")) and bool(entry.get("second_attempt"))

def mark_homework_done(student_name: str):
    all_results = _load_all()
    entry = all_results.get(student_name, {})
    if not entry:
        return
    if is_homework_done(student_name):
        entry.setdefault("flags", {})["homework_done"] = True
        entry.setdefault("timestamps", {})["homework_done_at"] = entry["timestamps"].get("homework_done_at", _now_iso())
        all_results[student_name] = entry
        _save_all(all_results)

def build_leaderboard():
    """
    리더보드: 숙제 완료한 학생만 대상으로 완료 시각 순 정렬
    반환: [(name, done_at_iso, improvement_sum), ...]
    improvement_sum = 1차 wrong - (2차 wrong) 의 합(2차 없는 구간은 0으로 계산)
    """
    all_results = _load_all()
    rows = []
    for name, entry in all_results.items():
        flags = entry.get("flags", {})
        if not flags.get("homework_done"):
            continue
        ts = entry.get("timestamps", {})
        done_at = ts.get("homework_done_at", "")
        # 개선도 계산
        first = entry.get("first_attempt", {})
        second = entry.get("second_attempt", {})
        improvement = 0
        for sec, fstat in first.items():
            first_wrong = fstat.get("wrong", 0)
            if sec in second:
                s = second[sec]
                second_wrong = (s.get("total", 0) - s.get("correct", 0))
            else:
                second_wrong = first_wrong  # 재도전 없으면 개선 0으로 간주
            improvement += max(0, first_wrong - second_wrong)
        rows.append((name, done_at, improvement))
    # 완료 시각 오름차순 -> 빨리 끝낸 순
    rows.sort(key=lambda x: (x[1] or "9999"))
    return rows

def student_weak_sections(student_name: str):
    """
    학생별 약한 구간(1차 wrong 많은 순)
    """
    all_results = _load_all()
    entry = all_results.get(student_name, {})
    first = entry.get("first_attempt", {})
    weak = []
    for sec, fstat in first.items():
        wrong = fstat.get("wrong", 0)
        total = fstat.get("total", 0)
        weak.append((sec, wrong, total))
    weak.sort(key=lambda x: x[1], reverse=True)
    return weak
