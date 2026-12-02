"""
dashboard.py
------------
Main Tkinter dashboard window for the Digital Behavior Analyzer.
Displays live stats and provides navigation to all features.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from tracker       import Tracker
from analyzer      import Analyzer
from settings      import open_settings_window
from history       import open_history_window
from report_viewer import show_report
from charts        import open_charts_window
import reports as rpt
import storage

BG_DARK    = "#1e1e2e"
BG_CARD    = "#2a2a3e"
FG_MAIN    = "#cdd6f4"
FG_ACCENT  = "#89b4fa"
FG_GREEN   = "#a6e3a1"
FG_RED     = "#f38ba8"
FG_YELLOW  = "#f9e2af"
FG_MAUVE   = "#cba6f7"
BTN_BG     = "#313244"
BTN_ACTIVE = "#45475a"


class Dashboard(tk.Tk):
    """Root window — hosts the whole application."""

    REFRESH_MS = 3000

    def __init__(self):
        super().__init__()

        self.title("Digital Behavior Analyzer")
        self.geometry("640x740")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)

        self.protocol("WM_DELETE_WINDOW", self._on_exit)

        self.tracker  = Tracker()
        self.analyzer = Analyzer()
        self._usage_reminder_minutes = None
        self._next_usage_reminder_secs = None

        self._build_ui()
        self._refresh_stats()

        settings = storage.load_settings()
        if settings.get("auto_tracking", False):
            self._on_start()


    def _build_ui(self):
        self._build_header()
        self._build_status_bar()
        self._build_stat_cards()
        self._build_category_row()
        self._build_score_bar()
        self._build_live_app_label()
        self._build_buttons()
        self._build_footer()

    def _build_header(self):
        header = tk.Frame(self, bg=BG_DARK)
        header.pack(fill="x", pady=(18, 4))

        tk.Label(header,
                 text="🖥  Digital Behavior Analyzer",
                 font=("Helvetica", 18, "bold"),
                 bg=BG_DARK, fg=FG_MAUVE).pack()

        tk.Label(header,
                 text="Track Â· Analyze Â· Improve",
                 font=("Helvetica", 9),
                 bg=BG_DARK, fg=FG_ACCENT).pack()

        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=8)

    def _build_status_bar(self):
        bar = tk.Frame(self, bg=BG_DARK)
        bar.pack(pady=(0, 4))

        self.status_dot = tk.Label(bar, text="●", font=("Helvetica", 14),
                                   bg=BG_DARK, fg=FG_RED)
        self.status_dot.pack(side="left", padx=(0, 6))

        self.status_label = tk.Label(bar, text="Tracking stopped",
                                     font=("Helvetica", 10, "italic"),
                                     bg=BG_DARK, fg=FG_MAIN)
        self.status_label.pack(side="left")

    def _make_card(self, parent, label: str, value_var: tk.StringVar,
                   label_color=FG_ACCENT, value_color=FG_MAIN):
        card = tk.Frame(parent, bg=BG_CARD, padx=12, pady=10,
                        highlightbackground="#44475a", highlightthickness=1)
        card.pack(side="left", expand=True, fill="both", padx=5)

        tk.Label(card, text=label, font=("Helvetica", 8, "bold"),
                 bg=BG_CARD, fg=label_color).pack(anchor="w")
        tk.Label(card, textvariable=value_var,
                 font=("Helvetica", 14, "bold"),
                 bg=BG_CARD, fg=value_color).pack(anchor="w")

    def _build_stat_cards(self):
        self.var_total    = tk.StringVar(value="0h 00m")
        self.var_active   = tk.StringVar(value="0h 00m")
        self.var_idle     = tk.StringVar(value="0h 00m")
        self.var_app      = tk.StringVar(value="—")
        self.var_sessions = tk.StringVar(value="0")
        self.var_longest  = tk.StringVar(value="0h 00m")

        row1 = tk.Frame(self, bg=BG_DARK)
        row1.pack(fill="x", padx=20, pady=3)
        self._make_card(row1, "TOTAL USAGE",  self.var_total,    value_color=FG_ACCENT)
        self._make_card(row1, "ACTIVE TIME",  self.var_active,   value_color=FG_GREEN)
        self._make_card(row1, "IDLE TIME",    self.var_idle,     value_color=FG_YELLOW)

        row2 = tk.Frame(self, bg=BG_DARK)
        row2.pack(fill="x", padx=20, pady=3)
        self._make_card(row2, "MOST USED APP",   self.var_app,      value_color=FG_MAUVE)
        self._make_card(row2, "SESSIONS",         self.var_sessions, value_color=FG_MAIN)
        self._make_card(row2, "LONGEST SESSION",  self.var_longest,  value_color=FG_ACCENT)

    def _build_category_row(self):
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=8)
        tk.Label(self, text="Category Breakdown",
                 font=("Helvetica", 10, "bold"),
                 bg=BG_DARK, fg=FG_MAUVE).pack(anchor="w", padx=26)

        self.var_productive    = tk.StringVar(value="0h 00m")
        self.var_entertainment = tk.StringVar(value="0h 00m")
        self.var_communication = tk.StringVar(value="0h 00m")
        self.var_other         = tk.StringVar(value="0h 00m")

        row = tk.Frame(self, bg=BG_DARK)
        row.pack(fill="x", padx=20, pady=4)
        self._make_card(row, "PRODUCTIVE",    self.var_productive,    value_color=FG_GREEN)
        self._make_card(row, "ENTERTAINMENT", self.var_entertainment, value_color=FG_RED)
        self._make_card(row, "COMMUNICATION", self.var_communication, value_color=FG_ACCENT)
        self._make_card(row, "OTHER",         self.var_other,         value_color=FG_YELLOW)

    def _build_score_bar(self):
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=8)

        score_frame = tk.Frame(self, bg=BG_DARK)
        score_frame.pack(fill="x", padx=26, pady=(0, 4))

        tk.Label(score_frame, text="Digital Behavior Score",
                 font=("Helvetica", 10, "bold"),
                 bg=BG_DARK, fg=FG_MAUVE).pack(side="left")

        self.var_score = tk.StringVar(value="0 / 100")
        self.var_score_label = tk.StringVar(value="")
        lbl_frame = tk.Frame(score_frame, bg=BG_DARK)
        lbl_frame.pack(side="right")
        tk.Label(lbl_frame, textvariable=self.var_score,
                 font=("Helvetica", 10, "bold"),
                 bg=BG_DARK, fg=FG_YELLOW).pack(side="left", padx=(0, 8))
        tk.Label(lbl_frame, textvariable=self.var_score_label,
                 font=("Helvetica", 9, "italic"),
                 bg=BG_DARK, fg=FG_MAIN).pack(side="left")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Score.Horizontal.TProgressbar",
                         troughcolor=BG_CARD, background=FG_GREEN, thickness=20)

        self.score_progress = ttk.Progressbar(
            self, orient="horizontal", length=580, maximum=100,
            style="Score.Horizontal.TProgressbar"
        )
        self.score_progress.pack(padx=26, pady=(0, 6))

    def _build_live_app_label(self):
        """Small label showing what app is active RIGHT NOW."""
        self.var_live_app = tk.StringVar(value="Current app: —")
        tk.Label(self, textvariable=self.var_live_app,
                 font=("Helvetica", 9, "italic"),
                 bg=BG_DARK, fg="#585b70").pack(pady=(0, 2))

    def _make_button(self, parent, text, command, color=FG_MAIN, width=22):
        return tk.Button(
            parent, text=text, command=command,
            bg=BTN_BG, fg=color, activebackground=BTN_ACTIVE,
            activeforeground=color, font=("Helvetica", 10, "bold"),
            relief="flat", cursor="hand2", width=width, pady=7
        )

    def _build_buttons(self):
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=8)

        row_a = tk.Frame(self, bg=BG_DARK)
        row_a.pack(pady=4)
        self.btn_start = self._make_button(row_a, "▶  Start Tracking",
                                           self._on_start, color=FG_GREEN)
        self.btn_start.pack(side="left", padx=8)
        self.btn_stop  = self._make_button(row_a, "■  Stop Tracking",
                                           self._on_stop, color=FG_RED)
        self.btn_stop.pack(side="left", padx=8)
        self.btn_stop.config(state="disabled")

        row_b = tk.Frame(self, bg=BG_DARK)
        row_b.pack(pady=4)
        self._make_button(row_b, "📋  Today's Report",
                          self._on_daily_report).pack(side="left", padx=8)
        self._make_button(row_b, "📆  Weekly Report",
                          self._on_weekly_report).pack(side="left", padx=8)

        row_c = tk.Frame(self, bg=BG_DARK)
        row_c.pack(pady=4)
        self._make_button(row_c, "📅  History",
                          self._on_history).pack(side="left", padx=8)
        self._make_button(row_c, "📊  Charts",
                  self._on_charts).pack(side="left", padx=8)
        self._make_button(row_c, "⚙  Settings",
                          self._on_settings).pack(side="left", padx=8)

        row_d = tk.Frame(self, bg=BG_DARK)
        row_d.pack(pady=4)
        self._make_button(row_d, "✖  Exit",
                          self._on_exit, color=FG_RED, width=46).pack()

    def _build_footer(self):
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=6)
        self.var_footer = tk.StringVar(
            value=f"Digital Behavior Analyzer  •  {datetime.now().strftime('%A, %d %B %Y')}")
        tk.Label(self, textvariable=self.var_footer,
                 font=("Helvetica", 8),
                 bg=BG_DARK, fg="#585b70").pack(pady=(0, 8))


    def _refresh_stats(self):
        """Pull today's data from Analyzer and update all widgets."""
        try:
            summary = self.analyzer.get_summary()

            self.var_total.set(summary.get("total_usage",    "0h 00m"))
            self.var_active.set(summary.get("active_time",   "0h 00m"))
            self.var_idle.set(summary.get("idle_time",       "0h 00m"))
            self.var_app.set(summary.get("most_used_app",    "—"))
            self.var_sessions.set(str(summary.get("sessions", 0)))
            self.var_longest.set(summary.get("longest_session", "0h 00m"))

            self.var_productive.set(summary.get("productive",     "0h 00m"))
            self.var_entertainment.set(summary.get("entertainment","0h 00m"))
            self.var_communication.set(summary.get("communication","0h 00m"))
            self.var_other.set(summary.get("other",               "0h 00m"))

            score = summary.get("score", 0)
            self.var_score.set(f"{score} / 100")
            self.score_progress["value"] = score

            reminder_minutes = float(storage.load_settings().get("usage_reminder_minutes", 60))
            if reminder_minutes != self._usage_reminder_minutes:
                self._usage_reminder_minutes = reminder_minutes
                self._next_usage_reminder_secs = (
                    reminder_minutes * 60 if reminder_minutes > 0 else None)
            active_secs = (float(summary.get("active_secs", 0))
                           + self.tracker.get_current_session_seconds())
            if (self.tracker.is_tracking and self._next_usage_reminder_secs is not None
                    and active_secs >= self._next_usage_reminder_secs):
                messagebox.showinfo(
                    "Usage Reminder",
                    f"You have been actively using your computer for "
                    f"{summary.get('active_time', 'a while')}.\n\n"
                    "Consider taking a short break.",
                    parent=self
                )
                self._next_usage_reminder_secs += reminder_minutes * 60

            style = ttk.Style(self)
            if score >= 70:
                style.configure("Score.Horizontal.TProgressbar", background=FG_GREEN)
                self.var_score_label.set("Excellent 🌟" if score >= 80 else "Good 👍")
            elif score >= 40:
                style.configure("Score.Horizontal.TProgressbar", background=FG_YELLOW)
                self.var_score_label.set("Fair ⚠")
            else:
                style.configure("Score.Horizontal.TProgressbar", background=FG_RED)
                self.var_score_label.set("Needs Improvement ❌")

            if self.tracker.is_tracking:
                self.var_live_app.set(f"Current app: {self.tracker.current_app}")
            else:
                self.var_live_app.set("Current app: —")

        except Exception:
            pass

        self.after(self.REFRESH_MS, self._refresh_stats)


    def _on_start(self):
        self.tracker.start()
        self.status_dot.config(fg=FG_GREEN)
        self.status_label.config(text="Tracking active...")
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")

    def _on_stop(self):
        self.tracker.stop()
        self.status_dot.config(fg=FG_RED)
        self.status_label.config(text="Tracking stopped")
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.var_live_app.set("Current app: —")
        self._refresh_stats()

    def _on_daily_report(self):
        try:
            result = rpt.generate_daily_report()
            show_report(self, "📋  Today's Daily Report", result["txt_content"])
        except Exception as e:
            messagebox.showerror("Report Error", str(e))

    def _on_weekly_report(self):
        try:
            result = rpt.generate_weekly_report()
            show_report(self, "📆  Weekly Report", result["txt_content"])
        except Exception as e:
            messagebox.showerror("Report Error", str(e))

    def _on_history(self):
        open_history_window(self)

    def _on_charts(self):
        open_charts_window(self)

    def _on_settings(self):
        open_settings_window(self, tracker=self.tracker)

    def _on_exit(self):
        if self.tracker.is_tracking:
            self.tracker.stop()
        self.destroy()
