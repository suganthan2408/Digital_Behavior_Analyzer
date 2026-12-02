# Digital Behavior Analyzer

A desktop application for tracking application usage and idle time on Windows, with a Tkinter dashboard, category analysis, reports, history, and usage charts.

## Features

- Track active application usage and idle periods
- Classify applications as productive, entertainment, communication, or other
- Display a live digital behavior score
- Configure idle detection and usage reminders
- Generate daily and weekly text/JSON reports
- Review saved reports and visualize usage with built-in charts

## Requirements

- Windows
- Python 3.10 or newer

The project uses only the Python standard library and Tkinter.

## Run

```powershell
py main.py
```

## Data and Privacy

The application stores usage information locally in `data/` and generated reports in `reports/`. These directories are intentionally excluded from Git.

Window titles are used only to identify the foreground application locally. No usage data is sent to external services.

