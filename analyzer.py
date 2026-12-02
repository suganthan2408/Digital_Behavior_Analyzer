"""
analyzer.py
-----------
Analyzes recorded activity and idle data for a given date or week.
Also computes the Digital Behavior Score using a simple rule-based formula.

BEHAVIOR SCORE FORMULA (0–100):
────────────────────────────────────────────────────────────────────────
Base score starts at 100 and penalties/bonuses are applied:

1. Productive ratio bonus  (+0 to +30)
   productive_secs / total_active_secs * 30

2. Entertainment penalty   (0 to -25)
   entertainment_secs / total_active_secs * 25

3. Idle penalty             (0 to -20)
   idle_secs / total_tracked_secs * 20
   (Capped: penalised only if idle > 20 % of total time)

4. Session consistency bonus (+0 to +10)
   Reward for having >= 5 active sessions (shows varied, engaged use)
   min(session_count / 5, 1) * 10

5. Minimum floor: 0   Maximum ceiling: 100

Example: 3 h productive, 1 h entertainment, 30 m idle, 10 sessions
  productive_ratio  = 3/(3+1) = 0.75  → +22.5
  entertainment pen = 1/(3+1) = 0.25  → -6.25
  idle_ratio        = 0.5/(4+0.5)=0.11 → -2.2   (< 20 %, small penalty)
  session bonus     = min(10/5,1)*10   → +10
  raw = 100 + 22.5 - 6.25 - 2.2 + 10  ≈ 100 → capped at 100
  (a productive user scores near 100)
"""

from datetime import datetime, timedelta
import storage



def _fmt(seconds: float) -> str:
    """Convert seconds to 'Xh YYm' string."""
    seconds = max(0, int(seconds))
    h, m = divmod(seconds // 60, 60)
    return f"{h}h {m:02d}m"


def _sum_durations(records: list, key: str = "duration_seconds") -> float:
    """Sum a numeric field across a list of dicts."""
    return sum(float(r.get(key, 0)) for r in records)



class Analyzer:
    """
    Computes usage statistics and the Behavior Score.

    Usage:
        a = Analyzer()
        summary = a.get_summary()
        summary = a.get_summary("2026-08-21")
        weekly  = a.get_weekly_summary("2026-08-18")
    """

    def get_summary(self, date_str: str = None) -> dict:
        """
        Return a statistics dict for `date_str` (defaults to today).
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        sessions      = storage.get_sessions_for_date(date_str)
        idle_sessions = storage.get_idle_for_date(date_str)

        return self._compute(sessions, idle_sessions)

    def get_weekly_summary(self, week_start: str = None) -> dict:
        """
        Return aggregated statistics for the 7-day week starting on
        `week_start` (defaults to most recent Monday).
        """
        if week_start is None:
            today = datetime.now().date()
            week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")

        sessions      = storage.get_sessions_for_week(week_start)
        start_date = datetime.strptime(week_start, "%Y-%m-%d").date()
        idle_sessions = []
        for i in range(7):
            d = (start_date + timedelta(days=i)).strftime("%Y-%m-%d")
            idle_sessions.extend(storage.get_idle_for_date(d))

        return self._compute(sessions, idle_sessions)


    def _compute(self, sessions: list, idle_sessions: list) -> dict:
        """Build the full statistics dict from raw session records."""

        active_secs = _sum_durations(sessions)
        idle_secs   = _sum_durations(idle_sessions)
        total_secs  = active_secs + idle_secs

        cat_secs: dict[str, float] = {
            "productive":    0,
            "entertainment": 0,
            "communication": 0,
            "other":         0,
        }
        for s in sessions:
            cat = s.get("category", "other")
            if cat not in cat_secs:
                cat = "other"
            cat_secs[cat] += float(s.get("duration_seconds", 0))

        app_secs: dict[str, float] = {}
        for s in sessions:
            app = s.get("app", "Unknown")
            app_secs[app] = app_secs.get(app, 0) + float(s.get("duration_seconds", 0))

        most_used_app = max(app_secs, key=app_secs.get) if app_secs else "—"

        longest = max((s.get("duration_seconds", 0) for s in sessions), default=0)

        num_sessions = len(sessions)

        hour_buckets: dict[int, float] = {}
        for s in sessions:
            try:
                h = datetime.strptime(s.get("start_time", "00:00:00"), "%H:%M:%S").hour
                hour_buckets[h] = hour_buckets.get(h, 0) + float(s.get("duration_seconds", 0))
            except ValueError:
                pass
        if hour_buckets:
            peak_hour = max(hour_buckets, key=hour_buckets.get)
            peak_label = f"{peak_hour:02d}:00 – {(peak_hour+1)%24:02d}:00"
        else:
            peak_label = "—"

        score = self._compute_score(
            active_secs  = active_secs,
            idle_secs    = idle_secs,
            total_secs   = total_secs,
            productive   = cat_secs["productive"],
            entertainment= cat_secs["entertainment"],
            num_sessions = num_sessions,
        )

        app_usage_list = sorted(
            [{"app": k, "seconds": v, "formatted": _fmt(v)} for k, v in app_secs.items()],
            key=lambda x: x["seconds"],
            reverse=True
        )

        return {
            "total_usage":   _fmt(total_secs),
            "active_time":   _fmt(active_secs),
            "idle_time":     _fmt(idle_secs),
            "productive":    _fmt(cat_secs["productive"]),
            "entertainment": _fmt(cat_secs["entertainment"]),
            "communication": _fmt(cat_secs["communication"]),
            "other":         _fmt(cat_secs["other"]),
            "most_used_app": most_used_app,
            "longest_session": _fmt(longest),
            "sessions":      num_sessions,
            "peak_period":   peak_label,
            "score":         score,

            "total_secs":          total_secs,
            "active_secs":         active_secs,
            "idle_secs":           idle_secs,
            "productive_secs":     cat_secs["productive"],
            "entertainment_secs":  cat_secs["entertainment"],
            "communication_secs":  cat_secs["communication"],
            "other_secs":          cat_secs["other"],
            "longest_secs":        longest,
            "app_usage":           app_usage_list,
        }


    @staticmethod
    def _compute_score(active_secs: float, idle_secs: float,
                       total_secs: float, productive: float,
                       entertainment: float, num_sessions: int) -> int:
        """
        Simple rule-based score 0-100.
        See module docstring for the full formula explanation.
        """
        if total_secs < 60:
            return 0

        score = 50.0

        if active_secs > 0:
            prod_ratio = min(productive / active_secs, 1.0)
            score += prod_ratio * 30

        if active_secs > 0:
            ent_ratio = min(entertainment / active_secs, 1.0)
            score -= ent_ratio * 25

        if total_secs > 0:
            idle_ratio = idle_secs / total_secs
            if idle_ratio > 0.20:
                score -= idle_ratio * 20

        session_bonus = min(num_sessions / 5.0, 1.0) * 10
        score += session_bonus

        return max(0, min(100, round(score)))
