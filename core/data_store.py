import json
import os
from datetime import datetime

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/wellness_data.json")


def _load() -> dict:
    default = {"moods": [], "journals": [], "progress": []}
    if not os.path.exists(DATA_PATH):
        _save(default)
        return default
    try:
        with open(DATA_PATH, "r") as f:
            content = f.read().strip()
            if not content:          # file exists but is empty
                _save(default)
                return default
            return json.loads(content)
    except json.JSONDecodeError:     # file is corrupted
        _save(default)
        return default


def _save(data: dict):
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    with open(DATA_PATH, "w") as f:
        json.dump(data, f, indent=2)


# ── Mood ────────────────────────────────────────────────────────────────────

def save_mood(score: int, emoji: str, note: str, tags: list):
    data = _load()
    data["moods"].append({
        "id": len(data["moods"]) + 1,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M"),
        "score": score,
        "emoji": emoji,
        "note": note,
        "tags": tags
    })
    _save(data)


def get_moods() -> list:
    return _load()["moods"]


# ── Journal ──────────────────────────────────────────────────────────────────

def save_journal(title: str, content: str, insight: str, sentiment: str):
    data = _load()
    data["journals"].append({
        "id": len(data["journals"]) + 1,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M"),
        "title": title,
        "content": content,
        "insight": insight,
        "sentiment": sentiment
    })
    _save(data)


def get_journals() -> list:
    return _load()["journals"]


# ── Progress ─────────────────────────────────────────────────────────────────

def save_progress(water: int, sleep: float, exercise: bool, meditation: bool, gratitude: str):
    data = _load()
    today = datetime.now().strftime("%Y-%m-%d")
    data["progress"] = [p for p in data["progress"] if p["date"] != today]
    data["progress"].append({
        "date": today,
        "water_glasses": water,
        "sleep_hours": sleep,
        "exercise": exercise,
        "meditation": meditation,
        "gratitude": gratitude,
        "wellness_score": _calc_score(water, sleep, exercise, meditation)
    })
    _save(data)


def get_progress() -> list:
    return _load()["progress"]


def _calc_score(water: int, sleep: float, exercise: bool, meditation: bool) -> int:
    score = 0
    score += min(water / 8 * 30, 30)
    score += min(sleep / 8 * 30, 30)
    score += 20 if exercise else 0
    score += 20 if meditation else 0
    return round(score)


def get_streak() -> int:
    from datetime import timedelta
    progress = sorted(get_progress(), key=lambda x: x["date"], reverse=True)
    if not progress:
        return 0
    streak = 0
    check = datetime.now().date()
    for p in progress:
        entry_date = datetime.strptime(p["date"], "%Y-%m-%d").date()
        if entry_date == check:
            streak += 1
            check -= timedelta(days=1)
        else:
            break
    return streak