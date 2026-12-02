"""
history.py
----------
History window — shows all saved reports and lets the user view them.
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

import storage
import reports as rpt

BG_DARK   = "#1e1e2e"
BG_CARD   = "#2a2a3e"
FG_MAIN   = "#cdd6f4"
FG_ACCENT = "#89b4fa"
FG_GREEN  = "#a6e3a1"
FG_MAUVE  = "#cba6f7"
FG_YELLOW = "#f9e2af"
BTN_BG    = "#313244"
BTN_ACT   = "#45475a"


def open_history_window(parent):
    """Open the History Toplevel window."""
    HistoryWindow(parent)


class HistoryWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("History — Previous Reports")
        self.geometry("780x560")
        self.resizable(True, True)
        self.configure(bg=BG_DARK)
        self._build_ui()
        self._load_file_list()


    def _build_ui(self):
        tk.Label(self, text="📅  Report History",
                 font=("Helvetica", 14, "bold"),
                 bg=BG_DARK, fg=FG_MAUVE).pack(pady=(14, 4))
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=16, pady=4)

        pane = tk.PanedWindow(self, orient="horizontal",
                              bg=BG_DARK, sashwidth=5, sashrelief="flat")
        pane.pack(fill="both", expand=True, padx=12, pady=6)

        left = tk.Frame(pane, bg=BG_DARK, width=220)
        pane.add(left, minsize=180)

        tk.Label(left, text="Saved Reports", font=("Helvetica", 9, "bold"),
                 bg=BG_DARK, fg=FG_ACCENT).pack(anchor="w", padx=6, pady=(4, 2))

        list_frame = tk.Frame(left, bg=BG_CARD,
                              highlightbackground="#44475a", highlightthickness=1)
        list_frame.pack(fill="both", expand=True, padx=4)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical")
        self.file_listbox = tk.Listbox(
            list_frame, bg=BG_CARD, fg=FG_MAIN,
            selectbackground=FG_ACCENT, selectforeground=BG_DARK,
            font=("Consolas", 9), relief="flat", bd=0,
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.file_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.file_listbox.pack(fill="both", expand=True)
        self.file_listbox.bind("<<ListboxSelect>>", self._on_select)

        right = tk.Frame(pane, bg=BG_DARK)
        pane.add(right, minsize=380)

        tk.Label(right, text="Report Content", font=("Helvetica", 9, "bold"),
                 bg=BG_DARK, fg=FG_ACCENT).pack(anchor="w", padx=6, pady=(4, 2))

        self.text_viewer = scrolledtext.ScrolledText(
            right, bg=BG_CARD, fg=FG_MAIN,
            font=("Consolas", 9), relief="flat", bd=0,
            wrap="word", state="disabled"
        )
        self.text_viewer.pack(fill="both", expand=True, padx=4)

        btn_frame = tk.Frame(self, bg=BG_DARK)
        btn_frame.pack(pady=8)

        self._btn(btn_frame, "🔄  Refresh",       self._load_file_list).pack(side="left", padx=6)
        self._btn(btn_frame, "📋  New Daily",      self._gen_daily).pack(side="left", padx=6)
        self._btn(btn_frame, "📆  New Weekly",     self._gen_weekly).pack(side="left", padx=6)
        self._btn(btn_frame, "📂  Open Folder",    self._open_folder).pack(side="left", padx=6)
        self._btn(btn_frame, "✖  Close",           self.destroy, FG_MAUVE).pack(side="left", padx=6)

    def _btn(self, parent, text, cmd, color=FG_MAIN):
        return tk.Button(parent, text=text, command=cmd,
                         bg=BTN_BG, fg=color, activebackground=BTN_ACT,
                         activeforeground=color, font=("Helvetica", 9, "bold"),
                         relief="flat", cursor="hand2", padx=8, pady=5)


    def _load_file_list(self):
        self.file_listbox.delete(0, "end")
        files = storage.list_report_files()
        if not files:
            self.file_listbox.insert("end", "(no reports yet)")
        for f in files:
            self.file_listbox.insert("end", f)

    def _on_select(self, _event=None):
        sel = self.file_listbox.curselection()
        if not sel:
            return
        filename = self.file_listbox.get(sel[0])
        if filename.startswith("("):
            return
        path = os.path.join(storage.REPORTS_DIR, filename)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except IOError as e:
            content = f"Could not read file:\n{e}"

        self.text_viewer.config(state="normal")
        self.text_viewer.delete("1.0", "end")
        self.text_viewer.insert("end", content)
        self.text_viewer.config(state="disabled")


    def _gen_daily(self):
        try:
            result = rpt.generate_daily_report()
            messagebox.showinfo("Daily Report",
                                f"Saved:\n{result['txt_path']}\n{result['json_path']}")
            self._load_file_list()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _gen_weekly(self):
        try:
            result = rpt.generate_weekly_report()
            messagebox.showinfo("Weekly Report",
                                f"Saved:\n{result['txt_path']}\n{result['json_path']}")
            self._load_file_list()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _open_folder(self):
        try:
            os.startfile(storage.REPORTS_DIR)
        except Exception as e:
            messagebox.showerror("Error", str(e))
