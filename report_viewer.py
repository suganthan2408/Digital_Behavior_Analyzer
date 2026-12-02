"""
report_viewer.py
----------------
Popup window that shows a generated report (Today / Weekly).
"""

import tkinter as tk
from tkinter import ttk, scrolledtext

BG_DARK   = "#1e1e2e"
BG_CARD   = "#2a2a3e"
FG_MAIN   = "#cdd6f4"
FG_ACCENT = "#89b4fa"
FG_MAUVE  = "#cba6f7"
BTN_BG    = "#313244"
BTN_ACT   = "#45475a"


def show_report(parent, title: str, content: str):
    """Open a scrollable read-only text window with `content`."""
    win = tk.Toplevel(parent)
    win.title(title)
    win.geometry("620x620")
    win.resizable(True, True)
    win.configure(bg=BG_DARK)

    tk.Label(win, text=title,
             font=("Helvetica", 13, "bold"),
             bg=BG_DARK, fg=FG_MAUVE).pack(pady=(12, 4))
    ttk.Separator(win, orient="horizontal").pack(fill="x", padx=14, pady=4)

    viewer = scrolledtext.ScrolledText(
        win, bg=BG_CARD, fg=FG_MAIN,
        font=("Consolas", 9), relief="flat", bd=6,
        wrap="word", state="normal"
    )
    viewer.insert("end", content)
    viewer.config(state="disabled")
    viewer.pack(fill="both", expand=True, padx=14, pady=4)

    tk.Button(win, text="✖  Close", command=win.destroy,
              bg=BTN_BG, fg=FG_MAIN, activebackground=BTN_ACT,
              font=("Helvetica", 10, "bold"), relief="flat",
              cursor="hand2", padx=10, pady=6).pack(pady=8)
