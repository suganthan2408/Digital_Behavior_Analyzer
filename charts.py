"""
charts.py
---------
Tkinter charts for exploring recorded activity without external dependencies.
"""

from datetime import datetime, timedelta
import tkinter as tk
from tkinter import messagebox

import storage

BG_DARK = "#1e1e2e"
BG_CARD = "#2a2a3e"
FG_MAIN = "#cdd6f4"
FG_ACCENT = "#89b4fa"
FG_GREEN = "#a6e3a1"
FG_MAUVE = "#cba6f7"
BTN_BG = "#313244"
BTN_ACTIVE = "#45475a"


def open_charts_window(parent):
    ChartsWindow(parent)


class ChartsWindow(tk.Toplevel):
    """Show daily and weekly usage histograms for a selected date."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Activity Charts")
        self.geometry("900x700")
        self.minsize(720, 580)
        self.configure(bg=BG_DARK)
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        tk.Label(self, text="Activity Histograms", font=("Helvetica", 16, "bold"),
                 bg=BG_DARK, fg=FG_MAUVE).pack(pady=(14, 3))

        controls = tk.Frame(self, bg=BG_DARK)
        controls.pack(fill="x", padx=18, pady=(5, 10))
        tk.Label(controls, text="Date (YYYY-MM-DD):", bg=BG_DARK,
                 fg=FG_MAIN).pack(side="left")
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(controls, textvariable=self.date_var, width=14,
                 bg=BG_CARD, fg=FG_MAIN, insertbackground=FG_MAIN,
                 relief="flat").pack(side="left", padx=8)
        tk.Button(controls, text="Refresh", command=self._refresh,
                  bg=BTN_BG, fg=FG_ACCENT, activebackground=BTN_ACTIVE,
                  activeforeground=FG_ACCENT, relief="flat",
                  cursor="hand2", padx=10, pady=4).pack(side="left")
        self.status_var = tk.StringVar()
        tk.Label(controls, textvariable=self.status_var, bg=BG_DARK,
                 fg=FG_MAIN).pack(side="right")

        self.canvas = tk.Canvas(self, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=4)
        self.canvas.bind("<Configure>", lambda _event: self._draw())

    def _refresh(self):
        date_str = self.date_var.get().strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid date", "Use the YYYY-MM-DD format.", parent=self)
            return

        self.sessions = storage.get_sessions_for_date(date_str)
        self.date_label = date_str
        self.status_var.set(f"{len(self.sessions)} sessions")
        self._draw()

    def _draw(self):
        if not hasattr(self, "sessions"):
            return
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 720)
        height = max(self.canvas.winfo_height(), 500)
        margin = 58
        gap = 42
        chart_width = (width - (margin * 2) - gap) / 2
        chart_height = height - 105

        self._draw_histogram(
            margin, 45, chart_width, chart_height,
            "Usage by day", self._day_labels(),
            self._day_bins(), FG_GREEN
        )
        self._draw_histogram(
            margin + chart_width + gap, 45, chart_width, chart_height,
            "Usage by week", self._week_labels(),
            self._week_bins(), FG_ACCENT
        )
        week_start = self._week_start()
        week_end = week_start + timedelta(days=6)
        week_label = f"Week: {week_start:%Y-%m-%d} to {week_end:%Y-%m-%d}"
        self.canvas.create_text(width / 2, height - 25,
                                text=f"Selected date: {self.date_label}  |  {week_label}",
                                fill=FG_MAIN, font=("Helvetica", 9))

    def _duration_bins(self):
        counts = [0] * 6
        limits = (300, 900, 1800, 3600, 7200)
        for session in self.sessions:
            seconds = float(session.get("duration_seconds", 0))
            index = next((i for i, limit in enumerate(limits) if seconds < limit), 5)
            counts[index] += 1
        return counts

    def _week_start(self):
        selected = datetime.strptime(self.date_label, "%Y-%m-%d").date()
        return selected - timedelta(days=selected.weekday())

    def _day_labels(self):
        return [(self._week_start() + timedelta(days=index)).strftime("%a")
                for index in range(7)]

    def _day_bins(self):
        totals = []
        week_start = self._week_start()
        for index in range(7):
            date_str = (week_start + timedelta(days=index)).strftime("%Y-%m-%d")
            sessions = storage.get_sessions_for_date(date_str)
            minutes = sum(float(session.get("duration_seconds", 0)) for session in sessions) / 60
            totals.append(minutes)
        return totals

    def _week_labels(self):
        return [(self._week_start() - timedelta(weeks=7 - index)).strftime("%m/%d")
                for index in range(8)]

    def _week_bins(self):
        sessions = storage.load_activity().get("sessions", [])
        selected_week = self._week_start()
        totals = [0.0] * 8
        for session in sessions:
            try:
                session_date = datetime.strptime(session.get("date", ""), "%Y-%m-%d").date()
            except (TypeError, ValueError):
                continue
            session_week = session_date - timedelta(days=session_date.weekday())
            week_index = (session_week - (selected_week - timedelta(weeks=7))).days // 7
            if 0 <= week_index < 8:
                totals[week_index] += float(session.get("duration_seconds", 0)) / 60
        return totals

    def _draw_histogram(self, x, y, width, height, title, labels, values, color,
                        rotate_labels=False):
        left = x + 8
        top = y + 28
        right = x + width - 8
        bottom = y + height - 30
        plot_height = bottom - top
        max_value = max(values, default=0) or 1

        self.canvas.create_text(x + width / 2, y, text=title,
                                fill=FG_MAUVE, font=("Helvetica", 11, "bold"))
        self.canvas.create_line(left, bottom, right, bottom, fill=FG_MAIN)
        self.canvas.create_line(left, top, left, bottom, fill=FG_MAIN)

        slot_width = (right - left) / len(values)
        for index, value in enumerate(values):
            bar_height = (value / max_value) * plot_height
            bar_left = left + index * slot_width + slot_width * 0.15
            bar_right = left + (index + 1) * slot_width - slot_width * 0.15
            bar_top = bottom - bar_height
            self.canvas.create_rectangle(bar_left, bar_top, bar_right, bottom,
                                         fill=color, outline="")
            self.canvas.create_text((bar_left + bar_right) / 2, bar_top - 8,
                                    text=self._format_value(value), fill=FG_MAIN,
                                    font=("Helvetica", 8))
            self.canvas.create_text((bar_left + bar_right) / 2,
                                    bottom + (16 if rotate_labels else 10),
                                    text=labels[index], fill=FG_MAIN,
                                    font=("Helvetica", 7 if rotate_labels else 8))

    @staticmethod
    def _format_value(value):
        return str(int(value)) if value == int(value) else f"{value:.1f}"
