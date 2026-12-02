"""
settings.py
-----------
Settings window — lets the user configure:
  • Idle threshold (minutes)
  • Auto-tracking on startup
  • Application category overrides
"""

import tkinter as tk
from tkinter import ttk, messagebox
import storage

BG_DARK   = "#1e1e2e"
BG_CARD   = "#2a2a3e"
FG_MAIN   = "#cdd6f4"
FG_ACCENT = "#89b4fa"
FG_GREEN  = "#a6e3a1"
FG_RED    = "#f38ba8"
FG_MAUVE  = "#cba6f7"
FG_YELLOW = "#f9e2af"
BTN_BG    = "#313244"
BTN_ACT   = "#45475a"


def open_settings_window(parent, tracker=None):
    """Open the Settings Toplevel window."""
    SettingsWindow(parent, tracker)


class SettingsWindow(tk.Toplevel):
    def __init__(self, parent, tracker=None):
        super().__init__(parent)
        self.tracker = tracker
        self.title("Settings")
        self.geometry("560x620")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)
        self._load_data()
        self._build_ui()

    def _load_data(self):
        self._settings   = storage.load_settings()
        self._cat_data   = storage.load_categories()


    def _build_ui(self):
        tk.Label(self, text="⚙  Settings",
                 font=("Helvetica", 14, "bold"),
                 bg=BG_DARK, fg=FG_MAUVE).pack(pady=(14, 4))
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=16, pady=4)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=12, pady=6)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook",        background=BG_DARK, borderwidth=0)
        style.configure("TNotebook.Tab",    background=BTN_BG,  foreground=FG_MAIN,
                         padding=[10, 5])
        style.map("TNotebook.Tab",
                  background=[("selected", BG_CARD)],
                  foreground=[("selected", FG_ACCENT)])

        self._build_general_tab(notebook)
        self._build_categories_tab(notebook)
        self._build_overrides_tab(notebook)

        btn_row = tk.Frame(self, bg=BG_DARK)
        btn_row.pack(pady=10)
        self._btn(btn_row, "💾  Save Settings", self._save, FG_GREEN).pack(side="left", padx=8)
        self._btn(btn_row, "✖  Cancel",          self.destroy, FG_RED).pack(side="left", padx=8)


    def _build_general_tab(self, nb):
        frame = tk.Frame(nb, bg=BG_DARK)
        nb.add(frame, text="  General  ")

        self._section(frame, "Idle Detection")

        row = tk.Frame(frame, bg=BG_DARK)
        row.pack(fill="x", padx=20, pady=6)
        tk.Label(row, text="Idle threshold (minutes):",
                 bg=BG_DARK, fg=FG_MAIN, font=("Helvetica", 10)).pack(side="left")

        self.var_idle = tk.StringVar(
            value=str(self._settings.get("idle_threshold_minutes", 5)))
        tk.Spinbox(row, from_=1, to=60, textvariable=self.var_idle,
                   width=6, font=("Helvetica", 10),
                   bg=BG_CARD, fg=FG_MAIN, buttonbackground=BTN_BG,
                   relief="flat", insertbackground=FG_MAIN).pack(side="left", padx=10)

        tk.Label(frame,
                 text="The app will mark you as idle after this many minutes\n"
                      "of no keyboard or mouse activity.",
                 bg=BG_DARK, fg="#585b70", font=("Helvetica", 9),
                 justify="left").pack(anchor="w", padx=20)

        self._section(frame, "Usage Reminder")

        reminder_row = tk.Frame(frame, bg=BG_DARK)
        reminder_row.pack(fill="x", padx=20, pady=6)
        tk.Label(reminder_row, text="Remind me after (minutes):",
                 bg=BG_DARK, fg=FG_MAIN, font=("Helvetica", 10)).pack(side="left")

        self.var_reminder = tk.StringVar(
            value=str(self._settings.get("usage_reminder_minutes", 60)))
        tk.Spinbox(reminder_row, from_=0, to=480, textvariable=self.var_reminder,
                   width=6, font=("Helvetica", 10),
                   bg=BG_CARD, fg=FG_MAIN, buttonbackground=BTN_BG,
                   relief="flat", insertbackground=FG_MAIN).pack(side="left", padx=10)

        tk.Label(frame,
                 text="A reminder appears while tracking after this much active time.\n"
                      "Use 0 to turn reminders off.",
                 bg=BG_DARK, fg="#585b70", font=("Helvetica", 9),
                 justify="left").pack(anchor="w", padx=20)
        self._section(frame, "Startup")

        self.var_auto = tk.BooleanVar(
            value=self._settings.get("auto_tracking", False))
        tk.Checkbutton(
            frame,
            text="  Start tracking automatically when the app opens",
            variable=self.var_auto,
            bg=BG_DARK, fg=FG_MAIN, selectcolor=BG_CARD,
            activebackground=BG_DARK, activeforeground=FG_ACCENT,
            font=("Helvetica", 10)
        ).pack(anchor="w", padx=20, pady=6)


    def _build_categories_tab(self, nb):
        frame = tk.Frame(nb, bg=BG_DARK)
        nb.add(frame, text="  Categories  ")

        tk.Label(frame,
                 text="Add keywords for each category (one per line, lowercase).\n"
                      "If a window title contains a keyword, it is classified there.",
                 bg=BG_DARK, fg=FG_MAIN, font=("Helvetica", 9),
                 justify="left").pack(anchor="w", padx=14, pady=(10, 4))

        cats = self._cat_data.get("categories", {})
        self.cat_texts: dict[str, tk.Text] = {}

        for cat, color in [("productive",    FG_GREEN),
                            ("entertainment", FG_RED),
                            ("communication", FG_ACCENT),
                            ("other",         FG_YELLOW)]:
            row = tk.Frame(frame, bg=BG_DARK)
            row.pack(fill="x", padx=14, pady=4)

            tk.Label(row, text=cat.capitalize(),
                     font=("Helvetica", 9, "bold"),
                     bg=BG_DARK, fg=color, width=14, anchor="w").pack(side="left")

            txt = tk.Text(row, height=3, width=38,
                          bg=BG_CARD, fg=FG_MAIN, insertbackground=FG_MAIN,
                          font=("Consolas", 9), relief="flat", bd=4)
            txt.insert("end", "\n".join(cats.get(cat, [])))
            txt.pack(side="left")
            self.cat_texts[cat] = txt


    def _build_overrides_tab(self, nb):
        frame = tk.Frame(nb, bg=BG_DARK)
        nb.add(frame, text="  App Overrides  ")

        tk.Label(frame,
                 text="Force specific apps into a category.\n"
                      "Format per line:  appname = category\n"
                      "Example:          chrome = productive",
                 bg=BG_DARK, fg=FG_MAIN, font=("Helvetica", 9),
                 justify="left").pack(anchor="w", padx=14, pady=(10, 6))

        self.overrides_text = tk.Text(
            frame, height=16, width=52,
            bg=BG_CARD, fg=FG_MAIN, insertbackground=FG_MAIN,
            font=("Consolas", 10), relief="flat", bd=6
        )
        self.overrides_text.pack(padx=14)

        overrides = self._cat_data.get("app_overrides", {})
        for app, cat in overrides.items():
            self.overrides_text.insert("end", f"{app} = {cat}\n")


    def _save(self):
        """Validate and persist all settings."""
        errors = []

        try:
            idle_val = int(self.var_idle.get())
            if idle_val < 1 or idle_val > 60:
                raise ValueError
        except ValueError:
            errors.append("Idle threshold must be a whole number between 1 and 60.")

        try:
            reminder_val = int(self.var_reminder.get())
            if reminder_val < 0 or reminder_val > 480:
                raise ValueError
        except ValueError:
            errors.append("Usage reminder must be a whole number between 0 and 480.")

        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        settings = storage.load_settings()
        settings["idle_threshold_minutes"] = idle_val
        settings["usage_reminder_minutes"] = reminder_val
        settings["auto_tracking"]          = self.var_auto.get()
        storage.save_settings(settings)

        cat_data = storage.load_categories()
        for cat, txt_widget in self.cat_texts.items():
            raw   = txt_widget.get("1.0", "end").strip()
            words = [w.strip().lower() for w in raw.splitlines() if w.strip()]
            cat_data["categories"][cat] = words
        
        raw_overrides = self.overrides_text.get("1.0", "end").strip()
        new_overrides = {}
        valid_cats    = {"productive", "entertainment", "communication", "other"}
        for line in raw_overrides.splitlines():
            line = line.strip()
            if not line or "=" not in line:
                continue
            parts = line.split("=", 1)
            app   = parts[0].strip().lower()
            cat   = parts[1].strip().lower()
            if app and cat in valid_cats:
                new_overrides[app] = cat
        cat_data["app_overrides"] = new_overrides
        storage.save_categories(cat_data)

        if self.tracker:
            self.tracker.reload_settings()

        messagebox.showinfo("Saved", "Settings saved successfully.")
        self.destroy()


    def _section(self, parent, title: str):
        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=14, pady=(12, 2))
        tk.Label(parent, text=title, font=("Helvetica", 10, "bold"),
                 bg=BG_DARK, fg=FG_ACCENT).pack(anchor="w", padx=14, pady=(2, 4))

    def _btn(self, parent, text, cmd, color=FG_MAIN):
        return tk.Button(parent, text=text, command=cmd,
                         bg=BTN_BG, fg=color, activebackground=BTN_ACT,
                         activeforeground=color, font=("Helvetica", 10, "bold"),
                         relief="flat", cursor="hand2", padx=10, pady=6)
