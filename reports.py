"""
reports.py
----------
Generates daily and weekly usage reports as both TXT and JSON files.
Reports are saved in the reports/ directory.
"""

from datetime import datetime, timedelta
import storage
from analyzer import Analyzer

_analyzer = Analyzer()



def _divider(char: str = "─", width: int = 56) -> str:
    return char * width


def _score_label(score: int) -> str:
    if score >= 80:
        return "Excellent 🌟"
    if score >= 60:
        return "Good 👍"
    if score >= 40:
        return "Fair ⚠"
    return "Needs Improvement ❌"



def generate_daily_report(date_str: str = None) -> dict:
    """
    Build and save a daily report.
    Returns a dict with keys: 'txt_path', 'json_path', 'summary'.
    """
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")

    summary = _analyzer.get_summary(date_str)
    score   = summary["score"]

    lines = [
        _divider("═"),
        "       DIGITAL BEHAVIOR ANALYZER",
        "           DAILY REPORT",
        _divider("═"),
        f"  Date          : {date_str}",
        f"  Generated at  : {datetime.now().strftime('%H:%M:%S')}",
        _divider(),
        "  TIME SUMMARY",
        _divider("-"),
        f"  Total Usage   : {summary['total_usage']}",
        f"  Active Time   : {summary['active_time']}",
        f"  Idle Time     : {summary['idle_time']}",
        f"  Sessions      : {summary['sessions']}",
        f"  Longest Sess  : {summary['longest_session']}",
        f"  Peak Period   : {summary['peak_period']}",
        _divider(),
        "  CATEGORY BREAKDOWN",
        _divider("-"),
        f"  Productive    : {summary['productive']}",
        f"  Entertainment : {summary['entertainment']}",
        f"  Communication : {summary['communication']}",
        f"  Other         : {summary['other']}",
        _divider(),
        "  APPLICATION USAGE",
        _divider("-"),
    ]

    for entry in summary.get("app_usage", [])[:10]:
        app  = entry["app"][:28].ljust(28)
        fmt  = entry["formatted"]
        lines.append(f"  {app} {fmt}")

    lines += [
        _divider(),
        "  DIGITAL BEHAVIOR SCORE",
        _divider("-"),
        f"  Score         : {score} / 100",
        f"  Rating        : {_score_label(score)}",
        _divider(),
        "  SCORE BREAKDOWN",
        _divider("-"),
        "  • Productive usage contributes up to +30 pts",
        "  • Entertainment usage deducts up to -25 pts",
        "  • Excessive idle time deducts up to -20 pts",
        "  • Session variety adds up to  +10 pts",
        "  • Baseline: 50 pts",
        _divider("═"),
    ]

    txt_content = "\n".join(lines)

    base = f"daily_{date_str}"
    txt_path  = storage.save_report_txt(base + ".txt", txt_content)
    json_path = storage.save_report_json(base + ".json", {
        "type":    "daily",
        "date":    date_str,
        "summary": summary
    })

    return {"txt_path": txt_path, "json_path": json_path,
            "summary": summary, "txt_content": txt_content}



def generate_weekly_report(week_start: str = None) -> dict:
    """
    Build and save a weekly report.
    Returns a dict with keys: 'txt_path', 'json_path', 'summary'.
    """
    if week_start is None:
        today = datetime.now().date()
        week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")

    ws   = datetime.strptime(week_start, "%Y-%m-%d").date()
    we   = ws + timedelta(days=6)
    summary = _analyzer.get_weekly_summary(week_start)
    score   = summary["score"]

    day_lines = []
    for i in range(7):
        day = ws + timedelta(days=i)
        d   = day.strftime("%Y-%m-%d")
        ds  = _analyzer.get_summary(d)
        day_lines.append(
            f"  {day.strftime('%a %d %b')}  Active: {ds['active_time']}  "
            f"Productive: {ds['productive']}  Score: {ds['score']}"
        )

    lines = [
        _divider("═"),
        "       DIGITAL BEHAVIOR ANALYZER",
        "           WEEKLY REPORT",
        _divider("═"),
        f"  Week          : {ws.strftime('%d %b')} – {we.strftime('%d %b %Y')}",
        f"  Generated at  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        _divider(),
        "  WEEKLY TOTALS",
        _divider("-"),
        f"  Total Usage   : {summary['total_usage']}",
        f"  Active Time   : {summary['active_time']}",
        f"  Idle Time     : {summary['idle_time']}",
        f"  Total Sessions: {summary['sessions']}",
        f"  Longest Sess  : {summary['longest_session']}",
        _divider(),
        "  CATEGORY BREAKDOWN",
        _divider("-"),
        f"  Productive    : {summary['productive']}",
        f"  Entertainment : {summary['entertainment']}",
        f"  Communication : {summary['communication']}",
        f"  Other         : {summary['other']}",
        _divider(),
        "  DAILY BREAKDOWN",
        _divider("-"),
    ] + day_lines + [
        _divider(),
        "  TOP APPLICATIONS",
        _divider("-"),
    ]

    for entry in summary.get("app_usage", [])[:10]:
        app = entry["app"][:28].ljust(28)
        fmt = entry["formatted"]
        lines.append(f"  {app} {fmt}")

    lines += [
        _divider(),
        "  WEEKLY BEHAVIOR SCORE",
        _divider("-"),
        f"  Score         : {score} / 100",
        f"  Rating        : {_score_label(score)}",
        _divider("═"),
    ]

    txt_content = "\n".join(lines)

    base = f"weekly_{week_start}"
    txt_path  = storage.save_report_txt(base + ".txt", txt_content)
    json_path = storage.save_report_json(base + ".json", {
        "type":       "weekly",
        "week_start": week_start,
        "week_end":   we.strftime("%Y-%m-%d"),
        "summary":    summary
    })

    return {"txt_path": txt_path, "json_path": json_path,
            "summary": summary, "txt_content": txt_content}
