"""
storage.py
----------
Handles all JSON file reading and writing operations.
This is the single source of truth for data persistence.
"""

import json
import os
from datetime import datetime

DATA_DIR    = os.path.join(os.path.dirname(__file__), "data")
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")

ACTIVITY_FILE   = os.path.join(DATA_DIR, "activity.json")
IDLE_FILE       = os.path.join(DATA_DIR, "idle.json")
SETTINGS_FILE   = os.path.join(DATA_DIR, "settings.json")
CATEGORIES_FILE = os.path.join(DATA_DIR, "categories.json")


def _ensure_dirs():
    """Make sure data and reports directories exist."""
    os.makedirs(DATA_DIR,    exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)


def load_json(filepath: str, default: dict) -> dict:
    """
    Load a JSON file. Returns `default` if the file does not exist
    or cannot be parsed.
    """
    _ensure_dirs()
    if not os.path.exists(filepath):
        save_json(filepath, default)
        return default
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        save_json(filepath, default)
        return default


def save_json(filepath: str, data: dict) -> None:
    """Write a Python dict to a JSON file (pretty-printed)."""
    _ensure_dirs()
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)



def load_activity() -> dict:
    return load_json(ACTIVITY_FILE, {"sessions": []})


def save_activity(data: dict) -> None:
    save_json(ACTIVITY_FILE, data)


def append_session(session: dict) -> None:
    """Add a single completed session to activity.json."""
    data = load_activity()
    data["sessions"].append(session)
    save_activity(data)


def get_sessions_for_date(date_str: str) -> list:
    """Return all sessions whose 'date' field matches date_str (YYYY-MM-DD)."""
    data = load_activity()
    return [s for s in data["sessions"] if s.get("date") == date_str]


def get_sessions_for_week(week_start: str) -> list:
    """
    Return all sessions within the 7-day window starting at week_start
    (YYYY-MM-DD).
    """
    from datetime import timedelta
    start = datetime.strptime(week_start, "%Y-%m-%d").date()
    end   = start + timedelta(days=6)
    data  = load_activity()
    result = []
    for s in data["sessions"]:
        try:
            d = datetime.strptime(s.get("date", ""), "%Y-%m-%d").date()
            if start <= d <= end:
                result.append(s)
        except ValueError:
            pass
    return result



def load_idle() -> dict:
    return load_json(IDLE_FILE, {"idle_sessions": []})


def save_idle(data: dict) -> None:
    save_json(IDLE_FILE, data)


def append_idle_session(idle: dict) -> None:
    """Add a single completed idle period to idle.json."""
    data = load_idle()
    data["idle_sessions"].append(idle)
    save_idle(data)


def get_idle_for_date(date_str: str) -> list:
    data = load_idle()
    return [i for i in data["idle_sessions"] if i.get("date") == date_str]



def load_settings() -> dict:
    defaults = {
        "idle_threshold_minutes": 5,
        "usage_reminder_minutes": 60,
        "auto_tracking": False,
        "theme": "light"
    }
    settings = load_json(SETTINGS_FILE, defaults)
    for key, value in defaults.items():
        settings.setdefault(key, value)
    return settings


def save_settings(data: dict) -> None:
    save_json(SETTINGS_FILE, data)



def load_categories() -> dict:
    defaults = {
        "categories": {
            "productive":    ["code", "vscode", "pycharm", "notepad++", "sublime",
                              "word", "excel", "powerpoint", "outlook", "teams",
                              "slack", "terminal", "cmd", "powershell", "python",
                              "atom", "vim", "emacs", "idea", "eclipse"],
            "entertainment": ["youtube", "netflix", "spotify", "vlc", "steam",
                              "chrome", "firefox", "edge", "opera", "twitch",
                              "prime", "disney", "hulu", "games"],
            "communication": ["whatsapp", "telegram", "discord", "skype",
                              "zoom", "mail", "gmail", "outlook", "teams",
                              "signal", "messenger", "slack"],
            "other":         []
        },
        "app_overrides": {}
    }
    return load_json(CATEGORIES_FILE, defaults)


def save_categories(data: dict) -> None:
    save_json(CATEGORIES_FILE, data)


def get_app_category(app_name: str) -> str:
    """
    Return the category string for an application name.
    Checks app_overrides first, then keyword matching.
    """
    cat_data  = load_categories()
    overrides = cat_data.get("app_overrides", {})
    name_low  = app_name.lower()

    if name_low in overrides:
        return overrides[name_low]

    for category, keywords in cat_data.get("categories", {}).items():
        for kw in keywords:
            if kw.lower() in name_low:
                return category

    return "other"



def save_report_json(filename: str, data: dict) -> str:
    """Save a report as JSON and return the full path."""
    _ensure_dirs()
    path = os.path.join(REPORTS_DIR, filename)
    save_json(path, data)
    return path


def save_report_txt(filename: str, content: str) -> str:
    """Save a report as plain text and return the full path."""
    _ensure_dirs()
    path = os.path.join(REPORTS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def list_report_files() -> list:
    """Return sorted list of report filenames in the reports/ directory."""
    _ensure_dirs()
    files = [f for f in os.listdir(REPORTS_DIR)
             if f.endswith(".json") or f.endswith(".txt")]
    return sorted(files, reverse=True)
