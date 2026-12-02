import ctypes
import ctypes.wintypes
import threading
import time
from datetime import datetime

import storage



def _get_active_window_title() -> str:
    """Return the title of the currently focused window (Windows only)."""
    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return "Unknown"
        buf = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip() or "Unknown"
        return title
    except Exception:
        return "Unknown"


def _get_last_input_seconds() -> float:
    """
    Return how many seconds have passed since the last keyboard/mouse input.
    Uses Windows GetLastInputInfo API.
    """
    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.wintypes.UINT),
                    ("dwTime",  ctypes.wintypes.DWORD)]

    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
    millis_since_boot = ctypes.windll.kernel32.GetTickCount()
    idle_millis = millis_since_boot - info.dwTime
    return idle_millis / 1000.0


def _extract_app_name(window_title: str) -> str:
    """
    Derive a short application name from a window title.
    Most titles follow the pattern  'Document – AppName'.
    Falls back to the full title if no separator is found.
    """
    for sep in [" – ", " - ", " | ", " — "]:
        if sep in window_title:
            return window_title.split(sep)[-1].strip()
    parts = window_title.strip().split()
    if len(parts) > 4:
        return parts[-1]
    return window_title.strip() or "Unknown"



class Tracker:
    POLL_INTERVAL = 1          

    def __init__(self):
        self.is_tracking:  bool = False
        self.is_idle:      bool = False
        self.current_app:  str  = "—"
        self.session_count: int = 0

        self._thread:          threading.Thread | None = None
        self._stop_event:      threading.Event         = threading.Event()
        self._idle_threshold:  float                   = self._load_threshold()

        self._session_app:   str            = ""
        self._session_start: datetime | None = None

        self._idle_start: datetime | None = None


    def start(self):
        """Begin tracking in a daemon background thread."""
        if self.is_tracking:
            return
        self._idle_threshold = self._load_threshold()
        self._stop_event.clear()
        self.is_tracking = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop tracking and flush any open session / idle period."""
        if not self.is_tracking:
            return
        self._stop_event.set()
        self.is_tracking = False
        self._flush_session()
        self._flush_idle()
        self.current_app = "—"
        self.is_idle     = False

    def reload_settings(self):
        """Reload idle threshold from settings (called after settings change)."""
        self._idle_threshold = self._load_threshold()

    def get_current_session_seconds(self) -> float:
        """Return elapsed time for the currently open active session."""
        if self.is_idle or self._session_start is None:
            return 0.0
        return max(0.0, (datetime.now() - self._session_start).total_seconds())


    @staticmethod
    def _load_threshold() -> float:
        """Read idle threshold from settings.json (default 5 min)."""
        settings = storage.load_settings()
        return float(settings.get("idle_threshold_minutes", 5)) * 60

    def _run(self):
        """Main polling loop — runs in the background thread."""
        while not self._stop_event.is_set():
            try:
                self._tick()
            except Exception:
                pass
            time.sleep(self.POLL_INTERVAL)

    def _tick(self):
        """Called every POLL_INTERVAL seconds."""
        idle_secs = _get_last_input_seconds()
        now       = datetime.now()

        if idle_secs >= self._idle_threshold:
            if not self.is_idle:
                self.is_idle    = True
                self._idle_start = now
                self._flush_session()
                self.current_app = "Idle"

        else:
            if self.is_idle:
                self._flush_idle()
                self.is_idle = False

            title    = _get_active_window_title()
            app_name = _extract_app_name(title)
            self.current_app = app_name

            if app_name != self._session_app:
                self._flush_session()
                self._session_app   = app_name
                self._session_start = now

    def _flush_session(self):
        """Save the current app session to activity.json and reset."""
        if not self._session_app or self._session_start is None:
            self._session_app   = ""
            self._session_start = None
            return

        end_time = datetime.now()
        duration = (end_time - self._session_start).total_seconds()

        if duration >= 2:
            session = {
                "app":        self._session_app,
                "category":   storage.get_app_category(self._session_app),
                "date":       self._session_start.strftime("%Y-%m-%d"),
                "start_time": self._session_start.strftime("%H:%M:%S"),
                "end_time":   end_time.strftime("%H:%M:%S"),
                "duration_seconds": round(duration, 1)
            }
            storage.append_session(session)
            self.session_count += 1

        self._session_app   = ""
        self._session_start = None

    def _flush_idle(self):
        if self._idle_start is None:
            return
        end_time = datetime.now()
        duration = (end_time - self._idle_start).total_seconds()
        if duration >= 2:
            idle_record = {
                "date":       self._idle_start.strftime("%Y-%m-%d"),
                "start_time": self._idle_start.strftime("%H:%M:%S"),
                "end_time":   end_time.strftime("%H:%M:%S"),
                "duration_seconds": round(duration, 1)
            }
            storage.append_idle_session(idle_record)
        self._idle_start = None
