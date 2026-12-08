import os
import re
import json
import hashlib
import shutil
import locale
import datetime
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog


class ToolTip:
    """Create a tooltip for a given widget."""
    
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)
        
    def show_tip(self, event=None):
        """Display the tooltip."""
        if self.tip_window or not self.text:
            return
        
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 25
        
        try:
            if hasattr(self.widget, 'bbox'):
                bbox = self.widget.bbox("insert")
                if bbox:
                    x, y, _, _ = bbox
                    x = x + self.widget.winfo_rootx() + 25
                    y = y + self.widget.winfo_rooty() + 25
        except:
            pass
        
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                        background="#2d3748", foreground="#f5f6f8",
                        relief=tk.SOLID, borderwidth=1,
                        font=("Segoe UI", 9))
        label.pack(ipadx=1)
        
    def hide_tip(self, event=None):
        """Hide the tooltip."""
        tw = self.tip_window
        self.tip_window = None
        if tw:
            tw.destroy()

import pandas as pd
from sqlalchemy import create_engine, text
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from mpl_toolkits.mplot3d import Axes3D
import seaborn as sns
import numpy as np
from scipy.interpolate import griddata
from scipy.cluster.hierarchy import dendrogram, linkage
from matplotlib.ticker import MaxNLocator


class _ThemedMessageBox:
    _KINDS = {
        "info": ("i", "ACCENT"),
        "warning": ("!", "WARN"),
        "error": ("\u2715", "DANGER"),
        "question": ("?", "ACCENT"),
    }

    def _resolve_parent(self, parent):
        try:
            if parent is not None:
                return parent.winfo_toplevel()
        except Exception:
            pass
        return tk._default_root

    def _show(self, kind, title, message, buttons, default, cancel_value, parent=None):
        owner = self._resolve_parent(parent)
        if owner is None:
            return cancel_value
        glyph, colour_name = self._KINDS[kind]
        colour = {"ACCENT": ACCENT, "WARN": "#d98f1a", "DANGER": DANGER}[colour_name]
        message = "" if message is None else str(message)

        dlg = tk.Toplevel(owner)
        dlg.withdraw()
        dlg.title(str(title))
        dlg.configure(bg=BORDER)
        dlg.resizable(False, False)
        try:
            dlg.transient(owner)
        except Exception:
            pass
        result = {"value": cancel_value}

        outer = tk.Frame(dlg, bg=PANEL)
        outer.pack(fill="both", expand=True, padx=1, pady=1)
        tk.Frame(outer, bg=colour, height=4).pack(fill="x")

        body = tk.Frame(outer, bg=PANEL)
        body.pack(fill="both", expand=True, padx=22, pady=(18, 14))

        badge = tk.Canvas(body, width=46, height=46, bg=PANEL, highlightthickness=0)
        badge.create_oval(2, 2, 44, 44, fill=colour, outline=colour)
        badge.create_text(23, 23, text=glyph, fill="#ffffff", font=("Segoe UI", 17, "bold"))
        badge.pack(side="left", anchor="n", padx=(0, 16))

        text_col = tk.Frame(body, bg=PANEL)
        text_col.pack(side="left", fill="both", expand=True)
        tk.Label(text_col, text=str(title), bg=PANEL, fg=TEXT, font=FONT_BOLD,
                 anchor="w", justify="left", wraplength=430).pack(fill="x")
        if len(message) > 700 or message.count("\n") > 12:
            box = tk.Frame(text_col, bg=PANEL)
            box.pack(fill="both", expand=True, pady=(8, 0))
            sb = ttk.Scrollbar(box, orient="vertical")
            txt = tk.Text(box, width=58, height=12, wrap="word", bg=PANEL_ALT, fg=TEXT,
                          font=FONT_SMALL, borderwidth=0, highlightthickness=0,
                          yscrollcommand=sb.set)
            sb.config(command=txt.yview)
            txt.insert("1.0", message)
            txt.configure(state="disabled")
            sb.pack(side="right", fill="y")
            txt.pack(side="left", fill="both", expand=True)
        else:
            tk.Label(text_col, text=message, bg=PANEL, fg=TEXT_MUTED, font=FONT,
                     anchor="w", justify="left", wraplength=430).pack(fill="x", pady=(8, 0))

        bar = tk.Frame(outer, bg=PANEL_ALT)
        bar.pack(fill="x")
        inner = tk.Frame(bar, bg=PANEL_ALT)
        inner.pack(side="right", padx=16, pady=12)

        def finish(value):
            result["value"] = value
            try:
                dlg.grab_release()
            except Exception:
                pass
            dlg.destroy()

        btn_widgets = {}
        for label, value in buttons:
            style = "Accent.TButton" if label == default else "Ghost.TButton"
            b = ttk.Button(inner, text=label, style=style, command=lambda v=value: finish(v))
            b.pack(side="left", padx=(8, 0), ipadx=10)
            btn_widgets[label] = b
        default_btn = btn_widgets.get(default) or next(iter(btn_widgets.values()))

        dlg.bind("<Return>", lambda e: default_btn.invoke())
        dlg.bind("<Escape>", lambda e: finish(cancel_value))
        dlg.protocol("WM_DELETE_WINDOW", lambda: finish(cancel_value))

        dlg.update_idletasks()
        w, h = dlg.winfo_reqwidth(), dlg.winfo_reqheight()
        try:
            ox, oy = owner.winfo_rootx(), owner.winfo_rooty()
            ow, oh = owner.winfo_width(), owner.winfo_height()
            if ow < 50 or oh < 50:
                raise ValueError
            x, y = ox + (ow - w) // 2, oy + (oh - h) // 2
        except Exception:
            x = (dlg.winfo_screenwidth() - w) // 2
            y = (dlg.winfo_screenheight() - h) // 2
        dlg.geometry(f"+{max(0, x)}+{max(0, y)}")
        dlg.deiconify()
        dlg.lift()
        try:
            dlg.wait_visibility()
            dlg.grab_set()
        except Exception:
            pass
        default_btn.focus_set()
        owner.wait_window(dlg)
        return result["value"]

    def showinfo(self, title=None, message=None, **kw):
        return self._show("info", title, message, [("OK", "ok")], "OK", "ok", kw.get("parent"))

    def showwarning(self, title=None, message=None, **kw):
        return self._show("warning", title, message, [("OK", "ok")], "OK", "ok", kw.get("parent"))

    def showerror(self, title=None, message=None, **kw):
        return self._show("error", title, message, [("OK", "ok")], "OK", "ok", kw.get("parent"))

    def askyesno(self, title=None, message=None, **kw):
        default = "No" if kw.get("default") == "no" else "Yes"
        return bool(self._show("question", title, message, [("No", False), ("Yes", True)],
                               default, False, kw.get("parent")))

    def askokcancel(self, title=None, message=None, **kw):
        return bool(self._show("question", title, message, [("Cancel", False), ("OK", True)],
                               "OK", False, kw.get("parent")))

    def askretrycancel(self, title=None, message=None, **kw):
        return bool(self._show("warning", title, message, [("Cancel", False), ("Retry", True)],
                               "Retry", False, kw.get("parent")))

    def askyesnocancel(self, title=None, message=None, **kw):
        return self._show("question", title, message,
                          [("Cancel", None), ("No", False), ("Yes", True)], "Yes", None,
                          kw.get("parent"))

    def askquestion(self, title=None, message=None, **kw):
        return "yes" if self.askyesno(title, message, **kw) else "no"


messagebox = _ThemedMessageBox()

matplotlib.use('TkAgg')
sns.set_palette("husl")

try:
    import gamry_parser
    _HAS_GAMRY_PARSER = True
except ImportError:
    _HAS_GAMRY_PARSER = False


def _robust_atof(value: str) -> float:
    """Drop-in replacement for locale.atof that also handles European-style
    decimal-comma numbers (e.g. '2,00000E+003' meaning 2000.0), which some
    Gamry instruments/software export regardless of the running machine's
    locale settings. Falls back to the real locale.atof for anything else."""
    s = value.strip()
    try:
        return float(s)
    except ValueError:
        pass
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return locale.atof(s)


if _HAS_GAMRY_PARSER:
    locale.atof = _robust_atof


_WHEEL_CANVASES = []
_WHEEL_INSTALLED = False


def _widget_alive(w):
    try:
        return bool(w.winfo_exists())
    except Exception:
        return False


def _global_wheel(event):
    try:
        root = event.widget.winfo_toplevel()
        w = root.winfo_containing(event.x_root, event.y_root)
    except Exception:
        return
    if w is None:
        return
    try:
        cls = w.winfo_class()
        if cls in ("Treeview", "Listbox") or (cls == "Text" and w.yview() != (0.0, 1.0)):
            return
    except Exception:
        pass
    try:
        aqua = w.tk.call("tk", "windowingsystem") == "aqua"
    except Exception:
        aqua = False
    if getattr(event, "num", None) == 4:
        step = -1
    elif getattr(event, "num", None) == 5:
        step = 1
    elif aqua:
        step = -int(event.delta)
    else:
        step = -int(event.delta / 120) or (-1 if event.delta > 0 else 1)
    node = w
    while node is not None:
        if node in _WHEEL_CANVASES:
            try:
                if node.yview() != (0.0, 1.0):
                    node.yview_scroll(step, "units")
                    return "break"
            except Exception:
                pass
        node = getattr(node, "master", None)


def register_wheel_canvas(canvas):
    """Make the mouse wheel scroll `canvas` whenever the pointer is over it or its contents."""
    global _WHEEL_INSTALLED
    _WHEEL_CANVASES[:] = [c for c in _WHEEL_CANVASES if _widget_alive(c)]
    _WHEEL_CANVASES.append(canvas)
    if not _WHEEL_INSTALLED:
        _WHEEL_INSTALLED = True
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            canvas.bind_all(seq, _global_wheel, add="+")


class ActionHistory:
    """Process-wide singleton log of user actions, shared by every tab.
    Persisted to a small JSON file next to this script so the History tab
    still shows past actions after closing and reopening the app."""

    _log = []
    _listeners = []
    _log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history_log.json")
    _max_entries = 5000
    _loaded = False

    @classmethod
    def _ensure_loaded(cls):
        """Lazily load previously-saved history from disk, once."""
        if cls._loaded:
            return
        cls._loaded = True
        try:
            if os.path.isfile(cls._log_file):
                with open(cls._log_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    cls._log = data
        except Exception:
            cls._log = []

    @classmethod
    def _save(cls):
        try:
            with open(cls._log_file, "w", encoding="utf-8") as f:
                json.dump(cls._log[-cls._max_entries:], f, indent=2)
        except Exception:
            pass

    @classmethod
    def record(cls, tab: str, action: str, details: str = ""):
        cls._ensure_loaded()
        entry = {
            "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "tab": tab,
            "action": action,
            "details": details,
        }
        cls._log.append(entry)
        if len(cls._log) > cls._max_entries:
            cls._log = cls._log[-cls._max_entries:]
        cls._save()
        for cb in list(cls._listeners):
            try:
                cb(entry)
            except Exception:
                pass
        return entry

    @classmethod
    def all(cls):
        cls._ensure_loaded()
        return list(cls._log)

    @classmethod
    def clear(cls):
        cls._ensure_loaded()
        cls._log = []
        cls._save()

    @classmethod
    def subscribe(cls, callback):
        cls._listeners.append(callback)

    @classmethod
    def unsubscribe(cls, callback):
        try:
            cls._listeners.remove(callback)
        except ValueError:
            pass


THEMES = {
    "light": dict(
        BG="#ebe4d6", PANEL="#fffdf8", PANEL_ALT="#f3ece0",
        ACCENT="#b5502a", ACCENT_DARK="#8f3d1c", ACCENT_TEXT="#ffffff",
        LINE_COLOR="#b5502a", LINE_WIDTH=2.4,
        DANGER="#c93a2f", DANGER_DARK="#a52f26",
        TEXT="#2b241d", TEXT_MUTED="#6a5d4c",
        BORDER="#cbbda3", GHOST_HOVER="#e6dac6",
    ),
    "dark": dict(
        BG="#0f1720", PANEL="#17212b", PANEL_ALT="#1e2b38",
        ACCENT="#33c9a3", ACCENT_DARK="#249c80", ACCENT_TEXT="#06231c",
        LINE_COLOR="#1ff2c7", LINE_WIDTH=2.6,
        DANGER="#e05a5a", DANGER_DARK="#b84545",
        TEXT="#e7edf2", TEXT_MUTED="#8fa3b3",
        BORDER="#2c3c4c", GHOST_HOVER="#26374a",
    ),
}

CURRENT_THEME = "dark"


def apply_theme(mode):
    """Switch every shared color constant (and matplotlib's rcParams) to
    the given theme ('light' or 'dark'). Callers must rebuild the UI
    afterward so newly-created widgets pick up the new values."""
    global BG, PANEL, PANEL_ALT, ACCENT, ACCENT_DARK, ACCENT_TEXT, LINE_COLOR
    global LINE_WIDTH, DANGER, DANGER_DARK, TEXT, TEXT_MUTED, CURRENT_THEME
    global CATEGORICAL_PALETTE, BORDER, GHOST_HOVER

    t = THEMES[mode]
    BG, PANEL, PANEL_ALT = t["BG"], t["PANEL"], t["PANEL_ALT"]
    ACCENT, ACCENT_DARK, ACCENT_TEXT = t["ACCENT"], t["ACCENT_DARK"], t["ACCENT_TEXT"]
    LINE_COLOR, LINE_WIDTH = t["LINE_COLOR"], t["LINE_WIDTH"]
    DANGER, DANGER_DARK = t["DANGER"], t["DANGER_DARK"]
    TEXT, TEXT_MUTED = t["TEXT"], t["TEXT_MUTED"]
    BORDER, GHOST_HOVER = t["BORDER"], t["GHOST_HOVER"]
    CURRENT_THEME = mode

    CATEGORICAL_PALETTE = [
        ACCENT, "#34c759", "#f2b134", "#a685e2", "#ef6461",
        "#4cc9f0", "#ffb703", "#8ecae6", "#f4978e", "#43aa8b",
    ]

    if mode == "dark":
        plt.style.use("dark_background")
        matplotlib.rcParams.update({
            "figure.facecolor": PANEL, "axes.facecolor": PANEL_ALT,
            "axes.edgecolor": TEXT_MUTED, "axes.labelcolor": TEXT,
            "text.color": TEXT, "xtick.color": TEXT_MUTED, "ytick.color": TEXT_MUTED,
            "grid.color": TEXT_MUTED, "axes.grid": True, "grid.alpha": 0.3,
            "font.family": "Segoe UI",
        })
    else:
        plt.style.use("default")
        matplotlib.rcParams.update({
            "figure.facecolor": PANEL, "axes.facecolor": PANEL,
            "axes.edgecolor": BORDER, "axes.labelcolor": TEXT,
            "text.color": TEXT, "xtick.color": TEXT_MUTED, "ytick.color": TEXT_MUTED,
            "grid.color": BORDER, "axes.grid": True, "grid.alpha": 0.7,
            "font.family": "Segoe UI",
        })


apply_theme("dark")

GRAPH_COLORS = {
    "Histogram":            ("#4f8ff7", "#8ab8ff"),
    "KDE Plot":             ("#a685e2", "#c9a8ff"),
    "Box Plot":             ("#f2b134", "#ffd166"),
    "Violin Plot":          ("#ff6b9d", "#ff9dbd"),
    "ECDF Plot":            ("#22d3ee", "#67e8f9"),
    "Density Plot":         ("#fb923c", "#fdba74"),
    "Area Plot":            ("#34d399", "#6ee7b7"),
    "Bar Chart":            ("#38bdf8", "#7dd3fc"),
    "Scatter Plot":         ("#ff8a3d", "#ffb37a"),
    "Line Plot":            ("#22e6ff", "#22e6ff"),
    "Regression Plot":      ("#a3e635", "#ff5c8a"),
    "Impedance Plot":       ("#c084fc", "#e0b3ff"),
    "Efficiency Plot":      ("#facc15", "#ffe066"),
    "Temperature Analysis": ("#f472b6", "#f9a8d4"),
    "2D Histogram":         ("#38bdf8", "#7dd3fc"),
    "Heatmap":              ("#f59e0b", "#fbbf24"),
    "3D Scatter Plot":      ("#ff8a3d", "#ffb37a"),
    "3D Bubble Plot":       ("#f472b6", "#f9a8d4"),
    "3D Line Plot":         ("#22e6ff", "#22e6ff"),
    "3D Surface Plot":      ("#a3e635", "#bef264"),
    "3D Wireframe Plot":    ("#c084fc", "#e0b3ff"),
    "3D Contour Plot":      ("#facc15", "#ffe066"),
    "3D Trisurf Plot":      ("#34d399", "#6ee7b7"),
}


OPTIMIZED_LINE_PALETTE = [
    "#e6194B",
    "#3cb44b",
    "#4363d8",
    "#f58231",
    "#911eb4",
    "#42d4f4",
    "#f032e6",
    "#bfef45",
    "#469990",
    "#9A6324",
]


def get_categorical_colors(n):
    """Return n hex colors from CATEGORICAL_PALETTE, cycling with a slight
    lightness shift on repeat so charts needing more than the base palette
    size still get distinguishable (if repeating) colors instead of an
    IndexError or a jarring palette switch."""
    import colorsys
    base = CATEGORICAL_PALETTE
    if n <= len(base):
        return base[:n]
    colors = []
    for i in range(n):
        hexc = base[i % len(base)]
        cycle = i // len(base)
        if cycle == 0:
            colors.append(hexc)
            continue
        r, g, b = (int(hexc[j:j + 2], 16) / 255 for j in (1, 3, 5))
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        l = min(0.9, l + 0.15 * cycle)
        r2, g2, b2 = colorsys.hls_to_rgb(h, l, s)
        colors.append("#{:02x}{:02x}{:02x}".format(int(r2 * 255), int(g2 * 255), int(b2 * 255)))
    return colors


def get_wedge_text_color(hex_color):
    """Pick readable text (dark or light) for a label sitting on top of a
    given wedge color, based on the wedge's relative luminance."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return "#0f1720" if luminance > 0.55 else "#e7edf2"


FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 11, "bold")
FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SMALL = ("Segoe UI", 9)
STATS_FONT = ("Segoe UI", 8)

MAX_SHEET_NAME_LEN = 31
SYSTEM_DBS = {"information_schema", "mysql", "performance_schema", "sys"}

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CELL_DATA_ROOT = os.path.join(APP_DIR, "cell_data")

GROUP_META_FILENAME = "group_meta.json"
CELL_META_FILENAME = "cell_meta.json"


def build_shared_style(root: tk.Tk):
    """One ttk.Style setup shared by all tabs (styles are global per
    application, so this only needs to run once from the top-level window)."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure("TFrame", background=BG)
    style.configure("Panel.TFrame", background=PANEL)
    style.configure("TLabel", background=BG, foreground=TEXT, font=FONT)
    style.configure("Panel.TLabel", background=PANEL, foreground=TEXT, font=FONT)
    style.configure("Muted.TLabel", background=PANEL, foreground=TEXT_MUTED, font=FONT_SMALL)
    style.configure("Title.TLabel", background=BG, foreground=TEXT, font=FONT_TITLE)
    style.configure("PanelTitle.TLabel", background=PANEL, foreground=TEXT, font=FONT_TITLE)
    style.configure("PanelBold.TLabel", background=PANEL, foreground=TEXT, font=FONT_BOLD)

    style.configure("TEntry", fieldbackground=PANEL_ALT, foreground=TEXT,
                     insertcolor=TEXT, borderwidth=0)
    style.map(
        "TEntry",
        fieldbackground=[("disabled", PANEL_ALT), ("focus", PANEL_ALT)],
        foreground=[("disabled", TEXT_MUTED), ("!disabled", TEXT)],
    )

    style.configure("Accent.TButton", background=ACCENT, foreground=ACCENT_TEXT,
                     font=FONT_BOLD, borderwidth=0, padding=10)
    style.map("Accent.TButton", background=[("active", ACCENT_DARK)])

    style.configure("Ghost.TButton", background=PANEL_ALT, foreground=TEXT,
                     font=FONT, borderwidth=0, padding=8)
    style.map("Ghost.TButton", background=[("active", GHOST_HOVER)])

    style.configure("Danger.TButton", background=DANGER, foreground="#2a0d0d",
                     font=FONT, borderwidth=0, padding=8)
    style.map("Danger.TButton", background=[("active", DANGER_DARK)])

    style.configure("TRadiobutton", background=PANEL, foreground=TEXT, font=FONT)
    style.map("TRadiobutton", background=[("active", PANEL)])

    style.configure("TCheckbutton", background=PANEL, foreground=TEXT, font=FONT)
    style.map("TCheckbutton", background=[("active", PANEL)])

    style.configure("TCombobox", fieldbackground=PANEL_ALT, foreground=TEXT,
                     background=PANEL_ALT, borderwidth=0, arrowcolor=TEXT,
                     selectbackground=PANEL_ALT, selectforeground=TEXT)
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", PANEL_ALT), ("disabled", PANEL_ALT), ("!disabled", PANEL_ALT)],
        foreground=[("readonly", TEXT), ("disabled", TEXT_MUTED), ("!disabled", TEXT)],
        selectbackground=[("readonly", PANEL_ALT), ("!disabled", PANEL_ALT)],
        selectforeground=[("readonly", TEXT), ("!disabled", TEXT)],
        background=[("readonly", PANEL_ALT), ("active", PANEL_ALT)],
        arrowcolor=[("readonly", TEXT), ("active", TEXT)],
    )
    root.option_add("*TCombobox*Listbox.background", PANEL_ALT)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_DARK)
    root.option_add("*TCombobox*Listbox.selectForeground", ACCENT_TEXT)
    root.option_add("*TCombobox*Listbox.font", FONT)

    style.configure("TProgressbar", background=ACCENT, troughcolor=PANEL_ALT,
                     borderwidth=0)

    style.configure("Treeview", background=PANEL_ALT, fieldbackground=PANEL_ALT,
                     foreground=TEXT, rowheight=26, borderwidth=0, font=FONT_SMALL)
    style.configure("Treeview.Heading", background=PANEL, foreground=TEXT_MUTED,
                     font=FONT_SMALL, borderwidth=0)
    style.map("Treeview", background=[("selected", ACCENT_DARK)],
               foreground=[("selected", ACCENT_TEXT)])

    style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(8, 8, 8, 0))
    style.configure("TNotebook.Tab", background=PANEL, foreground=TEXT_MUTED,
                     font=FONT_BOLD, padding=(14, 10), borderwidth=0)
    style.map("TNotebook.Tab",
              background=[("selected", BG)],
              foreground=[("selected", TEXT)])
    
    style.configure("Success.TButton", background="#28a745", foreground="#06231c",
                     font=FONT_BOLD, borderwidth=0, padding=10)
    style.map("Success.TButton", background=[("active", "#218838")])
    
    style.configure("Info.TButton", background="#17a2b8", foreground="#06231c",
                     font=FONT_BOLD, borderwidth=0, padding=10)
    style.map("Info.TButton", background=[("active", "#138496")])
    
    style.configure("Warning.TButton", background="#ffc107", foreground="#06231c",
                     font=FONT_BOLD, borderwidth=0, padding=10)
    style.map("Warning.TButton", background=[("active", "#e0a800")])
    
    style.configure("TLabelframe", background=PANEL, foreground=TEXT, borderwidth=1,
                     relief="solid", bordercolor=PANEL_ALT)
    style.configure("TLabelframe.Label", background=PANEL, foreground=TEXT, font=FONT_BOLD)

    style.configure("Step.TLabelframe", background=PANEL, borderwidth=1,
                     relief="solid", bordercolor=BORDER, darkcolor=BORDER,
                     lightcolor=BORDER)
    style.configure("Step.TLabelframe.Label", background=PANEL, foreground=ACCENT,
                     font=FONT_BOLD, padding=(4, 2))
    style.map("Step.TLabelframe.Label", foreground=[("!disabled", ACCENT)])

    style.configure("TScrollbar", background=PANEL_ALT, troughcolor=BG,
                     bordercolor=BG, arrowcolor=TEXT_MUTED, relief="flat",
                     borderwidth=0, arrowsize=13, gripcount=0)
    style.map("TScrollbar",
              background=[("active", ACCENT_DARK), ("pressed", ACCENT)],
              arrowcolor=[("active", TEXT), ("pressed", TEXT)])
    style.configure("Vertical.TScrollbar", background=PANEL_ALT, troughcolor=BG,
                     bordercolor=BG, arrowcolor=TEXT_MUTED, relief="flat",
                     borderwidth=0, arrowsize=13, gripcount=0)
    style.map("Vertical.TScrollbar",
              background=[("active", ACCENT_DARK), ("pressed", ACCENT)],
              arrowcolor=[("active", TEXT), ("pressed", TEXT)])
    style.configure("Horizontal.TScrollbar", background=PANEL_ALT, troughcolor=BG,
                     bordercolor=BG, arrowcolor=TEXT_MUTED, relief="flat",
                     borderwidth=0, arrowsize=13, gripcount=0)
    style.map("Horizontal.TScrollbar",
              background=[("active", ACCENT_DARK), ("pressed", ACCENT)],
              arrowcolor=[("active", TEXT), ("pressed", TEXT)])
    try:
        style.layout("Vertical.TScrollbar",
                      [("Vertical.Scrollbar.trough", {"children":
                          [("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})],
                          "sticky": "ns"})])
        style.layout("Horizontal.TScrollbar",
                      [("Horizontal.Scrollbar.trough", {"children":
                          [("Horizontal.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})],
                          "sticky": "ew"})])
    except Exception:
        pass
    
    style.configure("Treeview", background=PANEL_ALT, fieldbackground=PANEL_ALT,
                     foreground=TEXT, rowheight=28, borderwidth=0, font=FONT_SMALL)
    style.configure("Treeview.Heading", background=PANEL, foreground=TEXT_MUTED,
                     font=FONT_BOLD, borderwidth=0, relief="flat")
    style.map("Treeview", background=[("selected", ACCENT_DARK)],
               foreground=[("selected", ACCENT_TEXT)])
    
    style.configure("History.Treeview", background=PANEL_ALT, fieldbackground=PANEL_ALT,
                     foreground=TEXT, rowheight=38, borderwidth=0, font=("Segoe UI", 10))
    style.configure("History.Treeview.Heading", background=ACCENT, foreground=ACCENT_TEXT,
                     font=FONT_BOLD, relief="flat", padding=(10, 9))
    style.map("History.Treeview", background=[("selected", ACCENT_DARK)],
               foreground=[("selected", ACCENT_TEXT)])
    style.map("History.Treeview.Heading", background=[("active", ACCENT_DARK)])

    style.configure("TSeparator", background=PANEL_ALT)
    
    style.configure("TButton", background=PANEL_ALT, foreground=TEXT, font=FONT,
                     bordercolor=BORDER, borderwidth=1, padding=6)
    style.map("TButton", background=[("active", GHOST_HOVER), ("disabled", PANEL)],
              foreground=[("disabled", TEXT_MUTED)])
    for _s in ("Accent.TButton", "Ghost.TButton", "Danger.TButton", "Success.TButton",
               "Info.TButton", "Warning.TButton"):
        style.map(_s, foreground=[("disabled", TEXT_MUTED)])
    for _s in ("TEntry", "TCombobox", "TSpinbox", "Treeview"):
        style.configure(_s, bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
    style.configure("TSpinbox", fieldbackground=PANEL_ALT, foreground=TEXT,
                     background=PANEL_ALT, arrowcolor=TEXT, insertcolor=TEXT)
    style.configure("Treeview.Heading", background=PANEL, foreground=TEXT, font=FONT_BOLD,
                     relief="flat", bordercolor=BORDER)
    style.map("Treeview.Heading", background=[("active", GHOST_HOVER)])
    style.map("TNotebook.Tab",
              background=[("selected", BG), ("active", GHOST_HOVER)],
              foreground=[("selected", TEXT), ("active", TEXT)])
    style.map("TCheckbutton", indicatorcolor=[("selected", ACCENT), ("!selected", PANEL_ALT)])
    style.map("TRadiobutton", indicatorcolor=[("selected", ACCENT), ("!selected", PANEL_ALT)])
    style.configure("TLabelframe", bordercolor=BORDER)

    return style


def sanitize_sheet_name(name: str, used: set) -> str:
    """Excel sheet names: <=31 chars, no []:*?/\\ characters, must be unique."""
    name = re.sub(r'[\[\]:\*\?/\\]', "_", name).strip() or "Sheet"
    name = name[:MAX_SHEET_NAME_LEN]
    base = name
    i = 1
    while name in used:
        suffix = f"_{i}"
        name = base[: MAX_SHEET_NAME_LEN - len(suffix)] + suffix
        i += 1
    used.add(name)
    return name


def _try_gamry_parser(filepath: str):
    """Use the dedicated 'gamry-parser' library (pip install gamry-parser) to
    properly parse a genuine Gamry EXPLAIN-format .DTA file."""
    if not _HAS_GAMRY_PARSER:
        return None
    try:
        gp = gamry_parser.GamryParser()
        gp.load(filename=filepath)
    except Exception:
        return None

    sheets = {}

    header = gp.get_header()
    if header:
        rows = []
        for key, value in header.items():
            if isinstance(value, dict):
                value = ", ".join(f"{k}={v}" for k, v in value.items())
            rows.append({"Field": key, "Value": value})
        sheets["Header"] = pd.DataFrame(rows)

    ocv = gp.get_ocv_curve()
    if ocv is not None and not ocv.empty:
        sheets["OCV_Curve"] = ocv.reset_index()

    curves = gp.get_curves()
    if curves:
        if len(curves) == 1:
            sheets["Curve"] = curves[0].reset_index()
        else:
            for i, df in enumerate(curves, start=1):
                sheets[f"Curve_{i}"] = df.reset_index()

    return sheets if sheets else None


def _try_read_stata(filepath: str):
    """Some tools save statistical data with a .dta extension (Stata format)."""
    try:
        df = pd.read_stata(filepath)
        if not df.empty:
            return {"Data": df}
    except Exception:
        pass
    return None


def _read_lines(filepath: str):
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            with open(filepath, "r", encoding=enc, errors="strict") as f:
                return f.read().splitlines()
        except Exception:
            continue
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def _try_read_gamry_tables(filepath: str):
    """Instrument-exported .DTA files (tab-delimited, TABLE-section format)."""
    lines = _read_lines(filepath)
    tables = {}
    i = 0
    n = len(lines)
    found_any = False

    while i < n:
        parts = lines[i].split("\t")
        if len(parts) >= 2 and parts[1].strip().upper() == "TABLE":
            found_any = True
            table_name = parts[0].strip() or f"TABLE_{len(tables) + 1}"
            i += 1
            if i >= n:
                break
            header = [h.strip() for h in lines[i].split("\t")]
            i += 1
            if i < n:
                probe = lines[i].split("\t")
                looks_numeric = _row_is_mostly_numeric(probe)
                if not looks_numeric:
                    i += 1

            rows = []
            while i < n and lines[i].strip() != "":
                row_parts = lines[i].split("\t")
                probe = row_parts[1].strip().upper() if len(row_parts) > 1 else ""
                if probe == "TABLE":
                    break
                rows.append(row_parts)
                i += 1

            if rows:
                width = len(header)
                normalized = [
                    (r + [""] * width)[:width] if len(r) < width else r[:width]
                    for r in rows
                ]
                df = pd.DataFrame(normalized, columns=header)
                if df.columns[0] == "" and df.iloc[:, 0].eq("").all():
                    df = df.iloc[:, 1:]
                df = df.apply(pd.to_numeric, errors="ignore")
                tables[table_name] = df
        else:
            i += 1

    return tables if found_any and tables else None


def _row_is_mostly_numeric(parts) -> bool:
    vals = [p for p in parts if p.strip() != ""]
    if not vals:
        return False
    numeric = 0
    for v in vals:
        try:
            float(v)
            numeric += 1
        except ValueError:
            pass
    return numeric >= max(1, len(vals) // 2)


def _try_generic_delimited(filepath: str):
    """Last-resort fallback: find the most plausible header row and read
    everything below it as a table."""
    lines = _read_lines(filepath)
    if not lines:
        return None

    delimiter = "\t" if any("\t" in ln for ln in lines[:20]) else ","

    counts = [len(ln.split(delimiter)) for ln in lines]
    header_idx = None
    for idx in range(len(lines) - 3):
        c = counts[idx]
        if c < 2:
            continue
        if counts[idx + 1] == c and counts[idx + 2] == c:
            header_idx = idx
            break
    if header_idx is None:
        return None

    header = [h.strip() or f"col_{j}" for j, h in enumerate(lines[header_idx].split(delimiter))]
    data_lines = [ln for ln in lines[header_idx + 1:] if ln.strip() != ""]
    rows = [ln.split(delimiter) for ln in data_lines]
    width = len(header)
    normalized = [
        (r + [""] * width)[:width] if len(r) < width else r[:width]
        for r in rows
    ]
    if not normalized:
        return None
    df = pd.DataFrame(normalized, columns=header)
    df = df.apply(pd.to_numeric, errors="ignore")
    return {"Data": df}


def convert_dta_to_dataframes(filepath: str):
    """Try, in order: gamry_parser, Stata .dta, hand-rolled Gamry TABLE
    parser, then generic delimited text."""
    result = _try_gamry_parser(filepath)
    if result:
        return result

    result = _try_read_stata(filepath)
    if result:
        return result

    result = _try_read_gamry_tables(filepath)
    if result:
        return result

    result = _try_generic_delimited(filepath)
    if result:
        return result

    hint = "" if _HAS_GAMRY_PARSER else (
        " (Note: the 'gamry-parser' library is not installed - run "
        "'pip install gamry-parser' for better support of real Gamry files.)"
    )
    raise ValueError("Could not recognize the file's structure (not a valid "
                      "Gamry EXPLAIN file, not Stata, and no consistent "
                      "delimited table was found)." + hint)


def write_dataframes_to_excel(dataframes: dict, output_path: str):
    used = set()
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for name, df in dataframes.items():
            sheet = sanitize_sheet_name(name, used)
            df.to_excel(writer, sheet_name=sheet, index=False)


def load_dataframes_from_cell_file(filepath: str) -> dict:
    """Load every sheet/table of a file that lives inside a cell folder,
    regardless of whether it's an Excel workbook or a raw .DTA file. Used
    by the Data Processing tab so it can show data no matter which wizard
    (Import to SQL or DTA -> SQL) originally populated the cell."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext in (".xlsx", ".xls"):
        try:
            return pd.read_excel(filepath, sheet_name=None)
        except Exception:
            return {}
    if ext == ".dta":
        try:
            return convert_dta_to_dataframes(filepath)
        except Exception:
            return {}
    return {}


def curve_sheets_of(dataframes: dict) -> dict:
    """Keep only the curve sheets of a {sheet_name: df} dict - never the
    'Header' sheet and never an empty sheet."""
    out = {}
    for name, df in (dataframes or {}).items():
        if df is None or df.empty:
            continue
        low = str(name).lower()
        if "header" in low or "curve" not in low:
            continue
        out[name] = df
    return out


def combine_curve_sheets(dataframes: dict):
    """Merge every curve sheet of a file column-wise into one DataFrame so the
    user never has to pick a sheet. Returns (df, label) or (None, "") when the
    file has no curve data. Duplicate column names across sheets get the sheet
    name appended so every column stays selectable."""
    sheets = curve_sheets_of(dataframes)
    if not sheets:
        return None, ""
    if len(sheets) == 1:
        name, df = next(iter(sheets.items()))
        return df.copy(), str(name)
    seen, parts = set(), []
    for name, df in sheets.items():
        d = df.copy()
        cols = []
        for c in d.columns:
            new = str(c)
            if new in seen:
                new = f"{c} ({name})"
            seen.add(new)
            cols.append(new)
        d.columns = cols
        parts.append(d.reset_index(drop=True))
    return pd.concat(parts, axis=1), " + ".join(str(n) for n in sheets)


_CURVE_FILE_CACHE = {}


def load_curve_data(filepath: str):
    """(combined curve DataFrame, label) for a file, or (None, "") when the
    file has no curve sheet. Cached per file + modification time so listing
    'curve files only' stays fast."""
    try:
        key = (filepath, os.path.getmtime(filepath))
    except OSError:
        return None, ""
    if key not in _CURVE_FILE_CACHE:
        try:
            _CURVE_FILE_CACHE[key] = combine_curve_sheets(load_dataframes_from_cell_file(filepath))
        except Exception:
            _CURVE_FILE_CACHE[key] = (None, "")
    return _CURVE_FILE_CACHE[key]


def sanitize_name(name: str) -> str:
    name = name.strip().upper()
    name = re.sub(r"[^A-Z0-9]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")
    if not name:
        name = "UNNAMED"
    if name[0].isdigit():
        name = f"T_{name}"
    return name


def sanitize_columns(columns) -> list:
    seen = {}
    clean = []
    for col in columns:
        base = sanitize_name(str(col))
        if base in seen:
            seen[base] += 1
            base = f"{base}_{seen[base]}"
        else:
            seen[base] = 0
        clean.append(base)
    return clean


MYSQL_MAX_IDENTIFIER_LEN = 64


def build_table_name(*parts) -> str:
    """Join sanitized parts into a MySQL-safe table name, truncating with a
    content hash if the joined name would exceed 64 characters."""
    clean_parts = [sanitize_name(p) for p in parts if p]
    full = "__".join(clean_parts)
    if len(full) <= MYSQL_MAX_IDENTIFIER_LEN:
        return full
    digest = hashlib.md5(full.encode("utf-8")).hexdigest()[:8]
    keep = MYSQL_MAX_IDENTIFIER_LEN - len(digest) - 1
    return f"{full[:keep].rstrip('_')}_{digest}"


NAMING_SEARCH_FIELDS = ("chemistry", "format", "dimension", "nominal_capacity",
                         "no_of_cycles", "bought_date", "parameter")


def norm_search_value(value):
    """Blank or the literal 'None' (any case) both mean 'not filtering on
    this field' - shared normalization used across the naming-convention
    search helpers."""
    v = (value or "").strip() if isinstance(value, str) else value
    if v is None:
        return None
    v = str(v).strip()
    if not v or v.lower() == "none":
        return None
    return v


def _regex_literal(value: str) -> str:
    """Escape a plain literal value for safe use inside a regex pattern -
    shared by the Python-side matcher and the generated MySQL REGEXP
    clauses, so both interpret the value identically."""
    return re.escape(str(value).strip())


def _mysql_regexp_literal(pattern: str) -> str:
    """Escape an already-built regex pattern for embedding inside a single
    -quoted MySQL string literal (MySQL string parsing treats backslash as
    its own escape character, so every backslash needs doubling; single
    quotes need doubling too)."""
    return pattern.replace("\\", "\\\\").replace("'", "''")


def bought_date_regex_fragment(day, month, year):
    """Build a DD_MM_YYYY regex fragment from up to three independently-
    optional parts (any of which may be None), e.g. ('11', None, '2026')
    -> '11_\\d{2}_2026'. Returns None if all three are None, meaning bought
    date should not be used as a filter at all."""
    if not (day or month or year):
        return None
    d = _regex_literal(day) if day else r"\d{2}"
    m = _regex_literal(month) if month else r"\d{2}"
    y = _regex_literal(year) if year else r"\d{4}"
    return f"{d}_{m}_{y}"


def naming_convention_regexp_clauses(criteria: dict):
    """Translate a {field: value_or_None} search dict (chemistry, format,
    dimension, nominal_capacity, no_of_cycles, bought_date) into a list of
    (field, regex_pattern) pairs to match against a table name, following
    the GROUP_CELL_TYPE_DIMENSION_NCT..._NOC..._BD..._FORMAT_CY_ID naming
    convention described above. Any field left as None is simply omitted -
    it is not applied as a filter, so a partial search never needs manual
    edits. `bought_date`, if present, is expected to already be a regex
    fragment (see bought_date_regex_fragment) rather than a plain literal,
    since it may contain wildcarded day/month/year parts."""
    clauses = []

    dimension = norm_search_value(criteria.get("dimension"))
    if dimension:
        clauses.append(("dimension", r"(^|_)(t_|d)?" + _regex_literal(dimension) + r"($|_)"))

    capacity = norm_search_value(criteria.get("nominal_capacity"))
    if capacity:
        clauses.append(("nominal_capacity", r"nct?_?" + _regex_literal(capacity).replace(r"\.", "[._]")
                         + r"([^0-9]|$)"))

    cycles = norm_search_value(criteria.get("no_of_cycles"))
    if cycles:
        clauses.append(("no_of_cycles", r"noc" + _regex_literal(cycles) + r"([^0-9]|$)"))

    bought_date = criteria.get("bought_date")
    if bought_date:
        clauses.append(("bought_date", r"bd_?" + bought_date))

    return clauses


def naming_convention_table_matches(table_name: str, criteria: dict) -> bool:
    """True if `table_name` satisfies every non-None field in `criteria`
    per naming_convention_regexp_clauses(). An empty/all-None criteria dict
    always returns True, so this is a safe no-op when nothing needs to be
    parsed from the name."""
    return all(re.search(pattern, table_name or "", re.IGNORECASE)
               for _label, pattern in naming_convention_regexp_clauses(criteria))


def generate_workbench_search_sql(criteria: dict) -> str:
    """Build a standalone MySQL script - safe to paste directly into MySQL
    Workbench and run as-is - that searches every schema/table on the
    connected server for datasets matching `criteria` (chemistry, format,
    dimension, nominal_capacity, no_of_cycles, bought_date, parameter).
    Any field left as None is skipped rather than requiring the query to
    be hand-edited. Matching is based purely on the table-naming
    convention documented above, so it also works for databases/tables
    that were never imported through this app."""
    clauses = naming_convention_regexp_clauses(criteria)
    name_conditions = "".join(
        f"  AND t.TABLE_NAME REGEXP '{_mysql_regexp_literal(pattern)}'  -- {label}\n"
        for label, pattern in clauses
    ).rstrip("\n")

    parameter = norm_search_value(criteria.get("parameter"))
    summary = ", ".join(f"{k}={criteria.get(k) or 'None'}" for k in NAMING_SEARCH_FIELDS)

    skipped_note = []
    if norm_search_value(criteria.get("chemistry")):
        skipped_note.append("chemistry")
    if norm_search_value(criteria.get("format")):
        skipped_note.append("format")

    lines = [
        "-- ============================================================",
        "-- Auto-generated dataset search - Data Tools Suite",
        f"-- {summary}",
        "-- Any field shown as None above was left blank and is skipped -",
        "-- it is NOT applied as a filter, so nothing needs to be edited",
        "-- by hand before running this in MySQL Workbench.",
    ]
    if skipped_note:
        fields = " and ".join(skipped_note)
        lines += [
            f"-- NOTE: {fields} {'is' if len(skipped_note) == 1 else 'are'} NOT applied below.",
            "-- Chemistry/format only exist in this app's local group_meta.json",
            "-- sidecar files, never in the table name itself, so no SQL query",
            "-- run against the server alone can filter on them. Cross-check",
            "-- results against the app's Search tab (or group_meta.json) for",
            f"-- the {fields} you asked for.",
        ]
    lines += [
        "-- ============================================================",
        "",
        "-- STEP 1: find every matching database (schema) + table on this server",
        "SELECT DISTINCT",
        "    t.TABLE_SCHEMA AS db_name,",
        "    t.TABLE_NAME   AS table_name",
        "FROM INFORMATION_SCHEMA.TABLES t",
    ]
    if parameter:
        lines.append("JOIN INFORMATION_SCHEMA.COLUMNS c")
        lines.append("    ON c.TABLE_SCHEMA = t.TABLE_SCHEMA AND c.TABLE_NAME = t.TABLE_NAME")
    lines.append("WHERE t.TABLE_SCHEMA NOT IN ('information_schema', 'mysql', 'performance_schema', 'sys')")
    if name_conditions:
        lines.append(name_conditions)
    param_pattern = None
    if parameter:
        _plist = [p.strip() for p in parameter.split(",") if p.strip()]
        param_pattern = _mysql_regexp_literal("|".join(_regex_literal(p) for p in _plist))
        lines.append(f"  AND c.COLUMN_NAME REGEXP '{param_pattern}'  -- parameter")
    lines.append("ORDER BY t.TABLE_SCHEMA, t.TABLE_NAME;")
    lines.append("")

    if parameter:
        lines += [
            "-- STEP 2: pull the matching column from every table found above,",
            "-- in one combined result set (dynamic SQL - MySQL cannot SELECT",
            "-- across a dynamic list of tables in a single static query).",
            "SET SESSION group_concat_max_len = 1000000;",
            "",
            "SET @dts_search_sql = (",
            "    SELECT GROUP_CONCAT(",
            "        CONCAT(",
            "            'SELECT ''', t.TABLE_SCHEMA, '.', t.TABLE_NAME, ''' AS source_table, ',",
            "            '`', c.COLUMN_NAME, '` AS matched_value FROM `',",
            "            t.TABLE_SCHEMA, '`.`', t.TABLE_NAME, '`'",
            "        )",
            "        SEPARATOR ' UNION ALL '",
            "    )",
            "    FROM INFORMATION_SCHEMA.TABLES t",
            "    JOIN INFORMATION_SCHEMA.COLUMNS c",
            "        ON c.TABLE_SCHEMA = t.TABLE_SCHEMA AND c.TABLE_NAME = t.TABLE_NAME",
            "    WHERE t.TABLE_SCHEMA NOT IN ('information_schema', 'mysql', 'performance_schema', 'sys')",
        ]
        if name_conditions:
            lines.append(name_conditions)
        lines.append(f"    AND c.COLUMN_NAME REGEXP '{param_pattern}'  -- parameter")
        lines += [
            ");",
            "",
            "-- If nothing matched, GROUP_CONCAT above returns NULL, and PREPARE",
            "-- would fail with 'Error near NULL'. Fall back to a harmless SELECT",
            "-- instead so the script always runs cleanly either way.",
            "SET @dts_search_sql = IFNULL(@dts_search_sql,",
            "    'SELECT ''No matching tables found for the given filters'' AS message');",
            "",
            "PREPARE dts_stmt FROM @dts_search_sql;",
            "EXECUTE dts_stmt;",
            "DEALLOCATE PREPARE dts_stmt;",
        ]
    else:
        lines += [
            "-- STEP 2: no Parameter was given, so instead of just listing the",
            "-- matching tables above, this pulls the FULL row data (every",
            "-- column) out of each one - one result set per table. When you",
            "-- run/execute this whole script in MySQL Workbench, each table's",
            "-- data shows up as its own tab in the Result Grid list at the",
            "-- bottom (Result 1, Result 2, ...) - that's where you'll see the",
            "-- actual file contents, not just names.",
            "DROP PROCEDURE IF EXISTS dts_show_matching_data;",
            "",
            "DELIMITER $$",
            "CREATE PROCEDURE dts_show_matching_data()",
            "BEGIN",
            "    DECLARE done INT DEFAULT FALSE;",
            "    DECLARE v_schema VARCHAR(64);",
            "    DECLARE v_table VARCHAR(64);",
            "    DECLARE cur CURSOR FOR",
            "        SELECT DISTINCT t.TABLE_SCHEMA, t.TABLE_NAME",
            "        FROM INFORMATION_SCHEMA.TABLES t",
            "        WHERE t.TABLE_SCHEMA NOT IN ('information_schema', 'mysql', 'performance_schema', 'sys')",
        ]
        if name_conditions:
            lines.append("        " + name_conditions.strip())
        lines += [
            "        ORDER BY t.TABLE_SCHEMA, t.TABLE_NAME;",
            "    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;",
            "",
            "    OPEN cur;",
            "    read_loop: LOOP",
            "        FETCH cur INTO v_schema, v_table;",
            "        IF done THEN",
            "            LEAVE read_loop;",
            "        END IF;",
            "        SET @dts_stmt_sql = CONCAT(",
            "            'SELECT ''', v_schema, '.', v_table, ''' AS source_table, t2.* FROM `',",
            "            v_schema, '`.`', v_table, '` t2'",
            "        );",
            "        PREPARE dts_stmt FROM @dts_stmt_sql;",
            "        EXECUTE dts_stmt;",
            "        DEALLOCATE PREPARE dts_stmt;",
            "    END LOOP;",
            "    CLOSE cur;",
            "END$$",
            "DELIMITER ;",
            "",
            "CALL dts_show_matching_data();",
            "DROP PROCEDURE dts_show_matching_data;",
        ]

    return "\n".join(lines)


def import_excel_file(engine, filepath: str, log_fn, table_prefix: str = "",
                       replace_existing: bool = True):
    """Import every sheet of one Excel file into its own table."""
    file_stub = sanitize_name(os.path.splitext(os.path.basename(filepath))[0])
    try:
        sheets = pd.read_excel(filepath, sheet_name=None, engine="openpyxl")
    except Exception as exc:
        log_fn(f"[ERROR] Could not read {os.path.basename(filepath)}: {exc}")
        return 0

    tables_written = 0
    for sheet_name, df in sheets.items():
        if df.empty:
            log_fn(f"[SKIP] Empty sheet '{sheet_name}' in {os.path.basename(filepath)}")
            continue
        if "header" in str(sheet_name).lower():
            log_fn(f"[SKIP] Header sheet '{sheet_name}' in {os.path.basename(filepath)}")
            continue

        df.columns = sanitize_columns(df.columns)
        sheet_part = sanitize_name(sheet_name) if len(sheets) > 1 else None
        table_name = build_table_name(table_prefix, file_stub, sheet_part)
        if_exists = "replace" if replace_existing else "append"

        try:
            df.to_sql(table_name, engine, if_exists=if_exists, index=False,
                      chunksize=1000, method="multi")
            log_fn(f"[OK] {os.path.basename(filepath)} -> '{table_name}' "
                   f"({len(df)} rows, {len(df.columns)} cols)")
            tables_written += 1
        except Exception as exc:
            log_fn(f"[ERROR] Failed writing table '{table_name}': {exc}")

    return tables_written


def import_dta_file(engine, filepath: str, log_fn, replace_existing: bool = True) -> int:
    """Parse a raw .DTA file directly and write each resulting table into
    MySQL, without needing an intermediate .xlsx file. The Excel-based
    counterpart is import_excel_file(); this mirrors it but reads the
    battery instrument file itself via convert_dta_to_dataframes()."""
    file_stub = sanitize_name(os.path.splitext(os.path.basename(filepath))[0])
    try:
        dataframes = convert_dta_to_dataframes(filepath)
    except Exception as exc:
        log_fn(f"[ERROR] Could not parse {os.path.basename(filepath)}: {exc}")
        return 0

    tables_written = 0
    for table_name, df in dataframes.items():
        if df.empty:
            log_fn(f"[SKIP] Empty table '{table_name}' in {os.path.basename(filepath)}")
            continue
        if "header" in str(table_name).lower():
            log_fn(f"[SKIP] Header table '{table_name}' in {os.path.basename(filepath)}")
            continue

        df.columns = sanitize_columns(df.columns)
        sheet_part = sanitize_name(table_name) if len(dataframes) > 1 else None
        sql_table_name = build_table_name(file_stub, sheet_part)
        if_exists = "replace" if replace_existing else "append"

        try:
            df.to_sql(sql_table_name, engine, if_exists=if_exists, index=False,
                      chunksize=1000, method="multi")
            log_fn(f"[OK] {os.path.basename(filepath)} -> '{sql_table_name}' "
                   f"({len(df)} rows, {len(df.columns)} cols)")
            tables_written += 1
        except Exception as exc:
            log_fn(f"[ERROR] Failed writing table '{sql_table_name}': {exc}")

    return tables_written


def drop_tables_with_prefix(engine, prefix: str, log_fn=None) -> int:
    """Drop every table whose name starts with the given prefix."""
    if engine is None or not prefix:
        return 0
    dropped = 0
    try:
        with engine.connect() as c:
            result = c.execute(text("SHOW TABLES"))
            all_tables = [row[0] for row in result]
            matches = [t for t in all_tables if t.upper().startswith(prefix.upper())]
            for t in matches:
                c.execute(text(f"DROP TABLE IF EXISTS `{t}`"))
                dropped += 1
            c.commit()
    except Exception as exc:
        if log_fn:
            log_fn(f"[ERROR] Could not drop tables for prefix '{prefix}': {exc}")
    return dropped


def fs_safe_name(name: str) -> str:
    name = (name or "").strip()
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name)
    return name or "unnamed"


def db_dir(db_name: str) -> str:
    return os.path.join(CELL_DATA_ROOT, fs_safe_name(db_name))


def tables_dir(db_name: str) -> str:
    """Database -> Tables: every cell folder lives inside here."""
    return os.path.join(db_dir(db_name), "Tables")


def cell_dir(db_name: str, cell_name: str) -> str:
    return os.path.join(tables_dir(db_name), fs_safe_name(cell_name))


def list_cells(db_name: str) -> list:
    d = tables_dir(db_name)
    if not os.path.isdir(d):
        return []
    return sorted(c for c in os.listdir(d) if os.path.isdir(os.path.join(d, c)))


def list_cell_files(db_name: str, cell_name: str, extensions=(".xlsx", ".xls")) -> list:
    d = cell_dir(db_name, cell_name)
    if not os.path.isdir(d):
        return []
    exts = tuple(e.lower() for e in extensions)
    return sorted(f for f in os.listdir(d) if f.lower().endswith(exts))


def create_cell(db_name: str, cell_name: str):
    os.makedirs(cell_dir(db_name, cell_name), exist_ok=True)


def delete_cell(db_name: str, cell_name: str):
    shutil.rmtree(cell_dir(db_name, cell_name), ignore_errors=True)


def delete_cell_file(db_name: str, cell_name: str, filename: str):
    try:
        os.remove(os.path.join(cell_dir(db_name, cell_name), filename))
    except OSError:
        pass


def delete_db_folder(db_name: str):
    shutil.rmtree(db_dir(db_name), ignore_errors=True)


def save_group_meta(db_name: str, meta: dict):
    """Chemistry / Format / Dimension / Nominal Capacity are fixed once for
    the whole group and stored alongside its local folder."""
    os.makedirs(db_dir(db_name), exist_ok=True)
    path = os.path.join(db_dir(db_name), GROUP_META_FILENAME)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def load_group_meta(db_name: str) -> dict:
    path = os.path.join(db_dir(db_name), GROUP_META_FILENAME)
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def group_has_meta(db_name: str) -> bool:
    return bool(load_group_meta(db_name))


def save_cell_meta(db_name: str, cell_name: str, meta: dict):
    """Bought Date / Number of Cycles are fixed once per cell."""
    os.makedirs(cell_dir(db_name, cell_name), exist_ok=True)
    path = os.path.join(cell_dir(db_name, cell_name), CELL_META_FILENAME)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def load_cell_meta(db_name: str, cell_name: str) -> dict:
    path = os.path.join(cell_dir(db_name, cell_name), CELL_META_FILENAME)
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def cell_has_meta(db_name: str, cell_name: str) -> bool:
    return bool(load_cell_meta(db_name, cell_name))


def group_db_name(group_num) -> str:
    return f"G{int(group_num):02d}"


def list_groups_from_db(engine) -> list:
    """List every group (database) that exists on the server, sorted by
    group number."""
    with engine.connect() as c:
        result = c.execute(text("SHOW DATABASES"))
        dbs = [row[0] for row in result if row[0] not in SYSTEM_DBS]
    groups = [d for d in dbs if re.fullmatch(r"G\d+", d, re.IGNORECASE)]
    return sorted(groups, key=lambda d: int(d[1:]))


def next_group_number(existing_groups) -> int:
    nums = [int(g[1:]) for g in existing_groups if re.fullmatch(r"G\d+", g, re.IGNORECASE)]
    return (max(nums) + 1) if nums else 0


def cell_folder_name_from_num(cell_num) -> str:
    return f"C{int(cell_num):02d}"


def parse_cell_number(cell_folder: str):
    m = re.fullmatch(r"C(\d+)", (cell_folder or "").strip(), re.IGNORECASE)
    return int(m.group(1)) if m else None


def next_cell_number(existing_cells) -> int:
    nums = [n for n in (parse_cell_number(c) for c in existing_cells) if n is not None]
    return (max(nums) + 1) if nums else 0


def _sanitize_bought_date(bought_date: str) -> str:
    """Normalize a bought-date string to DD.MM.YYYY for use in filenames.
    Falls back to a sanitized version of whatever was given if it doesn't
    parse cleanly."""
    bought_date = (bought_date or "").strip()
    if not bought_date:
        return "UNKNOWN"
    m = re.fullmatch(r"(\d{1,2})[.\-/](\d{1,2})[.\-/](\d{4})", bought_date)
    if m:
        d, mo, y = m.groups()
        return f"{int(d):02d}.{int(mo):02d}.{y}"
    m = re.fullmatch(r"(\d{4})[.\-/](\d{1,2})[.\-/](\d{1,2})", bought_date)
    if m:
        y, mo, d = m.groups()
        return f"{int(d):02d}.{int(mo):02d}.{y}"
    return sanitize_name(bought_date)


def _sanitize_capacity(nominal_capacity) -> str:
    """Format nominal capacity for use in filenames, e.g. 3.5 -> '3.5'."""
    if nominal_capacity in (None, ""):
        return "UNKNOWN"
    try:
        val = float(nominal_capacity)
        s = f"{val:g}"
        return sanitize_name(s)
    except (TypeError, ValueError):
        return sanitize_name(str(nominal_capacity))


def _tag_value(value) -> str:
    """Lower-case, no underscores (they separate the tags) and - unlike
    sanitize_name() - no stray 'T_' in front of a number."""
    s = "" if value is None else str(value).strip().lower()
    s = re.sub(r"[^a-z0-9.]+", "-", s).strip("-.")
    return s or "unknown"


def build_metadata_filename(group_num, cell_num, dimension, nominal_capacity, cycles,
                             bought_date, original_path, soc=None) -> str:
    """G<group>_C<cell>_D<dimension>_NC<capacity>_NOC<cycles>_BD<date>[_SOC<soc>]_<original>,
    e.g. 'G1_C1_D786_NC783_NOC300_BD01.07.2002_SOC50_mydata.xlsx'. dimension and
    nominal_capacity come from the group's fixed characteristics; cycles and
    bought_date from the cell's characteristics. Chemistry and format are
    intentionally left out of the filename."""
    base = os.path.basename(original_path)
    dim_str = _tag_value(dimension)
    try:
        nc_str = _tag_value(f"{float(nominal_capacity):g}")
    except (TypeError, ValueError):
        nc_str = _tag_value(nominal_capacity)
    try:
        noc_str = str(int(float(cycles)))
    except (TypeError, ValueError):
        noc_str = _tag_value(cycles)
    bd = _sanitize_bought_date(bought_date)
    bd_str = bd.lower() if bd.upper() == "UNKNOWN" else re.sub(r"^T_", "", bd)
    prefix = (f"G{int(group_num)}_C{int(cell_num)}_D{dim_str}_NC{nc_str}_NOC{noc_str}_BD{bd_str}")
    if soc not in (None, ""):
        prefix += f"_SOC{_tag_value(soc)}"
    return f"{prefix}_{base}"


def find_similar_file(db_name: str, cell_name: str, original_path: str, extensions):
    """Return the name of an existing file in this cell that appears to be
    the same source file (same original filename once any metadata prefix
    is stripped off), or None if nothing matches."""
    target = os.path.basename(original_path).lower()
    for existing in list_cell_files(db_name, cell_name, extensions=extensions):
        low = existing.lower()
        if low == target or low.endswith("_" + target):
            return existing
    return None


def file_modified_ts(path):
    """File's date (as shown in the file's Properties) as a timestamp, or None."""
    try:
        return os.path.getmtime(path)
    except OSError:
        return None


def file_modified_text(path):
    """File date as dd.mm.yyyy hh:mm (or '-'); shown to the user as 'Date Created'."""
    ts = file_modified_ts(path)
    if ts is None:
        return "-"
    return datetime.datetime.fromtimestamp(ts).strftime("%d.%m.%Y %H:%M")


def ask_state_of_charge(parent, filename, allow_apply_all=False):
    """Modal popup asking for the State of Charge (0-100 %) of the given
    file. Returns (soc_string, apply_to_all) or (None, False) if cancelled."""
    result = {"soc": None, "all": False}

    win = tk.Toplevel(parent)
    win.title("State of Charge")
    win.configure(bg=PANEL)
    win.resizable(False, False)
    win.transient(parent.winfo_toplevel())

    body = ttk.Frame(win, style="Panel.TFrame", padding=18)
    body.pack(fill="both", expand=True)
    ttk.Label(body, text="What is the State of Charge (SOC)?", style="Panel.TLabel",
              font=FONT_BOLD).pack(anchor="w")
    ttk.Label(body, text=os.path.basename(filename), style="Muted.TLabel",
              wraplength=360, justify="left").pack(anchor="w", pady=(4, 12))

    row = ttk.Frame(body, style="Panel.TFrame")
    row.pack(anchor="w")
    soc_var = tk.StringVar(value="20")
    entry = ttk.Entry(row, textvariable=soc_var, width=8)
    entry.pack(side="left")
    ttk.Label(row, text=" %   (0 \u2013 100)", style="Panel.TLabel").pack(side="left")

    all_var = tk.BooleanVar(value=False)
    if allow_apply_all:
        ttk.Checkbutton(body, text="Use this SOC for all remaining files",
                        variable=all_var).pack(anchor="w", pady=(10, 0))

    err = ttk.Label(body, text="", style="Panel.TLabel", foreground=DANGER)
    err.pack(anchor="w", pady=(8, 0))

    def ok(event=None):
        raw = soc_var.get().strip().replace("%", "").replace(",", ".")
        try:
            val = float(raw)
            if not 0 <= val <= 100:
                raise ValueError
        except ValueError:
            err.config(text="Enter a number between 0 and 100.")
            return
        result["soc"] = str(int(val)) if val == int(val) else f"{val:g}"
        result["all"] = all_var.get()
        win.destroy()

    btns = ttk.Frame(body, style="Panel.TFrame")
    btns.pack(fill="x", pady=(12, 0))
    ttk.Button(btns, text="OK", style="Accent.TButton", command=ok).pack(side="right")

    entry.bind("<Return>", ok)
    win.bind("<Escape>", lambda e: win.destroy())
    win.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width() - win.winfo_width()) // 2
    py = parent.winfo_rooty() + (parent.winfo_height() - win.winfo_height()) // 3
    win.geometry(f"+{max(0, px)}+{max(0, py)}")
    win.grab_set()
    entry.focus_set()
    entry.select_range(0, tk.END)
    win.wait_window()
    return result["soc"], result["all"]


_SOC_IN_NAME_RE = re.compile(r"SOC[_\-\s]*(\d+(?:\.\d+)?)", re.IGNORECASE)
KIND_IMPEDANCE = "Impedance"
KIND_TIME = "Time domain"


def detect_soc_from_filename(path):
    """SOC (0-100) found in a file name such as EISGALV_AFTER_300_0_SOC_20 -> '20',
    or '' when the name carries no (valid) SOC."""
    stem = os.path.splitext(os.path.basename(str(path)))[0]
    m = _SOC_IN_NAME_RE.search(stem)
    if not m:
        return ""
    try:
        val = float(m.group(1))
    except ValueError:
        return ""
    if not 0 <= val <= 100:
        return ""
    return str(int(val)) if val == int(val) else f"{val:g}"


def detect_file_kind(path):
    """Impedance files carry a SOC (or EIS) in their name; everything else
    (e.g. PWRCHARGE_CYC_#6) is treated as a time-domain file."""
    stem = os.path.splitext(os.path.basename(str(path)))[0]
    if _SOC_IN_NAME_RE.search(stem) or re.search(r"EIS|IMPEDANCE", stem, re.IGNORECASE):
        return KIND_IMPEDANCE
    return KIND_TIME


def ask_soc_for_files(parent, files, info=None):
    """One friendly dialog for the State of Charge of EVERY file being imported.
    Shows the group / cell details with headings, one SOC box per file and a
    'Use same SOC for everyone' button.  The SOC box is pre-filled from the file
    name (e.g. ..._SOC_20) and can be edited. Time-domain files (no SOC in their
    name, e.g. PWRCHARGE_CYC_#6) get no SOC.  Returns {filepath: soc_str or None}
    or None if cancelled."""
    info = info or {}
    result = {"socs": None}
    win = tk.Toplevel(parent)
    win.title("State of Charge (SOC)")
    win.configure(bg=PANEL)
    win.transient(parent.winfo_toplevel())
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    w = min(1120, sw - 60)
    h = max(600, min(sh - 100, 420 + 36 * len(files)))
    win.geometry(f"{w}x{h}+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 4)}")
    win.minsize(900, 560)

    body = tk.Frame(win, bg=PANEL, padx=18, pady=14)
    body.pack(fill="both", expand=True)
    tk.Label(body, text=f"\U0001F50B  Import details for {len(files)} file(s)", bg=PANEL, fg=TEXT,
             font=FONT_BOLD).pack(anchor="w")
    tk.Label(body, text="Impedance files: SOC is read from the file name \u2013 change it if needed. Time-domain files have no SOC.",
             bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL).pack(anchor="w", pady=(2, 10))

    if info:
        card = tk.Frame(body, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="x", pady=(0, 10))
        _per_row = 4
        for c_ in range(_per_row):
            card.grid_columnconfigure(c_, weight=1, uniform="infocol")
        for i, (head, val) in enumerate(info.items()):
            r_, c_ = divmod(i, _per_row)
            tk.Label(card, text=head, bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL, anchor="w").grid(
                row=r_ * 2, column=c_, sticky="w", padx=12, pady=(8 if r_ == 0 else 2, 0))
            tk.Label(card, text=str(val) if str(val) != "" else "-", bg=PANEL_ALT, fg=TEXT,
                     font=FONT_BOLD, anchor="w", justify="left", wraplength=230).grid(
                row=r_ * 2 + 1, column=c_, sticky="w", padx=12, pady=(0, 8))

    def parse_soc(raw):
        raw = str(raw).strip().replace("%", "").replace(",", ".")
        try:
            val = float(raw)
        except ValueError:
            return None
        if not 0 <= val <= 100:
            return None
        return str(int(val)) if val == int(val) else f"{val:g}"

    all_bar = tk.Frame(body, bg=PANEL)
    if any(detect_file_kind(f) == KIND_IMPEDANCE for f in files):
        all_bar.pack(fill="x", pady=(0, 8))
    tk.Label(all_bar, text="Same SOC for everyone:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
    all_var = tk.StringVar(value="20")
    all_entry = ttk.Entry(all_bar, textvariable=all_var, width=7)
    all_entry.pack(side="left", padx=(8, 2))
    tk.Label(all_bar, text="%", bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=(0, 10))
    err = tk.Label(body, text="", bg=PANEL, fg=DANGER, font=FONT_SMALL, anchor="w")

    btns = tk.Frame(body, bg=PANEL)
    btns.pack(side="bottom", fill="x", pady=(10, 0))

    table = tk.Frame(body, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
    table.pack(fill="both", expand=True)
    cv = tk.Canvas(table, bg=PANEL_ALT, highlightthickness=0)
    vsb = ttk.Scrollbar(table, orient="vertical", command=cv.yview)
    inner = tk.Frame(cv, bg=PANEL_ALT)
    inner.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
    wid = cv.create_window((0, 0), window=inner, anchor="nw")
    cv.bind("<Configure>", lambda e: cv.itemconfig(wid, width=e.width))
    cv.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    cv.pack(side="left", fill="both", expand=True)
    register_wheel_canvas(cv)
    inner.grid_columnconfigure(1, weight=1)
    has_impedance = any(detect_file_kind(f) == KIND_IMPEDANCE for f in files)
    heads = ("#", "File", "Type", "Size", "Date Created", "Kind") + (("SOC (%)",) if has_impedance else ())
    for ci, head in enumerate(heads):
        tk.Label(inner, text=head, bg=PANEL, fg=ACCENT, font=FONT_BOLD, anchor="w").grid(
            row=0, column=ci, sticky="ew", padx=(10, 6), pady=(0, 4), ipady=4)
    vars_, entries, kinds, entry_of = {}, [], {}, {}
    for r, fp in enumerate(files, 1):
        bg = PANEL_ALT if r % 2 else PANEL
        try:
            size = os.path.getsize(fp)
            size_txt = f"{size / 1024:,.0f} KB" if size < 1024 * 1024 else f"{size / 1024 / 1024:,.1f} MB"
        except OSError:
            size_txt = "-"
        ext = os.path.splitext(fp)[1].lstrip(".").upper() or "-"
        for ci, txt in enumerate((str(r), os.path.basename(fp), ext, size_txt,
                                  file_modified_text(fp))):
            tk.Label(inner, text=txt, bg=bg, fg=TEXT, font=FONT, anchor="w").grid(
                row=r, column=ci, sticky="ew", padx=(10, 6), pady=1, ipady=3)
        kind = detect_file_kind(fp)
        kinds[fp] = tk.StringVar(value=kind)
        tk.Label(inner, text=kind, bg=bg, fg=TEXT, font=FONT, anchor="w").grid(
            row=r, column=5, sticky="ew", padx=(10, 6), pady=1, ipady=3)
        if kind == KIND_IMPEDANCE:
            v = tk.StringVar(value=detect_soc_from_filename(fp))
            e = ttk.Entry(inner, textvariable=v, width=8)
            e.grid(row=r, column=6, padx=(10, 10), pady=1)
            vars_[fp] = v
            entries.append(e)
            entry_of[fp] = e
        else:
            tk.Label(inner, text="\u2014  no SOC", bg=bg, fg=TEXT_MUTED, font=FONT_SMALL,
                     anchor="w").grid(row=r, column=6, sticky="ew", padx=(10, 10), pady=1, ipady=3)

    def apply_all(_e=None):
        val = parse_soc(all_var.get())
        if val is None:
            err.config(text="Enter a number between 0 and 100 for the shared SOC.")
            return
        err.config(text="")
        for v in vars_.values():
            v.set(val)

    ttk.Button(all_bar, text="Use same SOC for everyone", style="Accent.TButton",
               command=apply_all).pack(side="left")
    all_entry.bind("<Return>", apply_all)
    err.pack(fill="x", pady=(6, 0))

    def ok(_e=None):
        out = {}
        for n, fp in enumerate(files):
            if fp not in vars_:
                out[fp] = None
                continue
            val = parse_soc(vars_[fp].get())
            if val is None:
                err.config(text=f"File {n + 1} ({os.path.basename(fp)}): enter a number between 0 and 100.")
                entry_of[fp].focus_set()
                return
            out[fp] = val
        result["socs"] = out
        win.destroy()

    ttk.Button(btns, text="Continue \u25B6", style="Accent.TButton", command=ok).pack(side="right")
    ttk.Button(btns, text="Cancel", style="Ghost.TButton", command=win.destroy).pack(side="right", padx=(0, 8))

    for n, e in enumerate(entries):
        e.bind("<Return>", (lambda ev, n=n: ok() if n + 1 >= len(entries) else entries[n + 1].focus_set()))
    win.bind("<Escape>", lambda e: win.destroy())
    win.grab_set()
    (entries[0] if entries else all_entry).focus_set()
    if entries:
        entries[0].select_range(0, tk.END)
    win.wait_window()
    return result["socs"]


class DatePicker(tk.Frame):
    """A small, dependency-free interactive date picker made of three
    comboboxes (day / month / year)."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=PANEL, **kwargs)

        today = datetime.date.today()
        self.day_var = tk.StringVar(value=f"{today.day:02d}")
        self.month_var = tk.StringVar(value=f"{today.month:02d}")
        self.year_var = tk.StringVar(value=str(today.year))

        days = [f"{d:02d}" for d in range(1, 32)]
        months = [f"{m:02d}" for m in range(1, 13)]
        years = [str(y) for y in range(today.year - 20, today.year + 1)]

        ttk.Combobox(self, textvariable=self.day_var, values=days, width=4,
                     state="readonly").pack(side="left")
        ttk.Label(self, text="/", style="Panel.TLabel").pack(side="left", padx=2)
        ttk.Combobox(self, textvariable=self.month_var, values=months, width=4,
                     state="readonly").pack(side="left")
        ttk.Label(self, text="/", style="Panel.TLabel").pack(side="left", padx=2)
        ttk.Combobox(self, textvariable=self.year_var, values=years, width=6,
                     state="readonly").pack(side="left")

    def get_date_str(self) -> str:
        """Returns an ISO-8601 'YYYY-MM-DD' string, ready for a MySQL DATE column."""
        return f"{self.year_var.get()}-{self.month_var.get()}-{self.day_var.get()}"

    def set_date_str(self, date_str: str):
        try:
            y, m, d = date_str.split("-")
            self.year_var.set(y)
            self.month_var.set(m)
            self.day_var.set(d)
        except Exception:
            pass


def ask_group_characteristics(parent, group_label: str, defaults: dict = None):
    """Modal dialog asking for Chemistry / Format / Dimension / Nominal
    Capacity. These apply to the WHOLE group and every cell inside it.
    Returns a dict or None if cancelled."""
    defaults = defaults or {}
    dialog = tk.Toplevel(parent)
    dialog.title(f"Characteristics for {group_label}")
    dialog.configure(bg=PANEL)
    dialog.geometry("380x460")
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()

    result = {"value": None}

    ttk.Label(dialog, text=f"New group: {group_label}", style="Panel.TLabel",
              font=FONT_BOLD).pack(pady=(20, 4), padx=20, anchor="w")
    ttk.Label(dialog, text="These characteristics apply to the ENTIRE group and\n"
                           "every cell created inside it \u2014 they cannot vary cell to cell.",
              style="Muted.TLabel", wraplength=330, justify="left").pack(padx=20, anchor="w", pady=(0, 12))

    chem_var = tk.StringVar(value=defaults.get("chemistry", "NMC"))
    format_var = tk.StringVar(value=defaults.get("format", "Cylindrical"))
    dimension_var = tk.StringVar(value=defaults.get("dimension", ""))
    capacity_var = tk.StringVar(value=str(defaults.get("nominal_capacity", "")))

    def labeled_combo(label, var, values):
        box = tk.Frame(dialog, bg=PANEL)
        box.pack(fill="x", padx=20, pady=(0, 10))
        ttk.Label(box, text=label, style="Muted.TLabel").pack(anchor="w")
        ttk.Combobox(box, textvariable=var, values=values, state="readonly",
                     width=30).pack(anchor="w", pady=(2, 0))

    def labeled_entry(label, var):
        box = tk.Frame(dialog, bg=PANEL)
        box.pack(fill="x", padx=20, pady=(0, 10))
        ttk.Label(box, text=label, style="Muted.TLabel").pack(anchor="w")
        ttk.Entry(box, textvariable=var, width=32).pack(anchor="w", pady=(2, 0))

    labeled_combo("Chemistry", chem_var, ["NMC", "LFP", "NA"])
    labeled_combo("Format", format_var, ["Cylindrical", "Pouch", "Prismatic"])
    labeled_entry("Dimension / size (e.g. 18650)", dimension_var)
    labeled_entry("Nominal Capacity (Ah)", capacity_var)

    error_label = ttk.Label(dialog, text="", style="Panel.TLabel", foreground=DANGER)
    error_label.pack(padx=20, anchor="w")

    def submit():
        dimension = dimension_var.get().strip()
        capacity_str = capacity_var.get().strip()
        if not dimension:
            error_label.config(text="Dimension / size is required.")
            return
        if not capacity_str:
            error_label.config(text="Nominal capacity is required.")
            return
        try:
            capacity_val = float(capacity_str)
        except ValueError:
            error_label.config(text="Nominal capacity must be a number (e.g. 3.5).")
            return
        result["value"] = {
            "chemistry": chem_var.get().strip(),
            "format": format_var.get().strip(),
            "dimension": dimension,
            "nominal_capacity": capacity_val,
        }
        dialog.destroy()

    def cancel():
        dialog.destroy()

    btns = tk.Frame(dialog, bg=PANEL)
    btns.pack(pady=(10, 10))
    ttk.Button(btns, text="Cancel", style="Ghost.TButton", command=cancel).pack(side="left", padx=6)
    ttk.Button(btns, text="Create group", style="Accent.TButton", command=submit).pack(side="left", padx=6)

    dialog.wait_window()
    return result["value"]


def ask_cell_characteristics(parent, cell_label: str, defaults: dict = None):
    """Modal dialog asking for Bought Date / Number of Cycles. These apply
    only to this ONE cell. Returns a dict or None if cancelled."""
    defaults = defaults or {}
    dialog = tk.Toplevel(parent)
    dialog.title(f"Characteristics for {cell_label}")
    dialog.configure(bg=PANEL)
    dialog.geometry("360x360")
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()

    result = {"value": None}

    ttk.Label(dialog, text=f"New cell: {cell_label}", style="Panel.TLabel",
              font=FONT_BOLD).pack(pady=(20, 4), padx=20, anchor="w")
    ttk.Label(dialog, text="These apply only to this cell.",
              style="Muted.TLabel").pack(padx=20, anchor="w", pady=(0, 12))

    date_box = tk.Frame(dialog, bg=PANEL)
    date_box.pack(fill="x", padx=20, pady=(0, 10))
    ttk.Label(date_box, text="Bought Date", style="Muted.TLabel").pack(anchor="w")
    date_picker = DatePicker(date_box)
    date_picker.pack(anchor="w", pady=(4, 0))
    if defaults.get("bought_date"):
        date_picker.set_date_str(defaults["bought_date"])

    cycles_var = tk.StringVar(value=str(defaults.get("cycles", "0")))
    cycles_box = tk.Frame(dialog, bg=PANEL)
    cycles_box.pack(fill="x", padx=20, pady=(0, 10))
    ttk.Label(cycles_box, text="Number of Cycles", style="Muted.TLabel").pack(anchor="w")
    ttk.Entry(cycles_box, textvariable=cycles_var, width=16).pack(anchor="w", pady=(2, 0))

    error_label = ttk.Label(dialog, text="", style="Panel.TLabel", foreground=DANGER)
    error_label.pack(padx=20, anchor="w")

    def submit():
        cycles_str = cycles_var.get().strip()
        try:
            cycles_val = int(float(cycles_str)) if cycles_str else 0
        except ValueError:
            error_label.config(text="Number of cycles must be a whole number.")
            return
        result["value"] = {
            "bought_date": date_picker.get_date_str(),
            "cycles": cycles_val,
        }
        dialog.destroy()

    def cancel():
        dialog.destroy()

    btns = tk.Frame(dialog, bg=PANEL)
    btns.pack(pady=(10, 10))
    ttk.Button(btns, text="Cancel", style="Ghost.TButton", command=cancel).pack(side="left", padx=6)
    ttk.Button(btns, text="Create cell", style="Accent.TButton", command=submit).pack(side="left", padx=6)

    dialog.wait_window()
    return result["value"]


_SESSION_PW = {}
_SESSION_NAME = {}
_CONN_SCREENS = []
_THEME_REDRAW_HOOKS = []


def register_theme_redraw(widget, fn):
    """Call fn() whenever the theme is switched, for as long as widget exists."""
    _THEME_REDRAW_HOOKS.append((widget, fn))


def run_theme_redraw_hooks():
    for entry in list(_THEME_REDRAW_HOOKS):
        widget, fn = entry
        try:
            if not widget.winfo_exists():
                _THEME_REDRAW_HOOKS.remove(entry)
                continue
            fn()
        except Exception:
            pass


def make_password_field(parent, textvariable, width=36, bg=None):
    """Password entry with an eye button that shows / hides the password.
    Returns (container_frame, entry)."""
    bg = bg or PANEL
    box = tk.Frame(parent, bg=bg)
    entry = ttk.Entry(box, textvariable=textvariable, show="\u2022", width=width)
    entry.pack(side="left")
    eye = tk.Label(box, text="\U0001F441", bg=bg, fg=TEXT_MUTED, font=("Segoe UI Emoji", 12),
                   cursor="hand2", padx=8)
    eye.pack(side="left")
    state = {"shown": False}

    def toggle(_e=None):
        state["shown"] = not state["shown"]
        entry.config(show="" if state["shown"] else "\u2022")
        eye.config(fg=ACCENT if state["shown"] else TEXT_MUTED)
    eye.bind("<Button-1>", toggle)
    ToolTip(eye, "Show / hide password")
    return box, entry


class ConnectionScreen(ttk.Frame):
    """Simple login: just a password box. Server details live under
    'Advanced settings' and are never shown once connected."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app
        _CONN_SCREENS.append(self)

        ttk.Label(self, text="Connect to your database", style="Title.TLabel",
                  font=FONT_BOLD).pack(anchor="w", pady=(0, 4))
        ttk.Label(self, text="Enter your password once \u2014 every tab connects automatically.",
                  style="TLabel", foreground=TEXT_MUTED).pack(anchor="w", pady=(0, 16))

        panel = tk.Frame(self, bg=PANEL, padx=20, pady=20)
        panel.pack(fill="x")

        ttk.Label(panel, text="Password", style="Panel.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.pw_var = tk.StringVar()
        _pw_box, self.pw_entry = make_password_field(panel, self.pw_var, width=36)
        _pw_box.pack(anchor="w", pady=(4, 12))
        self.pw_entry.bind("<Return>", lambda e: self.connect_selected())
        ttk.Button(panel, text="Connect", style="Accent.TButton",
                   command=self.connect_selected).pack(anchor="w")

        self.host_var = tk.StringVar(value="localhost")
        self.port_var = tk.StringVar(value="3306")
        self.user_var = tk.StringVar(value="root")
        self._adv_open = False
        self.adv_btn = ttk.Button(panel, text="\u25B8 Advanced settings", style="Ghost.TButton",
                                  command=self._toggle_advanced)
        self.adv_btn.pack(anchor="w", pady=(16, 0))
        self.adv_frame = tk.Frame(panel, bg=PANEL)
        self._labeled_entry(self.adv_frame, "Host", self.host_var, 0)
        self._labeled_entry(self.adv_frame, "Port", self.port_var, 1)
        self._labeled_entry(self.adv_frame, "Username", self.user_var, 2)

        self.error_label = ttk.Label(self, text="", style="TLabel", foreground=DANGER)
        self.error_label.pack(anchor="w", pady=(12, 0))

    def _toggle_advanced(self):
        if self._adv_open:
            self.adv_frame.pack_forget()
            self.adv_btn.config(text="\u25B8 Advanced settings")
        else:
            self.adv_frame.pack(anchor="w", pady=(8, 0))
            self.adv_btn.config(text="\u25BE Advanced settings")
        self._adv_open = not self._adv_open

    def _labeled_entry(self, parent, label, var, col):
        box = tk.Frame(parent, bg=PANEL)
        box.grid(row=0, column=col, padx=(0, 16), sticky="w")
        ttk.Label(box, text=label, style="Muted.TLabel").pack(anchor="w")
        ttk.Entry(box, textvariable=var, width=16).pack(anchor="w", pady=(2, 0))

    def connect_selected(self, _auto=False):
        if _auto:
            self.host_var.set(_auto[0])
            self.port_var.set(str(_auto[1]))
            self.user_var.set(_auto[2])
        host = self.host_var.get().strip()
        port = self.port_var.get().strip()
        user = self.user_var.get().strip()
        if not host or not port or not user:
            self.error_label.config(text="Advanced settings: host, port and username can't be empty.")
            return
        key = (host, str(port), user)
        password = _SESSION_PW.get(key)
        if password is None:
            if _auto:
                return
            password = self.pw_var.get()
            if not password:
                self.error_label.config(text="Please enter your password.")
                return

        self.error_label.config(text="Connecting\u2026")
        self.update_idletasks()

        try:
            url = f"mysql+pymysql://{user}:{password}@{host}:{port}/"
            engine = create_engine(url, connect_args={"connect_timeout": 6})
            with engine.connect() as c:
                c.execute(text("SELECT 1"))
        except Exception:
            _SESSION_PW.pop(key, None)
            self.error_label.config(
                text="Could not connect. Please check your password and that the database is running.")
            return

        _SESSION_PW[key] = password
        self.app.engine_root = engine
        self.app.host, self.app.port = host, port
        self.app.user, self.app.password = user, password
        self.app.connection_name = "Connection"
        _SESSION_NAME[key] = self.app.connection_name

        self.app.set_connected_status(True, "Connected")
        self.pw_var.set("")
        self.error_label.config(text="")

        for scr in list(_CONN_SCREENS):
            try:
                if scr is self or not scr.winfo_exists():
                    continue
                if getattr(scr.app, "engine_root", None) is not None:
                    continue
                scr.connect_selected(_auto=key)
            except Exception:
                pass

        if hasattr(self.app, 'viz_main_frame') or hasattr(self.app, 'search_main_frame'):
            return

        next_screen = next(name for name in self.app.frames if name != "ConnectionScreen" and name != "Connect")
        if hasattr(self.app, "goto"):
            self.app.goto(next_screen)
        else:
            self.app.show_frame(next_screen)


class GroupCellImportScreen(ttk.Frame):
    """Generic wizard: pick/create a Group (= database, with FIXED
    Chemistry/Format/Dimension/Nominal Capacity chosen once at creation),
    pick/create a Cell (= folder, with FIXED Bought Date/Number of Cycles
    chosen once at creation) inside it, then export the chosen file(s) into
    that cell and into MySQL. Used by both the Excel importer and the .DTA
    importer tabs - only file_kind/extensions/import_fn differ."""

    def __init__(self, parent, app, file_kind, file_extensions, import_fn, dialog_filetypes):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.file_kind = file_kind
        self.file_extensions = file_extensions
        self.import_fn = import_fn
        self.dialog_filetypes = dialog_filetypes

        self.current_group_meta = {}
        self.current_cell_meta = {}

        self.title_lbl = ttk.Label(self, text="", style="Title.TLabel", font=FONT_BOLD)
        self.title_lbl.pack(anchor="w", pady=(0, 4))
        self.subtitle = ttk.Label(self, text="", style="TLabel", foreground=TEXT_MUTED)
        self.subtitle.pack(anchor="w", pady=(0, 8))
        self.nav_row = tk.Frame(self, bg=BG)
        self.nav_row.pack(fill="x", pady=(0, 10))
        self.back_btn = ttk.Button(self.nav_row, text="\u25C0 Back", style="Ghost.TButton",
                                   command=self._go_back)
        self.pills = []
        for i in range(3):
            pill = tk.Label(self.nav_row, text="", font=FONT_BOLD, padx=14, pady=5)
            pill.pack(side="left", padx=(0, 6))
            pill.bind("<Button-1>", lambda e, i=i: self._pill_click(i))
            self.pills.append(pill)
        self._stage = "group"

        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.body = tk.Frame(canvas, bg=BG)
        self.body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=self.body, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        register_wheel_canvas(canvas)

        self.group_panel = tk.Frame(self.body, bg=PANEL, padx=16, pady=16)
        self.group_panel.pack(fill="x", pady=(0, 16))

        ttk.Label(self.group_panel, text="Your groups", style="Panel.TLabel",
                  font=FONT_BOLD).pack(anchor="w", pady=(0, 4))
        ttk.Label(self.group_panel,
                  text="Double-click a group to open it \u2014 or select it and press \u201cOpen\u201d. "
                       "No group yet? Create one at the bottom.",
                  style="Muted.TLabel", wraplength=560, justify="left").pack(anchor="w", pady=(0, 8))

        self.group_list = tk.Listbox(self.group_panel, bg=PANEL_ALT, fg=TEXT, height=9,
                                      selectbackground=ACCENT_DARK, selectforeground=ACCENT_TEXT,
                                      borderwidth=0, highlightthickness=0, font=FONT,
                                      activestyle="none")
        self.group_list.pack(fill="x")
        self.group_list.bind("<Double-Button-1>", self.on_group_selected)
        self.group_list.bind("<Return>", self.on_group_selected)

        self.no_group_label = ttk.Label(self.group_panel, text="No groups yet \u2014 type a number below and press \u201cCreate / open group\u201d.",
                                         style="Panel.TLabel", foreground=TEXT_MUTED)

        group_row = tk.Frame(self.group_panel, bg=PANEL)
        group_row.pack(fill="x", pady=(12, 0))
        ttk.Button(group_row, text="Open selected \u25B6", style="Accent.TButton",
                   command=self.on_group_selected).pack(side="left", padx=(0, 18))
        ttk.Label(group_row, text="New group #", style="Muted.TLabel").pack(side="left")
        self.new_group_var = tk.StringVar(value="0")
        tk.Spinbox(group_row, from_=0, to=999999, textvariable=self.new_group_var, width=8,
                   bg=PANEL_ALT, fg=TEXT, buttonbackground=PANEL_ALT, insertbackground=TEXT,
                   relief="flat", font=FONT).pack(side="left", padx=(6, 8))
        ttk.Button(group_row, text="+ Create / open group", style="Ghost.TButton",
                   command=self.create_or_open_group).pack(side="left", padx=(0, 8))
        ttk.Button(group_row, text="\u21BB Refresh", style="Ghost.TButton",
                   command=self.refresh_groups).pack(side="left", padx=(0, 8))
        ttk.Button(group_row, text="\U0001F5D1 Delete selected", style="Danger.TButton",
                   command=self.delete_group).pack(side="right")

        self.group_summary_panel = tk.Frame(self.body, bg=PANEL, padx=16, pady=16)
        self.group_summary_label = ttk.Label(self.group_summary_panel, text="",
                                              style="Panel.TLabel", font=FONT_BOLD)
        self.group_summary_label.pack(anchor="w", pady=(0, 4))
        self.group_summary_detail = ttk.Label(self.group_summary_panel, text="",
                                               style="Muted.TLabel")
        self.group_summary_detail.pack(anchor="w")

        self.cell_panel = tk.Frame(self.body, bg=PANEL, padx=16, pady=16)

        self.cell_target_label = ttk.Label(self.cell_panel, text="", style="Panel.TLabel",
                                            font=FONT_BOLD)
        self.cell_target_label.pack(anchor="w", pady=(0, 8))
        ttk.Label(self.cell_panel,
                  text="Double-click a cell to open it \u2014 or select it and press \u201cOpen\u201d. "
                       "No cell yet? Create one at the bottom.",
                  style="Muted.TLabel", wraplength=560, justify="left").pack(anchor="w", pady=(0, 8))

        self.cell_list = tk.Listbox(self.cell_panel, bg=PANEL_ALT, fg=TEXT, height=9,
                                     selectbackground=ACCENT_DARK, selectforeground=ACCENT_TEXT,
                                     borderwidth=0, highlightthickness=0, font=FONT,
                                     activestyle="none")
        self.cell_list.pack(fill="x")
        self.cell_list.bind("<Double-Button-1>", self.on_cell_selected)
        self.cell_list.bind("<Return>", self.on_cell_selected)

        self.no_cell_label = ttk.Label(self.cell_panel, text="No cells yet \u2014 type a number below and press \u201cCreate / open cell\u201d.",
                                        style="Panel.TLabel", foreground=TEXT_MUTED)

        cell_row = tk.Frame(self.cell_panel, bg=PANEL)
        cell_row.pack(fill="x", pady=(12, 0))
        ttk.Button(cell_row, text="Open selected \u25B6", style="Accent.TButton",
                   command=self.on_cell_selected).pack(side="left", padx=(0, 18))
        ttk.Label(cell_row, text="New cell #", style="Muted.TLabel").pack(side="left")
        self.new_cell_var = tk.StringVar(value="0")
        tk.Spinbox(cell_row, from_=0, to=999999, textvariable=self.new_cell_var, width=8,
                   bg=PANEL_ALT, fg=TEXT, buttonbackground=PANEL_ALT, insertbackground=TEXT,
                   relief="flat", font=FONT).pack(side="left", padx=(6, 8))
        ttk.Button(cell_row, text="+ Create / open cell", style="Ghost.TButton",
                   command=self.create_or_open_cell).pack(side="left", padx=(0, 8))
        ttk.Button(cell_row, text="\U0001F5D1 Delete selected cell", style="Danger.TButton",
                   command=self.delete_cell).pack(side="right")

        self.cell_summary_panel = tk.Frame(self.body, bg=PANEL, padx=16, pady=16)
        self.cell_summary_label = ttk.Label(self.cell_summary_panel, text="",
                                             style="Panel.TLabel", font=FONT_BOLD)
        self.cell_summary_label.pack(anchor="w", pady=(0, 4))
        self.cell_summary_detail = ttk.Label(self.cell_summary_panel, text="",
                                              style="Muted.TLabel")
        self.cell_summary_detail.pack(anchor="w")

        self.files_panel = tk.Frame(self.body, bg=PANEL, padx=16, pady=16)

        self.files_target_label = ttk.Label(self.files_panel, text="", style="Panel.TLabel",
                                             font=FONT_BOLD)
        self.files_target_label.pack(anchor="w", pady=(0, 8))

        self.files_list = make_cell_files_table(self.files_panel, height=5)

        ttk.Button(self.files_panel, text="Remove selected file", style="Danger.TButton",
                   command=self.remove_selected_file).pack(anchor="w")

        self.features_panel = tk.Frame(self.body, bg=PANEL, padx=16, pady=16)

        ttk.Label(self.features_panel, text=f"Add {self.file_kind} file(s)",
                  style="Panel.TLabel", font=FONT_BOLD).pack(anchor="w", pady=(0, 4))
        ttk.Label(self.features_panel,
                  text="Pick one or more files; next you\u2019ll confirm the SOC (read from the file name) for impedance files. "
                       "Group and cell details are added to the file names automatically.",
                  style="Muted.TLabel", wraplength=560, justify="left").pack(anchor="w", pady=(0, 6))

        self.import_btn = ttk.Button(
            self.features_panel, text=f"\U0001F4C2  Choose {self.file_kind} file(s) & import",
            style="Accent.TButton", command=self.start_import)
        self.import_btn.pack(fill="x", pady=(6, 0), ipady=6)

        self.progress = ttk.Progressbar(self.features_panel, mode="indeterminate")

        self.log_box = tk.Text(self.features_panel, height=6, bg="#0c141c", fg=TEXT_MUTED,
                                font=("Consolas", 9), borderwidth=0, highlightthickness=0)
        self.log_box.configure(state="disabled")


    @property
    def tab_label(self):
        return "Excel to SQL" if self.file_kind == "Excel" else "DTA \u2192 SQL"

    def _log_action(self, action, details=""):
        ActionHistory.record(self.tab_label, action, details)

    def _confirm_sql_password(self, title="Confirm deletion"):
        """Re-prompt for the SQL (MySQL) password used for the current
        connection and require it to match before a destructive action
        (deleting a group or a cell) is allowed to proceed. Returns True
        only if the user entered the correct password."""
        if not self.app.password:
            messagebox.showerror("Not connected", "You must be connected to the SQL server first.")
            return False

        dialog = tk.Toplevel(self)
        dialog.title(title)
        dialog.configure(bg=PANEL)
        dialog.geometry("360x190")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        result = {"ok": False}

        ttk.Label(dialog, text="Enter the SQL password to confirm", style="Panel.TLabel",
                  font=FONT_BOLD).pack(pady=(20, 4), padx=20, anchor="w")
        ttk.Label(dialog, text="This deletes data permanently and cannot be undone.",
                  style="Muted.TLabel", wraplength=320).pack(padx=20, anchor="w")

        pw_var = tk.StringVar()
        _pw_box, entry = make_password_field(dialog, pw_var, width=30)
        _pw_box.pack(padx=20, pady=(12, 4), anchor="w")
        entry.focus_set()

        error_label = ttk.Label(dialog, text="", style="TLabel", foreground=DANGER)
        error_label.pack(padx=20, anchor="w")

        def submit(event=None):
            if pw_var.get() == self.app.password:
                result["ok"] = True
                dialog.destroy()
            else:
                error_label.config(text="Incorrect password.")
                pw_var.set("")

        def cancel():
            dialog.destroy()

        entry.bind("<Return>", submit)
        btn_row = tk.Frame(dialog, bg=PANEL)
        btn_row.pack(pady=(10, 0))
        ttk.Button(btn_row, text="Cancel", style="Ghost.TButton", command=cancel).pack(side="left", padx=(0, 8))
        ttk.Button(btn_row, text="Confirm delete", style="Danger.TButton", command=submit).pack(side="left")

        dialog.wait_window()
        return result["ok"]


    def on_show(self):
        self.subtitle.config(text=f"Connected as {self.app.connection_name} "
                                   f"({self.app.user}@{self.app.host}:{self.app.port})")
        self.app.selected_group = ""
        self.app.selected_cell = ""
        self._show_stage("group")
        self.refresh_groups()

    def _show_stage(self, stage):
        self._stage = stage
        for pnl in (self.group_panel, self.group_summary_panel, self.cell_panel,
                    self.cell_summary_panel, self.files_panel, self.features_panel):
            pnl.pack_forget()
        titles = {"group": "\u2460  Choose or create a group",
                  "cell": "\u2461  Choose or create a cell",
                  "files": f"\u2462  Choose {self.file_kind} file(s) & import"}
        self.title_lbl.config(text=titles[stage])
        idx = {"group": 0, "cell": 1, "files": 2}[stage]
        names = ["\u2460  Group", "\u2461  Cell", "\u2462  Files"]
        if idx >= 1 and self.app.selected_group:
            names[0] = "\u2460  " + short_group(self.app.selected_group)
        if idx >= 2 and self.app.selected_cell:
            names[1] = "\u2461  " + short_cell(self.app.selected_cell)
        for i, pill in enumerate(self.pills):
            if i == idx:
                pill.config(text=names[i], bg=ACCENT, fg=ACCENT_TEXT, cursor="arrow")
            elif i < idx:
                pill.config(text=names[i], bg=PANEL_ALT, fg=TEXT, cursor="hand2")
            else:
                pill.config(text=names[i], bg=PANEL, fg=TEXT_MUTED, cursor="arrow")
        if stage == "group":
            self.back_btn.pack_forget()
            self.group_panel.pack(fill="x", pady=(0, 16))
            self.group_list.focus_set()
        else:
            self.back_btn.pack(side="left", padx=(0, 14), before=self.pills[0])
            self.group_summary_panel.pack(fill="x", pady=(0, 12))
            if stage == "cell":
                self.cell_panel.pack(fill="x", pady=(0, 16))
                self.cell_list.focus_set()
            else:
                self.cell_summary_panel.pack(fill="x", pady=(0, 12))
                self.files_panel.pack(fill="x", pady=(0, 12))
                self.features_panel.pack(fill="both", expand=True)

    def _pill_click(self, i):
        order = {"group": 0, "cell": 1, "files": 2}
        if i >= order[self._stage]:
            return
        if i == 0:
            self.app.selected_group = ""
            self.app.selected_cell = ""
            self._show_stage("group")
            self.refresh_groups()
        else:
            self.app.selected_cell = ""
            self._show_stage("cell")
            self.refresh_cells()

    def _go_back(self):
        if self._stage == "files":
            self.app.selected_cell = ""
            self._show_stage("cell")
            self.refresh_cells()
        else:
            self.app.selected_group = ""
            self.app.selected_cell = ""
            self._show_stage("group")
            self.refresh_groups()


    def _group_display_label(self, db_name):
        meta = load_group_meta(db_name)
        n = int(db_name[1:])
        if meta:
            return (f"  {short_group(db_name)}   \u00b7   {meta.get('chemistry', '?')}  /  "
                    f"{meta.get('format', '?')}  /  {meta.get('dimension', '?')}  /  "
                    f"{meta.get('nominal_capacity', '?')} Ah")
        return f"  {short_group(db_name)}   \u00b7   no details recorded yet"

    def refresh_groups(self):
        self.group_list.delete(0, tk.END)
        self.no_group_label.pack_forget()
        try:
            groups = list_groups_from_db(self.app.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not list groups:\n{exc}")
            return
        if not groups:
            self.no_group_label.pack(anchor="w", pady=(8, 0))
        else:
            for g in groups:
                self.group_list.insert(tk.END, self._group_display_label(g))
            self.group_list.selection_set(0)
            self.group_list.activate(0)
        self.new_group_var.set(str(next_group_number(groups)))

    def create_or_open_group(self):
        try:
            group_num = int(self.new_group_var.get())
        except ValueError:
            messagebox.showwarning("Invalid group", "Group # must be a whole number.")
            return
        db_name = group_db_name(group_num)

        try:
            existing_groups = list_groups_from_db(self.app.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not list groups:\n{exc}")
            return

        is_new = db_name not in existing_groups
        needs_meta = is_new or not group_has_meta(db_name)

        if needs_meta:
            meta = ask_group_characteristics(self, db_name, defaults=load_group_meta(db_name))
            if meta is None:
                return
        else:
            meta = load_group_meta(db_name)

        try:
            with self.app.engine_root.connect() as c:
                c.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db_name}`"))
                c.commit()
        except Exception as exc:
            messagebox.showerror("Error", f"Could not create group '{db_name}':\n{exc}")
            return

        if needs_meta:
            save_group_meta(db_name, meta)

        self._log_action("Created/opened group" if is_new else "Opened group", db_name)
        self.refresh_groups()
        self._select_group(db_name)

    def delete_group(self):
        sel = self.group_list.curselection()
        if not sel:
            messagebox.showwarning("No group selected", "Select a group to delete first.")
            return
        db_name = real_name(self.group_list.get(sel[0]).split()[0].strip())
        confirmed = messagebox.askyesno(
            "Delete group",
            f"Permanently delete group '{short_group(db_name)}'?\n\n"
            "This drops the database on the MySQL server and removes its "
            "local cell folders, recorded characteristics, and every file "
            "inside them. This cannot be undone."
        )
        if not confirmed:
            return
        if not self._confirm_sql_password("Confirm group deletion"):
            return
        try:
            with self.app.engine_root.connect() as c:
                c.execute(text(f"DROP DATABASE `{db_name}`"))
                c.commit()
        except Exception as exc:
            messagebox.showerror("Error", f"Could not delete group:\n{exc}")
            return
        delete_db_folder(db_name)
        self._log_action("Deleted group", db_name)
        if self.app.selected_group == db_name:
            self.app.selected_group = ""
            self.app.selected_cell = ""
            self.app.engine_db = None
            self._show_stage("group")
        self.refresh_groups()

    def on_group_selected(self, event=None):
        sel = self.group_list.curselection()
        if not sel:
            if event is None:
                messagebox.showwarning("No group selected", "Click a group in the list first.")
            return
        db_name = real_name(self.group_list.get(sel[0]).split()[0].strip())
        self._select_group(db_name)

    def _select_group(self, db_name):
        self.app.selected_group = db_name
        self.app.selected_cell = ""
        self.current_group_meta = load_group_meta(db_name)

        url = (f"mysql+pymysql://{self.app.user}:{self.app.password}@"
               f"{self.app.host}:{self.app.port}/{db_name}")
        self.app.engine_db = create_engine(url)

        meta = self.current_group_meta
        self.group_summary_label.config(text=f"Fixed characteristics for {short_group(db_name)}")
        if meta:
            self.group_summary_detail.config(
                text=f"Chemistry: {meta.get('chemistry', '?')}   \u2022   "
                     f"Format: {meta.get('format', '?')}   \u2022   "
                     f"Dimension: {meta.get('dimension', '?')}   \u2022   "
                     f"Nominal Capacity: {meta.get('nominal_capacity', '?')} Ah")
        else:
            self.group_summary_detail.config(text="No characteristics recorded for this group.")

        self.cell_target_label.config(text=f"Cells in group: {short_group(db_name)}")
        self.refresh_cells()
        self._show_stage("cell")


    def _cell_display_label(self, db_name, cell_folder):
        meta = load_cell_meta(db_name, cell_folder)
        n = parse_cell_number(cell_folder)
        label = f"Cell {n}" if n is not None else cell_folder
        if meta:
            return (f"  {short_cell(cell_folder)}   \u00b7   Bought {meta.get('bought_date', '?')}   \u00b7   "
                    f"{meta.get('cycles', '?')} cycles")
        return f"  {short_cell(cell_folder)}   \u00b7   no details recorded yet"

    def refresh_cells(self):
        db_name = self.app.selected_group
        self.cell_list.delete(0, tk.END)
        self.no_cell_label.pack_forget()
        cells = list_cells(db_name)
        if not cells:
            self.no_cell_label.pack(anchor="w", pady=(8, 0))
        else:
            for c in cells:
                self.cell_list.insert(tk.END, self._cell_display_label(db_name, c))
            self.cell_list.selection_set(0)
            self.cell_list.activate(0)
        self.new_cell_var.set(str(next_cell_number(cells)))

    def create_or_open_cell(self):
        if not self.app.selected_group:
            messagebox.showwarning("No group selected", "Select or create a group first.")
            return
        try:
            cell_num = int(self.new_cell_var.get())
        except ValueError:
            messagebox.showwarning("Invalid cell", "Cell # must be a whole number.")
            return
        folder = cell_folder_name_from_num(cell_num)
        db_name = self.app.selected_group

        is_new = folder not in list_cells(db_name)
        needs_meta = is_new or not cell_has_meta(db_name, folder)

        if needs_meta:
            meta = ask_cell_characteristics(self, f"{short_group(db_name)} / {short_cell(folder)}",
                                             defaults=load_cell_meta(db_name, folder))
            if meta is None:
                return
        else:
            meta = load_cell_meta(db_name, folder)

        create_cell(db_name, folder)
        if needs_meta:
            save_cell_meta(db_name, folder, meta)

        self._log_action("Created/opened cell" if is_new else "Opened cell", f"{db_name} / {folder}")
        self.refresh_cells()
        self._select_cell(folder)

    def delete_cell(self):
        db_name = self.app.selected_group
        sel = self.cell_list.curselection()
        if not sel:
            messagebox.showwarning("No cell selected", "Select a cell to delete first.")
            return
        cell_name = real_name(self.cell_list.get(sel[0]).split()[0].strip())
        confirmed = messagebox.askyesno(
            "Delete cell",
            f"Delete cell '{short_cell(cell_name)}'?\n\n"
            "This removes its local folder (and every file inside it) AND "
            f"drops every table already imported from it in database '{db_name}'. "
            "This cannot be undone."
        )
        if not confirmed:
            return
        if not self._confirm_sql_password("Confirm cell deletion"):
            return
        delete_cell(db_name, cell_name)
        dropped = drop_tables_with_prefix(self.app.engine_db, f"{sanitize_name(cell_name)}_")
        self._log_action("Deleted cell", f"{db_name} / {cell_name} ({dropped} table(s) dropped)")
        if self.app.selected_cell == cell_name:
            self.app.selected_cell = ""
            self._show_stage("cell")
        self.refresh_cells()
        if dropped:
            messagebox.showinfo("Cell deleted",
                                 f"Deleted cell '{cell_name}' and dropped {dropped} table(s).")

    def on_cell_selected(self, event=None):
        sel = self.cell_list.curselection()
        if not sel:
            if event is None:
                messagebox.showwarning("No cell selected", "Click a cell in the list first.")
            return
        cell_name = real_name(self.cell_list.get(sel[0]).split()[0].strip())
        self._select_cell(cell_name)

    def _select_cell(self, cell_name):
        self.app.selected_cell = cell_name
        self.current_cell_meta = load_cell_meta(self.app.selected_group, cell_name)

        meta = self.current_cell_meta
        self.cell_summary_label.config(text=f"Fixed characteristics for {short_cell(cell_name)}")
        if meta:
            self.cell_summary_detail.config(
                text=f"Bought Date: {meta.get('bought_date', '?')}   \u2022   "
                     f"Number of Cycles: {meta.get('cycles', '?')}")
        else:
            self.cell_summary_detail.config(text="No characteristics recorded for this cell.")

        self.files_target_label.config(text=f"{self.file_kind} files already in this cell")
        self.refresh_files()
        self._show_stage("files")


    def refresh_files(self):
        db_name = self.app.selected_group
        cell_name = self.app.selected_cell
        self._file_names = list_cell_files(db_name, cell_name, extensions=self.file_extensions)
        fill_cell_files_table(self.files_list, cell_dir(db_name, cell_name), self._file_names)

    def remove_selected_file(self):
        db_name = self.app.selected_group
        cell_name = self.app.selected_cell
        sel = selected_file_indices(self.files_list)
        if not sel:
            messagebox.showwarning("No file selected", "Select a file to remove first.")
            return

        filenames = [self._file_names[i] for i in sel]
        confirmed = messagebox.askyesno(
            "Remove file(s)",
            f"Remove {len(filenames)} file(s) from cell '{cell_name}'?\n\n"
            "This deletes the local copy AND drops any tables already "
            f"imported from them in database '{db_name}'."
        )
        if not confirmed:
            return
        if not self._confirm_sql_password("Confirm file removal"):
            return

        total_dropped = 0
        for filename in filenames:
            delete_cell_file(db_name, cell_name, filename)
            file_stub = sanitize_name(os.path.splitext(filename)[0])
            total_dropped += drop_tables_with_prefix(self.app.engine_db, file_stub)

        self._log_action("Removed file(s)",
                          f"{db_name} / {cell_name}: {', '.join(filenames)} ({total_dropped} table(s) dropped)")
        self.refresh_files()
        if total_dropped:
            messagebox.showinfo("File(s) removed",
                                 f"Removed {len(filenames)} file(s) and dropped {total_dropped} table(s).")


    def _log(self, msg):
        def append():
            self.log_box.configure(state="normal")
            self.log_box.insert(tk.END, msg + "\n")
            self.log_box.see(tk.END)
            self.log_box.configure(state="disabled")
        self.after(0, append)

    def start_import(self):
        if not self.app.selected_group or not self.app.selected_cell:
            messagebox.showwarning("Select a cell", "Create or open a group and a cell first.")
            return

        group_meta = self.current_group_meta
        if not group_meta:
            messagebox.showwarning(
                "Missing group characteristics",
                "This group has no recorded chemistry/format/dimension/nominal capacity. "
                "Re-open the group to record them before importing."
            )
            return

        dimension = group_meta.get("dimension", "")
        nominal_capacity = group_meta.get("nominal_capacity", "")

        cell_meta = self.current_cell_meta or {}
        cycles = cell_meta.get("cycles", "")
        bought_date = cell_meta.get("bought_date", "")

        files = filedialog.askopenfilenames(
            title=f"Select {self.file_kind} file(s)",
            filetypes=self.dialog_filetypes
        )
        if not files:
            return

        group_num = int(self.app.selected_group[1:])
        cell_num = parse_cell_number(self.app.selected_cell) or 0

        info = {"Group": short_group(self.app.selected_group),
                "Chemistry": group_meta.get("chemistry", "-"),
                "Format": group_meta.get("format", "-"),
                "Dimension": dimension,
                "Nominal Capacity": f"{nominal_capacity} Ah",
                "Cell": short_cell(self.app.selected_cell),
                "No. of Cycles": cycles,
                "Bought Date": bought_date}
        socs = ask_soc_for_files(self, list(files), info)
        if socs is None:
            return

        plan = []
        for fp in files:
            soc = socs[fp]
            renamed = build_metadata_filename(group_num, cell_num, dimension, nominal_capacity,
                                               cycles, bought_date, fp, soc=soc)
            similar = find_similar_file(self.app.selected_group, self.app.selected_cell, fp,
                                         extensions=self.file_extensions)
            if similar:
                proceed = messagebox.askyesno(
                    "Similar file already exists",
                    f"A similar file already exists in this cell:\n\n'{similar}'\n\n"
                    f"Import '{os.path.basename(fp)}' anyway and overwrite it?"
                )
                if not proceed:
                    continue
            plan.append((fp, renamed))

        if not plan:
            return

        self.import_btn.state(["disabled"])
        self.progress.pack(fill="x", pady=(8, 4))
        self.progress.start(10)
        if not isinstance(self, SimpleImportScreen):
            self.log_box.pack(fill="both", expand=True, pady=(6, 0))
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", tk.END)
        self.log_box.configure(state="disabled")

        thread = threading.Thread(target=self._run_import, args=(plan,), daemon=True)
        thread.start()

    def _run_import(self, plan):
        db_name = self.app.selected_group
        cell_name = self.app.selected_cell
        total_tables = 0

        for original_path, renamed_name in plan:
            dest_dir = cell_dir(db_name, cell_name)
            os.makedirs(dest_dir, exist_ok=True)
            dest_path = os.path.join(dest_dir, renamed_name)
            try:
                shutil.copy2(original_path, dest_path)
            except Exception as exc:
                self._log(f"[ERROR] Could not copy {os.path.basename(original_path)}: {exc}")
                continue

            self._log(f"Importing {renamed_name} \u2026")
            written = self.import_fn(self.app.engine_db, dest_path, self._log)
            total_tables += written
            self._log_action("Imported file", f"{db_name} / {cell_name}: {renamed_name} ({written} table(s))")

        def finish():
            self.progress.stop()
            self.progress.pack_forget()
            self.import_btn.state(["!disabled"])
            self.refresh_files()
            messagebox.showinfo(
                "Import finished",
                f"Done!\n\n{total_tables} table(s) imported into '{db_name}' / '{cell_name}'."
            )
        self.after(0, finish)


class SimpleImportScreen(GroupCellImportScreen):
    """One-page importer: 1) group  2) cell  3) files. Everything is visible
    at once, group / cell numbers are chosen automatically and the only thing
    to do is press the big import button. Re-uses the import, delete and
    remove-file logic of GroupCellImportScreen."""

    def __init__(self, parent, app, file_kind, file_extensions, import_fn, dialog_filetypes):
        ttk.Frame.__init__(self, parent, style="TFrame")
        self.app = app
        self.file_kind = file_kind
        self.file_extensions = file_extensions
        self.import_fn = import_fn
        self.dialog_filetypes = dialog_filetypes
        self.current_group_meta = {}
        self.current_cell_meta = {}
        self._group_map = {}
        self._cell_map = {}
        self._file_names = []
        self.group_var = tk.StringVar()
        self.cell_var = tk.StringVar()

        ttk.Label(self, text=f"Import {self.file_kind} files", style="Title.TLabel",
                  font=FONT_BOLD).pack(anchor="w", pady=(0, 2))
        tk.Frame(self, bg=BG, height=8).pack(fill="x")

        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg=BG)
        body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win_id = canvas.create_window((0, 0), window=body, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win_id, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        register_wheel_canvas(canvas)

        def card(number, title, hint):
            c = tk.Frame(body, bg=PANEL, padx=18, pady=14)
            c.pack(fill="x", pady=(0, 12))
            head = tk.Frame(c, bg=PANEL)
            head.pack(fill="x")
            tk.Label(head, text=str(number), bg=ACCENT, fg=ACCENT_TEXT, font=FONT_BOLD,
                     width=3).pack(side="left")
            tk.Label(head, text=title, bg=PANEL, fg=TEXT, font=FONT_BOLD).pack(side="left", padx=(10, 0))
            if hint:
                tk.Label(c, text=hint, bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL, anchor="w",
                         justify="left", wraplength=640).pack(fill="x", pady=(6, 8))
            else:
                tk.Frame(c, bg=PANEL, height=8).pack(fill="x")
            return c

        c1 = card(1, "Choose a group",
                  "")
        row1 = tk.Frame(c1, bg=PANEL)
        row1.pack(fill="x")
        self.group_combo = PickerField(row1, self.group_var, kind="group", bg=PANEL,
                                       locked_hint="No groups found")
        self.group_combo.pack(side="left", fill="x", expand=True)
        self.group_combo.bind("<<ComboboxSelected>>", lambda e: self.on_group_changed())
        ttk.Button(row1, text="+ New group", style="Accent.TButton",
                   command=self.new_group).pack(side="left", padx=(8, 0))
        ttk.Button(row1, text="Delete", style="Danger.TButton",
                   command=self.delete_group).pack(side="left", padx=(6, 0))
        self.group_hint = tk.Label(c1, text="", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL, anchor="w")
        self.group_hint.pack(fill="x", pady=(6, 0))

        c2 = card(2, "Choose a cell",
                  "")
        row2 = tk.Frame(c2, bg=PANEL)
        row2.pack(fill="x")
        self.cell_combo = PickerField(row2, self.cell_var, kind="cell", bg=PANEL,
                                      context=lambda: self.app.selected_group,
                                      state="disabled", locked_hint="Choose a group first")
        self.cell_combo.pack(side="left", fill="x", expand=True)
        self.cell_combo.bind("<<ComboboxSelected>>", lambda e: self.on_cell_changed())
        ttk.Button(row2, text="+ New cell", style="Accent.TButton",
                   command=self.new_cell).pack(side="left", padx=(8, 0))
        ttk.Button(row2, text="Delete", style="Danger.TButton",
                   command=self.delete_cell).pack(side="left", padx=(6, 0))
        self.cell_hint = tk.Label(c2, text="", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL, anchor="w")
        self.cell_hint.pack(fill="x", pady=(6, 0))

        c3 = card(3, f"Add your {self.file_kind} files",
                  "Press the big button, select one or more files, then check the State of Charge "
                  "(SOC) read from each impedance file name. Time-domain files need no SOC.")
        tk.Label(c3, text="Files already in this cell:", bg=PANEL, fg=TEXT_MUTED,
                 font=FONT_SMALL, anchor="w").pack(fill="x")
        self.files_list = make_cell_files_table(c3, height=5)
        ttk.Button(c3, text="Remove selected file", style="Ghost.TButton",
                   command=self.remove_selected_file).pack(anchor="w")
        self.import_btn = ttk.Button(c3, text="Choose a group and a cell first", style="Accent.TButton",
                                     command=self.start_import, state="disabled")
        self.import_btn.pack(fill="x", pady=(14, 0), ipady=8)
        self.progress = ttk.Progressbar(c3, mode="indeterminate")
        self.log_box = tk.Text(c3, height=5, bg=PANEL_ALT, fg=TEXT_MUTED, font=("Consolas", 9),
                               borderwidth=0, highlightthickness=0)
        self.log_box.configure(state="disabled")

    def on_show(self):
        self.app.selected_group = ""
        self.app.selected_cell = ""
        self.refresh_groups()

    def refresh_groups(self, select=None):
        try:
            groups = list_groups_from_db(self.app.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not load the groups:\n{exc}")
            return
        self._group_map = {g: g for g in groups}
        labels = list(self._group_map)
        self.group_combo["values"] = labels
        keep = select or self.app.selected_group
        target = next((l for l, g in self._group_map.items() if g == keep),
                      labels[0] if labels else "")
        self.group_var.set(target)
        self.group_hint.config(text="")
        self.on_group_changed()

    def on_group_changed(self):
        db = self._group_map.get(self.group_var.get(), "")
        self.app.selected_group = db
        self.app.selected_cell = ""
        self.current_group_meta = load_group_meta(db) if db else {}
        if db:
            url = (f"mysql+pymysql://{self.app.user}:{self.app.password}@"
                   f"{self.app.host}:{self.app.port}/{db}")
            self.app.engine_db = create_engine(url)
        self.cell_combo.config(state="readonly" if db else "disabled")
        self.refresh_cells()

    def refresh_cells(self, select=None):
        db = self.app.selected_group
        cells = list_cells(db) if db else []
        self._cell_map = {c: c for c in cells}
        labels = list(self._cell_map)
        self.cell_combo["values"] = labels
        target = next((l for l, c in self._cell_map.items() if c == select),
                      labels[0] if labels else "")
        self.cell_var.set(target)
        self.cell_hint.config(text="" if (cells or not db)
                              else "No cells here yet \u2014 press \u201c+ New cell\u201d.")
        self.on_cell_changed()

    def on_cell_changed(self):
        db = self.app.selected_group
        cell = self._cell_map.get(self.cell_var.get(), "")
        self.app.selected_cell = cell
        self.current_cell_meta = load_cell_meta(db, cell) if (db and cell) else {}
        self.refresh_files()
        if cell:
            self.import_btn.config(
                text=f"\U0001F4C2  Choose {self.file_kind} file(s) & import",
                state="normal")
        else:
            self.import_btn.config(text="Choose a group and a cell first", state="disabled")

    def refresh_files(self):
        if not (self.app.selected_group and self.app.selected_cell):
            self.files_list.delete(*self.files_list.get_children())
            self._file_names = []
            return
        GroupCellImportScreen.refresh_files(self)

    def new_group(self):
        try:
            existing = list_groups_from_db(self.app.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not load the groups:\n{exc}")
            return
        db_name = group_db_name(next_group_number(existing))
        meta = ask_group_characteristics(self, short_group(db_name))
        if meta is None:
            return
        try:
            with self.app.engine_root.connect() as c:
                c.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db_name}`"))
                c.commit()
        except Exception as exc:
            messagebox.showerror("Error", f"Could not create the group:\n{exc}")
            return
        save_group_meta(db_name, meta)
        self._log_action("Created/opened group", db_name)
        self.refresh_groups(select=db_name)

    def new_cell(self):
        db_name = self.app.selected_group
        if not db_name:
            messagebox.showwarning("No group", "Please choose or create a group first (step 1).")
            return
        folder = cell_folder_name_from_num(next_cell_number(list_cells(db_name)))
        meta = ask_cell_characteristics(self, f"{short_group(db_name)} / {short_cell(folder)}")
        if meta is None:
            return
        create_cell(db_name, folder)
        save_cell_meta(db_name, folder, meta)
        self._log_action("Created/opened cell", f"{db_name} / {folder}")
        self.refresh_cells(select=folder)

    def delete_group(self):
        db_name = self.app.selected_group
        if not db_name:
            messagebox.showwarning("No group selected", "Choose the group you want to delete first.")
            return
        if not messagebox.askyesno(
                "Delete group",
                f"Permanently delete group '{short_group(db_name)}'?\n\n"
                "This removes the group, all its cells and every file inside them. "
                "It cannot be undone."):
            return
        if not self._confirm_sql_password("Confirm group deletion"):
            return
        try:
            with self.app.engine_root.connect() as c:
                c.execute(text(f"DROP DATABASE `{db_name}`"))
                c.commit()
        except Exception as exc:
            messagebox.showerror("Error", f"Could not delete the group:\n{exc}")
            return
        delete_db_folder(db_name)
        self._log_action("Deleted group", db_name)
        self.app.selected_group = ""
        self.app.engine_db = None
        self.refresh_groups()

    def delete_cell(self):
        db_name = self.app.selected_group
        cell_name = self.app.selected_cell
        if not (db_name and cell_name):
            messagebox.showwarning("No cell selected", "Choose the cell you want to delete first.")
            return
        if not messagebox.askyesno(
                "Delete cell",
                f"Delete cell '{short_cell(cell_name)}'?\n\n"
                "This removes the cell, its files and the data imported from it. "
                "It cannot be undone."):
            return
        if not self._confirm_sql_password("Confirm cell deletion"):
            return
        delete_cell(db_name, cell_name)
        dropped = drop_tables_with_prefix(self.app.engine_db, f"{sanitize_name(cell_name)}_")
        self._log_action("Deleted cell", f"{db_name} / {cell_name} ({dropped} table(s) dropped)")
        self.refresh_cells()


class BatteryImportTab(tk.Frame):
    """Import to SQL: connect to MySQL, then use the Group -> Cell ->
    Import wizard to import Excel files."""

    def __init__(self, parent):
        super().__init__(parent, bg=BG)

        self.engine_root = None
        self.engine_db = None
        self.host = None
        self.port = None
        self.user = None
        self.password = None
        self.connection_name = ""
        self.selected_group = ""
        self.selected_cell = ""

        self._build_header()

        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        conn_screen = ConnectionScreen(self.container, self)
        import_screen = SimpleImportScreen(
            self.container, self, file_kind="Excel",
            file_extensions=(".xlsx", ".xls"), import_fn=import_excel_file,
            dialog_filetypes=[("Excel files", "*.xlsx *.xls")]
        )
        self.frames = {"ConnectionScreen": conn_screen, "GroupCellImportScreen": import_screen}
        for frame in self.frames.values():
            frame.place(x=0, y=0, relwidth=1, relheight=1)

        self.show_frame("ConnectionScreen")

    def _build_header(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(header, text="\U0001F50B Excel to SQL", bg=BG, fg=TEXT,
                 font=FONT_TITLE).pack(side="left")
        self.status_dot = tk.Label(header, text="\u25CF", bg=BG, fg=DANGER, font=("Segoe UI", 14))
        self.status_dot.pack(side="right")
        self.status_label = tk.Label(header, text="Not connected", bg=BG, fg=TEXT_MUTED, font=FONT_SMALL)
        self.status_label.pack(side="right", padx=(0, 8))

    def set_connected_status(self, connected: bool, detail: str = ""):
        if connected:
            self.status_dot.config(fg=ACCENT)
            self.status_label.config(text=detail or "Connected")
        else:
            self.status_dot.config(fg=DANGER)
            self.status_label.config(text="Not connected")

    def show_frame(self, name):
        self.frames[name].tkraise()
        if hasattr(self.frames[name], "on_show"):
            self.frames[name].on_show()


class DtaToSqlTab(tk.Frame):
    """Import to SQL directly from raw .DTA files: connect to MySQL, then
    use the same Group -> Cell -> Import wizard to parse + import .DTA
    files into database tables in one step."""

    def __init__(self, parent):
        super().__init__(parent, bg=BG)

        self.engine_root = None
        self.engine_db = None
        self.host = None
        self.port = None
        self.user = None
        self.password = None
        self.connection_name = ""
        self.selected_group = ""
        self.selected_cell = ""

        self._build_header()

        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        conn_screen = ConnectionScreen(self.container, self)
        import_screen = SimpleImportScreen(
            self.container, self, file_kind=".DTA",
            file_extensions=(".dta",), import_fn=import_dta_file,
            dialog_filetypes=[("DTA files", "*.dta *.DTA"), ("All files", "*.*")]
        )
        self.frames = {"ConnectionScreen": conn_screen, "GroupCellImportScreen": import_screen}
        for frame in self.frames.values():
            frame.place(x=0, y=0, relwidth=1, relheight=1)

        self.show_frame("ConnectionScreen")

    def _build_header(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(header, text="\u26A1 DTA \u2192 SQL Importer", bg=BG, fg=TEXT,
                 font=FONT_TITLE).pack(side="left")
        self.status_dot = tk.Label(header, text="\u25CF", bg=BG, fg=DANGER, font=("Segoe UI", 14))
        self.status_dot.pack(side="right")
        self.status_label = tk.Label(header, text="Not connected", bg=BG, fg=TEXT_MUTED, font=FONT_SMALL)
        self.status_label.pack(side="right", padx=(0, 8))

    def set_connected_status(self, connected: bool, detail: str = ""):
        if connected:
            self.status_dot.config(fg=ACCENT)
            self.status_label.config(text=detail or "Connected")
        else:
            self.status_dot.config(fg=DANGER)
            self.status_label.config(text="Not connected")

    def show_frame(self, name):
        self.frames[name].tkraise()
        if hasattr(self.frames[name], "on_show"):
            self.frames[name].on_show()


def _populate_highlight_table(tree_frame, df, param_col, lo=None, hi=None):
    """Scrollable table of ALL columns of df. The requested parameter's whole
    column is tinted blue (header included); every other column keeps the
    default colours. If a Min/Max limit is given, the values of the requested
    column that lie inside it are highlighted yellow."""
    for child in tree_frame.winfo_children():
        child.destroy()
    cols = [str(c) for c in df.columns]
    param_col = str(param_col) if param_col is not None else None
    limited = (lo is not None or hi is not None)

    widths = []
    for i, c in enumerate(cols):
        cells = [("" if pd.isna(v) else str(v)) for v in df.iloc[:, i]]
        widths.append(min(26, max(len(c), *(len(x) for x in cells)) if cells else len(c)) + 2)

    txt = tk.Text(tree_frame, wrap="none", height=12, font=("Consolas", 9),
                  bg=PANEL, fg=TEXT, relief="flat", highlightthickness=0, cursor="arrow")
    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=txt.yview)
    hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=txt.xview)
    txt.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    txt.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    tree_frame.grid_rowconfigure(0, weight=1)
    tree_frame.grid_columnconfigure(0, weight=1)

    txt.tag_configure("hdr", font=("Consolas", 9, "bold"), background=PANEL_ALT, foreground=TEXT)
    txt.tag_configure("hdr_param", font=("Consolas", 9, "bold"), background="#3b82c4", foreground="#ffffff")
    txt.tag_configure("pcol", background="#cfe6fa", foreground="#10202e")
    txt.tag_configure("inlim", background="#f5e642", foreground="#2a2410")
    txt.tag_raise("inlim")

    def cell(x, w):
        return x[:w - 2].ljust(w)

    for c, w in zip(cols, widths):
        txt.insert("end", cell(c, w), "hdr_param" if c == param_col else "hdr")
    txt.insert("end", "\n")

    pidx = cols.index(param_col) if param_col in cols else None
    for row in df.itertuples(index=False):
        for i, (v, w) in enumerate(zip(row, widths)):
            tag = ()
            if param_col is None and limited:
                try:
                    num = float(v)
                    if (lo is None or num >= lo) and (hi is None or num <= hi):
                        tag = ("inlim",)
                except (TypeError, ValueError):
                    pass
            if i == pidx:
                tag = ("pcol",)
                if limited:
                    try:
                        num = float(v)
                        if ((lo is None or num >= lo) and (hi is None or num <= hi)):
                            tag = ("inlim",)
                    except (TypeError, ValueError):
                        pass
            txt.insert("end", cell("" if pd.isna(v) else str(v), w), tag)
        txt.insert("end", "\n")
    txt.config(state="disabled")
    return txt


def _populate_treeview_from_df(tree_frame, df, max_rows=500, highlight_col=None,
                                highlight_lo=None, highlight_hi=None):
    """Build (or rebuild) a scrollable Treeview inside tree_frame showing
    df's columns/rows (capped at max_rows for performance).

    If highlight_col is given, every row whose value in that column falls
    inside [highlight_lo, highlight_hi] (either bound may be None, meaning
    unbounded on that side) is shown with a yellow background; every other
    row keeps the normal look, so only the values inside the typed Min/Max
    stand out."""
    for child in tree_frame.winfo_children():
        child.destroy()

    cols = [str(c) for c in df.columns]
    tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=14)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=110, anchor="w", stretch=False)

    do_highlight = (highlight_col in cols) and (highlight_lo is not None or highlight_hi is not None)
    if do_highlight:
        tree.tag_configure("in_range", background="#f5e642", foreground="#2a2410")
        hcol_idx = cols.index(highlight_col)

    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    tree_frame.grid_rowconfigure(0, weight=1)
    tree_frame.grid_columnconfigure(0, weight=1)

    for i, row in enumerate(df.itertuples(index=False)):
        if i >= max_rows:
            break
        values = [("" if pd.isna(v) else str(v)) for v in row]
        tags = ()
        if do_highlight:
            raw = row[hcol_idx]
            try:
                num = float(raw)
                if ((highlight_lo is None or num >= highlight_lo)
                        and (highlight_hi is None or num <= highlight_hi)):
                    tags = ("in_range",)
            except (TypeError, ValueError):
                pass
        tree.insert("", "end", values=values, tags=tags)

    if len(df) > max_rows:
        note = ttk.Label(tree_frame, text=f"Showing first {max_rows} of {len(df)} rows.",
                          style="Panel.TLabel", foreground=TEXT_MUTED)
        note.grid(row=2, column=0, columnspan=2, sticky="w", pady=(4, 0))

    return tree


class CoordBanner(tk.Frame):
    """Big, eye-catching coordinate read-out shown above every graph: a coloured
    border, a large sign (\U0001F3AF on a data point, \u271B for the cursor) and large text.
    Accepts the same config(text=, fg=, bg=) calls the old plain label did."""

    def __init__(self, parent, text="", **_kw):
        super().__init__(parent, bg=PANEL_ALT, highlightthickness=3,
                         highlightbackground=ACCENT, highlightcolor=ACCENT)
        self._icon = tk.Label(self, text="\U0001F5B1", bg=PANEL_ALT, fg=TEXT_MUTED,
                              font=("Segoe UI Emoji", 20), padx=10)
        self._icon.pack(side="left")
        self._lbl = tk.Label(self, text=text, anchor="w", bg=PANEL_ALT, fg=TEXT_MUTED,
                             font=("Consolas", 15, "bold"), padx=6, pady=10)
        self._lbl.pack(side="left", fill="x", expand=True)

    def configure(self, cnf=None, **kw):
        if not hasattr(self, "_lbl"):
            return super().configure(cnf, **kw)
        text, fg, bg = kw.pop("text", None), kw.pop("fg", None), kw.pop("bg", None)
        if text is not None:
            self._lbl.config(text=text)
            sign = "\U0001F3AF" if text.startswith("ON A DATA POINT") else (
                "\u271B" if text.startswith("CURSOR") else "\U0001F5B1")
            self._icon.config(text=sign)
        if fg is not None:
            self._lbl.config(fg=fg)
            self._icon.config(fg=fg)
        if bg is not None:
            self._lbl.config(bg=bg)
            self._icon.config(bg=bg)
            super().configure(bg=bg, highlightbackground=("#f59e0b" if bg == "#fde047" else ACCENT))
        return super().configure(cnf, **kw) if (kw or cnf) else None

    config = configure


def _dp_make_table(parent, columns, height=12, selectmode="browse"):
    """Headed, click-to-sort list (Treeview) shared by the Data Processing steps.
    columns = [(id, heading, width, anchor, stretch), ...]"""
    box = tk.Frame(parent, bg=PANEL)
    box.pack(fill="both", expand=True)
    tree = ttk.Treeview(box, columns=[c[0] for c in columns], show="headings",
                        selectmode=selectmode, height=height)
    sort_state = {"col": None, "rev": False}

    def sort_by(cid):
        rev = (not sort_state["rev"]) if sort_state["col"] == cid else False
        sort_state.update(col=cid, rev=rev)
        rows = [(tree.set(i, cid), i) for i in tree.get_children("")]
        rows.sort(key=lambda r: _natural_key(r[0]), reverse=rev)
        for pos, (_v, i) in enumerate(rows):
            tree.move(i, "", pos)
            tree.item(i, tags=(("odd",) if pos % 2 else ()))
        for c in columns:
            mark = ((" \u25BC" if rev else " \u25B2") if c[0] == cid else "")
            tree.heading(c[0], text=c[1] + mark)

    for cid, head, width, anc, stretch in columns:
        tree.heading(cid, text=head, anchor=("w" if anc == "w" else "center"),
                     command=lambda c=cid: sort_by(c))
        tree.column(cid, width=width, anchor=anc, stretch=stretch)
    vsb = ttk.Scrollbar(box, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    tree.pack(side="left", fill="both", expand=True)
    tree.tag_configure("odd", background=PANEL_ALT)
    return tree


_CELL_FILE_COLS = [("file", "File", 260, "w", True), ("kind", "Kind", 90, "center", False),
                   ("soc", "SOC", 60, "center", False), ("dim", "Dimension", 90, "center", False),
                   ("nc", "Nominal Capacity", 135, "center", False), ("noc", "Cycles", 65, "center", False),
                   ("bd", "Bought", 95, "center", False), ("mod", "Date Created", 125, "center", False)]


def make_cell_files_table(parent, height=5):
    """Neat, sortable table (instead of a plain text list) for 'Files already in this cell'."""
    holder = tk.Frame(parent, bg=PANEL)
    holder.pack(fill="x", pady=(2, 6))
    tree = _dp_make_table(holder, _CELL_FILE_COLS, height=height, selectmode="extended")
    tree.tag_configure("empty", foreground=TEXT_MUTED)
    enable_shift_arrow_select(tree)
    return tree


def fill_cell_files_table(tree, folder, filenames):
    """Fill the table; row id = index into `filenames` (so selection maps back to a file)."""
    tree.delete(*tree.get_children())
    if not filenames:
        tree.insert("", "end", iid="empty", tags=("empty",),
                    values=("No files imported into this cell yet", "", "", "", "", "", "", ""))
        return
    for i, f in enumerate(filenames):
        p = parse_data_filename(f)
        is_imp = bool(p["soc"]) or detect_file_kind(p["name"]) == KIND_IMPEDANCE
        tree.insert("", "end", iid=str(i), tags=(("odd",) if i % 2 else ()), values=(
            p["name"],
            KIND_IMPEDANCE if is_imp else KIND_TIME,
            (p["soc"] + " %") if p["soc"] else "\u2014",
            p["dim"] or "\u2014", p["nc"] or "\u2014", p["noc"] or "\u2014", p["bd"] or "\u2014",
            file_modified_text(os.path.join(folder, f))))


def selected_file_indices(tree):
    return sorted(int(i) for i in tree.selection() if str(i).isdigit())


def add_hover_hint_button(parent, text_, command, hint, style="Accent.TButton", bg=None):
    """Button whose explanation is hidden until the mouse is over it: a small
    dot appears on the button and the hint text shows next to it."""
    bg = bg or BG
    row = tk.Frame(parent, bg=bg)
    btn = ttk.Button(row, text=text_, style=style, command=command)
    btn.pack(side="left")
    dot = tk.Label(row, text="\u25CF", bg=ACCENT_DARK, fg="#fde047", font=("Segoe UI", 8),
                   bd=0, padx=0, pady=0)
    hint_lbl = tk.Label(row, text=hint, bg=bg, fg=TEXT_MUTED, font=FONT_SMALL)

    def inside():
        try:
            px, py = row.winfo_pointerxy()
            x0, y0 = btn.winfo_rootx(), btn.winfo_rooty()
            return x0 <= px < x0 + btn.winfo_width() and y0 <= py < y0 + btn.winfo_height()
        except tk.TclError:
            return False

    def show(_e=None):
        if not hint_lbl.winfo_manager():
            hint_lbl.pack(side="left", padx=(12, 0))

    def hide(_e=None):
        if inside():
            return
        dot.place_forget()
        hint_lbl.pack_forget()

    for w in (btn, dot):
        w.bind("<Enter>", show, add="+")
        w.bind("<Leave>", lambda e: row.after(40, hide), add="+")
    return row


class DPExplorerScreen(ttk.Frame):
    """Data Processing - EVERY Group, Cell and File in one expandable tree."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app
        self._model = []
        self._opened = set()
        self._conn_id = None
        self._yview = 0.0

        ttk.Label(self, text="\U0001F5C2 Data Explorer \u2014 all Groups, Cells & Files in one window",
                  style="Title.TLabel", font=FONT_BOLD).pack(anchor="w", pady=(0, 4))

        panel = tk.Frame(self, bg=PANEL, padx=16, pady=16)
        panel.pack(fill="both", expand=True)
        bar = tk.Frame(panel, bg=PANEL)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Button(bar, text="\u25BE Expand all", style="Ghost.TButton",
                   command=lambda: self._set_open(True)).pack(side="left")
        ttk.Button(bar, text="\u25B8 Collapse all", style="Ghost.TButton",
                   command=lambda: self._set_open(False)).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="\u21BB Refresh", style="Ghost.TButton",
                   command=self.refresh).pack(side="left", padx=(6, 0))
        self.filter_var = tk.StringVar()
        ttk.Entry(bar, textvariable=self.filter_var, width=26, font=FONT).pack(side="right")
        tk.Label(bar, text="\U0001F50D Filter:", bg=PANEL, fg=TEXT, font=FONT).pack(side="right", padx=(0, 6))
        self.filter_var.trace_add("write", lambda *_: self._fill())

        box = tk.Frame(panel, bg=PANEL)
        box.pack(fill="both", expand=True)
        cols = ("dim", "nc", "noc", "bd", "soc", "mod")
        heads = {"dim": ("Dimension", 100), "nc": ("Nominal Capacity", 130), "noc": ("No. of Cycles", 110),
                 "bd": ("Bought Date", 120), "soc": ("SOC", 70), "mod": ("Date Created", 135)}
        self.tree = ttk.Treeview(box, columns=cols, show="tree headings", selectmode="extended", height=16)
        self.tree.heading("#0", text="Group  /  Cell  /  File", anchor="w")
        self.tree.column("#0", width=460, stretch=True)
        for c in cols:
            self.tree.heading(c, text=heads[c][0], anchor="center")
            self.tree.column(c, width=heads[c][1], anchor="center", stretch=False)
        vsb = ttk.Scrollbar(box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.tag_configure("group", foreground=ACCENT)
        self.tree.tag_configure("cell", foreground=TEXT)
        self.tree.tag_configure("file", foreground=TEXT_MUTED)
        self.tree.tag_configure("opened", background="#fde047", foreground="#111827")
        self.tree.bind("<Double-1>", self._on_double)

        self.count_label = ttk.Label(panel, text="", style="Muted.TLabel")
        self.count_label.pack(anchor="w", pady=(8, 0))

        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(fill="x", pady=(16, 0))
        ttk.Button(btn_row, text="View Complete Data", style="Accent.TButton",
                   command=lambda: self.proceed("complete")).pack(side="left")
        ttk.Button(btn_row, text="View Selected Columns", style="Accent.TButton",
                   command=lambda: self.proceed("selected")).pack(side="left", padx=(10, 0))
        ttk.Button(btn_row, text="\U0001F4CA Transfer to Data Visualization", style="Accent.TButton",
                   command=self.transfer_to_viz).pack(side="left", padx=(10, 0))
        ttk.Label(btn_row, text="  Tip: double-click a file to open it.", style="Muted.TLabel").pack(side="left")

    def on_show(self):
        """Only (re)load on the first visit or after a reconnect; coming back from the
        data view keeps the tree exactly as it was (expanded rows, scroll position)."""
        if not self._model or self._conn_id != id(self.app.engine_root):
            self._conn_id = id(self.app.engine_root)
            self._opened.clear()
            self.refresh(initial=True)
            return
        self.tree.selection_set(())
        self.after_idle(lambda: self.tree.yview_moveto(self._yview))

    def refresh(self, initial=False):
        model = []
        try:
            groups = list_groups_from_db(self.app.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not list groups:\n{exc}")
            return
        for g in groups:
            gmeta = load_group_meta(g) or {}
            cells = []
            for c in list_cells(g):
                cmeta = load_cell_meta(g, c) or {}
                files = sorted(list_cell_files(g, c, extensions=(".xlsx", ".xls", ".dta")),
                               key=lambda f: _natural_key(parse_data_filename(f)["name"]))
                cells.append((c, cmeta, [(f, parse_data_filename(f)) for f in files]))
            model.append((g, gmeta, cells))
        self._model = model
        self._fill(collapse=initial)

    def _fill(self, collapse=False):
        q = self.filter_var.get().strip().lower()
        was_open = set() if collapse else {i for i in self._all_nodes() if self.tree.item(i, "open")}
        keep_y = self.tree.yview()[0]
        self.tree.delete(*self.tree.get_children())
        n_g = n_c = n_f = 0
        for g, gmeta, cells in self._model:
            g_text = short_group(g)
            sub = " / ".join(str(gmeta[k]) for k in ("chemistry", "format") if gmeta.get(k))
            g_items = []
            for c, cmeta, files in cells:
                c_text = short_cell(c)
                f_items = []
                for f, pf in files:
                    mod_txt = file_modified_text(os.path.join(cell_dir(g, c), f))
                    hay = f"{g_text} {c_text} {pf['name']} {pf['dim']} {pf['nc']} {pf['noc']} {pf['bd']} {pf['soc']} {mod_txt}".lower()
                    if not q or q in hay:
                        f_items.append((f, pf))
                if q and not f_items and q not in f"{g_text} {c_text}".lower():
                    continue
                g_items.append((c, cmeta, files if (q and not f_items) else f_items, len(files)))
            if q and not g_items and q not in g_text.lower():
                continue
            n_g += 1
            gid = f"g|{g}"
            self.tree.insert("", "end", iid=gid, text=f"  {g_text}" + (f"  \u2014  {sub}" if sub else "")
                             + f"   ({len(cells)} cell{'s' if len(cells) != 1 else ''})",
                             values=(gmeta.get("dimension", ""), gmeta.get("nominal_capacity", ""), "", "", "", ""),
                             tags=("group",), open=(gid in was_open) or bool(q))
            for c, cmeta, f_items, total in g_items:
                n_c += 1
                cid = f"c|{g}|{c}"
                self.tree.insert(gid, "end", iid=cid, text=f"  {short_cell(c)}   ({total} file{'s' if total != 1 else ''})",
                                 values=("", "", cmeta.get("cycles", ""), cmeta.get("bought_date", ""), "", ""),
                                 tags=("cell",), open=(cid in was_open) or bool(q))
                for f, pf in f_items:
                    n_f += 1
                    self.tree.insert(cid, "end", iid=f"f|{g}|{c}|{f}", text=f"  {pf['name']}",
                                     values=(pf["dim"] or "-", pf["nc"] or "-", pf["noc"] or "-", pf["bd"] or "-",
                                             (pf["soc"] + "%") if pf["soc"] else "-",
                                             file_modified_text(os.path.join(cell_dir(g, c), f))),
                                     tags=(("opened",) if f"f|{g}|{c}|{f}" in self._opened else ("file",)))
        self.after_idle(lambda: self.tree.yview_moveto(keep_y))
        self.count_label.config(text=f"{n_g} group(s)  \u2022  {n_c} cell(s)  \u2022  {n_f} file(s) shown")

    def _all_nodes(self):
        out = []
        for g in self.tree.get_children():
            out.append(g)
            for c in self.tree.get_children(g):
                out.append(c)
        return out

    def _set_open(self, state):
        for node in self._all_nodes():
            if node.startswith("g|") or node.startswith("c|"):
                self.tree.item(node, open=state)

    def _files_of(self, iid):
        """Every file iid under a group / cell row (or the file itself)."""
        if iid.startswith("f|"):
            return [iid]
        out = []
        for ch in self.tree.get_children(iid):
            out.extend(self._files_of(ch))
        return out

    def _selected_files(self):
        seen, out = set(), []
        for iid in self.tree.selection():
            for f in self._files_of(iid):
                if f not in seen:
                    seen.add(f)
                    out.append(f)
        return out

    def transfer_to_viz(self):
        picked = self._selected_files()
        if len(picked) != 1:
            messagebox.showwarning(
                "Select one file",
                "Select exactly ONE file (its group and cell come with it) to transfer it "
                "to Data Visualization.")
            return
        _k, g, c, f = picked[0].split("|", 3)
        self.app.transfer_to_visualization(g, c, f)

    def _on_double(self, event):
        iid = self.tree.identify_row(event.y)
        if iid and iid.startswith("f|"):
            self.tree.selection_set(iid)
            self.proceed("complete")

    def proceed(self, mode):
        picked = self._selected_files()
        if not picked:
            messagebox.showwarning("Nothing selected", "Select at least one file (or a cell / group) first.")
            return
        paths, groups, cells = [], set(), set()
        for iid in picked:
            _k, g, c, f = iid.split("|", 3)
            paths.append(os.path.join(cell_dir(g, c), f))
            groups.add(g)
            cells.add(c)
        self._yview = self.tree.yview()[0]
        for old in self._opened:
            if self.tree.exists(old):
                self.tree.item(old, tags=("file",))
        self._opened = set(picked)
        for iid in self._opened:
            if self.tree.exists(iid):
                self.tree.item(iid, tags=("opened",))
        self.app.selected_files = paths
        self.app.selected_group = next(iter(groups)) if len(groups) == 1 else "multiple groups"
        self.app.selected_cell = next(iter(cells)) if len(cells) == 1 else "multiple cells"
        self.app.data_mode = mode
        self.app.goto("DataView")


class DPGroupSelectScreen(ttk.Frame):
    """Data Processing - Step: pick a Group."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app

        add_hover_hint_button(
            self, "\U0001F52E Predict a Point (Interpolation)",
            lambda: PredictPointDialog(self, self.app),
            "e.g. you have 300 points and want the estimated value at point 700"
        ).pack(fill="x", pady=(0, 14))
        add_hover_hint_button(
            self, "\U0001F5C2 Data Explorer \u2014 all Groups, Cells & Files",
            lambda: self.app.goto("Explorer"),
            "see everything in one expandable window and open files directly"
        ).pack(fill="x", pady=(0, 14))

        ttk.Label(self, text="Step \u2014 Choose a Group", style="Title.TLabel",
                  font=FONT_BOLD).pack(anchor="w", pady=(0, 4))
        ttk.Frame(self, height=12).pack(fill="x")

        panel = tk.Frame(self, bg=PANEL, padx=16, pady=16)
        panel.pack(fill="both", expand=True)

        ttk.Label(panel, text="Groups", style="Panel.TLabel", font=FONT_BOLD).pack(anchor="w", pady=(0, 8))

        self.group_list = _dp_make_table(panel, [
            ("grp", "Group", 90, "w", False), ("no", "No.", 60, "center", False),
            ("chem", "Chemistry", 160, "w", True), ("fmt", "Format", 130, "w", True),
            ("dim", "Dimension", 130, "center", True),
            ("cap", "Nominal Capacity (Ah)", 160, "center", False),
            ("cells", "Cells", 70, "center", False)])
        self.group_list.bind("<Double-Button-1>", self.on_pick)
        self.group_list.bind("<Return>", self.on_pick)

        self.no_groups_label = ttk.Label(panel, text="No groups found on this server.",
                                          style="Panel.TLabel", foreground=TEXT_MUTED)

        btn_row = tk.Frame(panel, bg=PANEL)
        btn_row.pack(fill="x", pady=(10, 0))
        ttk.Button(btn_row, text="\u21BB Refresh", style="Ghost.TButton",
                   command=self.refresh).pack(side="left")
        ttk.Button(btn_row, text="Open selected group \u25B6", style="Accent.TButton",
                   command=self.on_pick).pack(side="right")

    def on_show(self):
        self.refresh()

    def refresh(self):
        self.group_list.delete(*self.group_list.get_children())
        self.no_groups_label.pack_forget()
        try:
            groups = list_groups_from_db(self.app.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not list groups:\n{exc}")
            return
        if not groups:
            self.no_groups_label.pack(anchor="w", pady=(8, 0))
        for pos, g in enumerate(groups):
            meta = load_group_meta(g) or {}
            try:
                n = int(g[1:])
            except ValueError:
                n = "-"
            try:
                n_cells = len(list_cells(g))
            except Exception:
                n_cells = "-"
            self.group_list.insert(
                "", "end", iid=g, tags=(("odd",) if pos % 2 else ()),
                values=(short_group(g), n, meta.get("chemistry", "-"), meta.get("format", "-"),
                        meta.get("dimension", "-"), meta.get("nominal_capacity", "-"), n_cells))

    def on_pick(self, event=None):
        sel = self.group_list.selection()
        if not sel:
            messagebox.showwarning("No group selected", "Select a group first.")
            return
        db_name = sel[0]
        self.app.selected_group = db_name
        self.app.selected_cell = ""
        self.app.goto("CellSelect")


class PredictPointDialog(tk.Toplevel):
    """Single-window predictor: Group, Cell, curve File and Parameter are
    all pickable at once (each dropdown cascades into the next as it's
    changed), a target point number is typed in, and Calculate shows the
    estimate. The left side always lists the actual point-by-point data
    (Point # | Value) for whichever parameter is selected, so the numbers
    behind the estimate are visible the whole time. Only curve data is
    offered - "Header" sheets, and any file with no curve data at all, are
    left out entirely. The method is fixed to linear interpolation /
    extrapolation - there's no method choice to make."""

    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.title("Predict a Point (Interpolation)")
        self.configure(bg=PANEL)
        self.geometry("980x620")
        self.minsize(860, 520)
        self.transient(master.winfo_toplevel())
        self.grab_set()

        self._file_curve_cache = {}
        self._all_cells_cache = {}

        top = ttk.Frame(self, style="Panel.TFrame", padding=(16, 16, 16, 8))
        top.pack(fill="x")
        for _c in range(4):
            top.grid_columnconfigure(_c, weight=1, uniform="pick")

        for _c, _t in enumerate(("Group", "Cell", "File", "Parameter")):
            ttk.Label(top, text=_t, style="Panel.TLabel", font=FONT_BOLD).grid(
                row=0, column=_c, sticky="w", padx=(0 if _c == 0 else 6, 6), pady=(0, 4))

        self.group_var = tk.StringVar()
        self.group_combo = PickerField(top, self.group_var, kind="group", bg=PANEL,
                                       locked_hint="No groups found")
        self.group_combo.grid(row=1, column=0, sticky="nsew", padx=(0, 6))

        self.cell_var = tk.StringVar()
        self.cell_combo = PickerField(top, self.cell_var, kind="cell", bg=PANEL,
                                      context=lambda: self.group_var.get(),
                                      locked_hint="Choose a group first")
        self.cell_combo.grid(row=1, column=1, sticky="nsew", padx=6)

        self.file_var = tk.StringVar()
        self.file_combo = PickerField(
            top, self.file_var, kind="file", bg=PANEL,
            context=lambda: (cell_dir(self.group_var.get(), self.cell_var.get())
                             if self.group_var.get() and self.cell_var.get() else ""),
            locked_hint="Choose a cell first")
        self.file_combo.grid(row=1, column=2, sticky="nsew", padx=6)

        self.param_var = tk.StringVar()
        self.param_combo = ttk.Combobox(top, textvariable=self.param_var, state="readonly", width=20)
        self.param_combo.grid(row=1, column=3, sticky="new", padx=(6, 0))

        self.status_label = ttk.Label(top, text="", style="Muted.TLabel")
        self.status_label.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))

        target_row = ttk.Frame(self, style="Panel.TFrame", padding=(16, 0, 16, 12))
        target_row.pack(fill="x")
        ttk.Label(target_row, text="Target point #:", style="Panel.TLabel").pack(side="left", padx=(0, 6))
        self.target_var = tk.StringVar()
        ttk.Entry(target_row, textvariable=self.target_var, width=12).pack(side="left", padx=(0, 12))
        ttk.Button(target_row, text="Calculate Estimate", style="Accent.TButton",
                   command=self._calculate).pack(side="left")
        ttk.Label(target_row,
                  text="  (inside your data range = interpolation, beyond it = extrapolation)",
                  style="Muted.TLabel").pack(side="left")

        bottom = ttk.Frame(self, style="Panel.TFrame", padding=(16, 0, 16, 16))
        bottom.pack(fill="both", expand=True)

        left = tk.Frame(bottom, bg=PANEL_ALT)
        left.pack(side="left", fill="both", expand=False, padx=(0, 12))
        ttk.Label(left, text="Point-by-point data", style="Panel.TLabel", font=FONT_BOLD).pack(
            anchor="w", padx=8, pady=(8, 4))
        table_frame = tk.Frame(left, bg=PANEL_ALT)
        table_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.data_tree = ttk.Treeview(table_frame, columns=("point", "value"),
                                       show="headings", height=18)
        self.data_tree.heading("point", text="Point #")
        self.data_tree.heading("value", text="Value")
        self.data_tree.column("point", width=80, anchor="center")
        self.data_tree.column("value", width=110, anchor="center")
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.data_tree.yview)
        self.data_tree.configure(yscrollcommand=vsb.set)
        self.data_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="left", fill="y")

        self.right = tk.Frame(bottom, bg=BG)
        self.right.pack(side="left", fill="both", expand=True)
        self.result_frame = ttk.Frame(self.right, style="Panel.TFrame")
        self.result_frame.pack(fill="both", expand=True)
        ttk.Label(self.result_frame, text="Pick a group, cell, file and parameter above, "
                                           "then enter a target point and Calculate.",
                  style="Panel.TLabel", foreground=TEXT_MUTED,
                  wraplength=380, justify="left").pack(anchor="w", padx=8, pady=8)

        self.group_combo.bind("<<ComboboxSelected>>", self._on_group_change)
        self.cell_combo.bind("<<ComboboxSelected>>", self._on_cell_change)
        self.file_combo.bind("<<ComboboxSelected>>", self._on_file_change)
        self.param_combo.bind("<<ComboboxSelected>>", self._on_param_change)

        self._load_groups()


    def _load_groups(self):
        try:
            groups = list_groups_from_db(self.app.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not list groups:\n{exc}", parent=self)
            groups = []
        self.group_combo["values"] = groups
        if groups:
            self.group_var.set(groups[0])
            self._on_group_change()

    def _on_group_change(self, event=None):
        group = self.group_var.get()
        cells = list_cells(group) if group else []
        self.cell_combo["values"] = cells
        self.cell_var.set(cells[0] if cells else "")
        self._on_cell_change()

    def _on_cell_change(self, event=None):
        group, cell = self.group_var.get(), self.cell_var.get()
        self._file_curve_cache = {}
        self.file_combo["values"] = []
        self.file_var.set("")
        if not (group and cell):
            self._on_file_change()
            return
        all_files = list_cell_files(group, cell, extensions=(".xlsx", ".xls", ".dta"))
        cdir = cell_dir(group, cell)
        for fname in all_files:
            try:
                dataframes = load_dataframes_from_cell_file(os.path.join(cdir, fname))
            except Exception:
                continue
            curve_sheets = self._curve_sheets_of(dataframes)
            if curve_sheets:
                self._file_curve_cache[fname] = curve_sheets
        files = list(self._file_curve_cache.keys())
        self.file_combo["values"] = files
        self.file_var.set(files[0] if files else "")
        if not files:
            self.status_label.config(text="No curve data found in this cell's files.")
        else:
            self.status_label.config(text="")
        self._on_file_change()

    @staticmethod
    def _curve_sheets_of(dataframes):
        """From a {sheet_name: df} dict, return only the sheets that hold
        curve data - never the 'Header' sheet, and never an empty sheet."""
        out = {}
        for name, df in (dataframes or {}).items():
            if df is None or df.empty:
                continue
            if "header" in name.lower():
                continue
            if "curve" not in name.lower():
                continue
            out[name] = df
        return out

    def _current_curve_df(self):
        """Combine every curve sheet of the current file column-wise (most
        files only have one anyway) so every numeric parameter across all
        of that file's curve sheets shows up in the Parameter dropdown."""
        fname = self.file_var.get()
        sheets = self._file_curve_cache.get(fname, {})
        if not sheets:
            return None
        if len(sheets) == 1:
            return next(iter(sheets.values()))
        return pd.concat(sheets.values(), axis=1)

    def _on_file_change(self, event=None):
        df = self._current_curve_df()
        cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])] if df is not None else []
        self.param_combo["values"] = cols
        self.param_var.set(cols[0] if cols else "")
        self._on_param_change()

    def _on_param_change(self, event=None):
        for row in self.data_tree.get_children():
            self.data_tree.delete(row)
        df = self._current_curve_df()
        col = self.param_var.get()
        if df is None or not col:
            return
        y = df[col].dropna().to_numpy(dtype=float)
        for i, v in enumerate(y, start=1):
            self.data_tree.insert("", "end", values=(i, f"{v:g}"))


    def _calculate(self):
        for w in self.result_frame.winfo_children():
            w.destroy()
        try:
            df = self._current_curve_df()
            col = self.param_var.get()
            if df is None or not col:
                raise ValueError("Pick a group, cell, file and parameter first.")
            y = df[col].dropna().to_numpy(dtype=float)
            if len(y) < 2:
                raise ValueError("Need at least 2 data points to estimate from.")
            x = np.arange(1, len(y) + 1, dtype=float)
            target = float(self.target_var.get())

            from scipy.interpolate import interp1d
            f = interp1d(x, y, kind="linear", fill_value="extrapolate", bounds_error=False)
            predicted = float(f(target))
            in_range = x.min() <= target <= x.max()
            verdict = "within" if in_range else "beyond"

            ttk.Label(self.result_frame, text=f"Estimated {col} at point {target:g}:",
                      style="Panel.TLabel", font=FONT_BOLD).pack(anchor="w", padx=8, pady=(8, 0))
            ttk.Label(self.result_frame, text=f"{predicted:,.6g}",
                      style="Panel.TLabel", font=("Segoe UI", 22, "bold"),
                      foreground=ACCENT).pack(anchor="w", padx=8, pady=(2, 4))
            ttk.Label(self.result_frame,
                      text=f"({verdict} your existing {len(y)} points, linear interpolation)",
                      style="Muted.TLabel").pack(anchor="w", padx=8, pady=(0, 10))

            from matplotlib.figure import Figure
            fig = Figure(figsize=(5.4, 3.4), dpi=100)
            ax = fig.add_subplot(111)
            fig.patch.set_facecolor(PANEL)
            ax.set_facecolor(PANEL_ALT)
            ax.plot(x, y, "o-", color=ACCENT, markersize=3, linewidth=1.4, label=col)
            ax.scatter([target], [predicted], color="#e6194B", zorder=5, s=70,
                       marker="*", label="Estimate")
            ax.set_xlabel("Point #", color=TEXT)
            ax.set_ylabel(col, color=TEXT)
            ax.tick_params(colors=TEXT, labelsize=8)
            for spine in ax.spines.values():
                spine.set_edgecolor(TEXT_MUTED)
            ax.legend(fontsize=8, facecolor=PANEL_ALT, edgecolor=TEXT_MUTED, labelcolor=TEXT)
            ax.grid(True, alpha=0.3)
            fig.tight_layout()

            canvas_frame = tk.Frame(self.result_frame, bg=BG)
            canvas_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
            fig_canvas = FigureCanvasTkAgg(fig, master=canvas_frame)
            fig_canvas.draw()
            fig_canvas.get_tk_widget().pack(fill="both", expand=True)

            nearest_idx = int(round(target))
            for row_id in self.data_tree.get_children():
                vals = self.data_tree.item(row_id, "values")
                if vals and int(vals[0]) == nearest_idx:
                    self.data_tree.selection_set(row_id)
                    self.data_tree.see(row_id)
                    break

        except ValueError as ve:
            ttk.Label(self.result_frame, text=f"Please check your inputs: {ve}",
                      style="Panel.TLabel", foreground=DANGER).pack(anchor="w", padx=8, pady=8)
        except Exception as exc:
            ttk.Label(self.result_frame, text=f"Couldn't calculate an estimate: {exc}",
                      style="Panel.TLabel", foreground=DANGER).pack(anchor="w", padx=8, pady=8)


class DPCellSelectScreen(ttk.Frame):
    """Data Processing - Step: pick a Cell inside the chosen Group."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app

        self.title_label = ttk.Label(self, text="", style="Title.TLabel", font=FONT_BOLD)
        self.title_label.pack(anchor="w", pady=(0, 4))
        ttk.Label(self, text="Pick which cell's data you'd like to look at.",
                  style="TLabel", foreground=TEXT_MUTED).pack(anchor="w", pady=(0, 16))

        panel = tk.Frame(self, bg=PANEL, padx=16, pady=16)
        panel.pack(fill="both", expand=True)

        ttk.Label(panel, text="Cells", style="Panel.TLabel", font=FONT_BOLD).pack(anchor="w", pady=(0, 8))

        self.cell_list = _dp_make_table(panel, [
            ("cell", "Cell", 90, "w", False), ("no", "No.", 60, "center", False),
            ("bd", "Bought Date", 160, "center", True),
            ("cyc", "No. of Cycles", 130, "center", True),
            ("files", "Files", 80, "center", False)])
        self.cell_list.bind("<Double-Button-1>", self.on_pick)
        self.cell_list.bind("<Return>", self.on_pick)

        self.no_cells_label = ttk.Label(panel, text="No cells found in this group.",
                                         style="Panel.TLabel", foreground=TEXT_MUTED)

        btn_row = tk.Frame(panel, bg=PANEL)
        btn_row.pack(fill="x", pady=(10, 0))
        ttk.Button(btn_row, text="\u21BB Refresh", style="Ghost.TButton",
                   command=self.refresh).pack(side="left")
        ttk.Button(btn_row, text="Open selected cell \u25B6", style="Accent.TButton",
                   command=self.on_pick).pack(side="right")

    def on_show(self):
        self.title_label.config(text=f"Step \u2014 Choose a Cell in {short_group(self.app.selected_group)}")
        self.refresh()

    def refresh(self):
        self.cell_list.delete(*self.cell_list.get_children())
        self.no_cells_label.pack_forget()
        db_name = self.app.selected_group
        cells = list_cells(db_name)
        if not cells:
            self.no_cells_label.pack(anchor="w", pady=(8, 0))
        for pos, c in enumerate(cells):
            meta = load_cell_meta(db_name, c) or {}
            n = parse_cell_number(c)
            try:
                n_files = len(list_cell_files(db_name, c, extensions=(".xlsx", ".xls", ".dta")))
            except Exception:
                n_files = "-"
            self.cell_list.insert(
                "", "end", iid=c, tags=(("odd",) if pos % 2 else ()),
                values=(short_cell(c), n if n is not None else "-", meta.get("bought_date", "-"),
                        meta.get("cycles", "-"), n_files))

    def on_pick(self, event=None):
        sel = self.cell_list.selection()
        if not sel:
            messagebox.showwarning("No cell selected", "Select a cell first.")
            return
        cell_name = sel[0]
        self.app.selected_cell = cell_name
        self.app.goto("ModeSelect")


class DPModeSelectScreen(ttk.Frame):
    """Data Processing - Step: choose file(s) in the cell, then Complete
    Data vs Selected Data."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app

        self.title_label = ttk.Label(self, text="", style="Title.TLabel", font=FONT_BOLD)
        self.title_label.pack(anchor="w", pady=(0, 4))
        ttk.Label(self, text="Select one or more files, then choose how to view them.",
                  style="TLabel", foreground=TEXT_MUTED).pack(anchor="w", pady=(0, 16))

        panel = tk.Frame(self, bg=PANEL, padx=16, pady=16)
        panel.pack(fill="both", expand=True)

        ttk.Label(panel, text="Files in this cell", style="Panel.TLabel",
                  font=FONT_BOLD).pack(anchor="w", pady=(0, 8))

        cols = ("file", "dim", "nc", "noc", "bd", "soc", "mod")
        heads = {"file": ("File", 300, "w"), "dim": ("Dimension", 100, "center"),
                 "nc": ("Nominal Capacity", 130, "center"), "noc": ("No. of Cycles", 110, "center"),
                 "bd": ("Bought Date", 120, "center"), "soc": ("SOC", 80, "center"),
                 "mod": ("Date Created", 135, "center")}
        table_box = tk.Frame(panel, bg=PANEL)
        table_box.pack(fill="both", expand=True)
        table_box.destroy()
        self.file_list = _dp_make_table(panel, [(c, heads[c][0], heads[c][1], heads[c][2], c == "file")
                                                for c in cols], selectmode="extended")
        enable_shift_arrow_select(self.file_list)

        self.no_files_label = ttk.Label(panel, text="No files found in this cell.",
                                         style="Panel.TLabel", foreground=TEXT_MUTED)

        ttk.Button(panel, text="\u21BB Refresh", style="Ghost.TButton",
                   command=self.refresh).pack(anchor="w", pady=(10, 0))

        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(fill="x", pady=(16, 0))
        ttk.Button(btn_row, text="View Complete Data", style="Accent.TButton",
                   command=lambda: self.proceed("complete")).pack(side="left")
        ttk.Button(btn_row, text="View Selected Columns", style="Accent.TButton",
                   command=lambda: self.proceed("selected")).pack(side="left", padx=(10, 0))
        ttk.Button(btn_row, text="\U0001F4CA Transfer to Data Visualization", style="Accent.TButton",
                   command=self.transfer_to_viz).pack(side="left", padx=(10, 0))

    def transfer_to_viz(self):
        sel = sorted(int(i) for i in self.file_list.selection())
        if len(sel) != 1:
            messagebox.showwarning("Select one file",
                                   "Select exactly ONE file to transfer it to Data Visualization.")
            return
        self.app.transfer_to_visualization(self.app.selected_group, self.app.selected_cell,
                                           self._file_names[sel[0]])

    def on_show(self):
        self.title_label.config(
            text=f"Step \u2014 Files in {short_group(self.app.selected_group)} / {short_cell(self.app.selected_cell)}")
        self.refresh()

    def refresh(self):
        self.file_list.delete(*self.file_list.get_children())
        self.no_files_label.pack_forget()
        files = list_cell_files(self.app.selected_group, self.app.selected_cell,
                                 extensions=(".xlsx", ".xls", ".dta"))
        if not files:
            self.no_files_label.pack(anchor="w", pady=(8, 0))
        self._file_names = sorted(files, key=lambda f: _natural_key(parse_data_filename(f)["name"]))
        for i, f in enumerate(self._file_names):
            p = parse_data_filename(f)
            self.file_list.insert("", "end", iid=str(i), tags=(("odd",) if i % 2 else ()),
                                  values=(p["name"], p["dim"] or "-", p["nc"] or "-", p["noc"] or "-",
                                          p["bd"] or "-", (p["soc"] + "%") if p["soc"] else "-",
                                          file_modified_text(os.path.join(
                                              cell_dir(self.app.selected_group, self.app.selected_cell), f))))

    def proceed(self, mode):
        sel = sorted(int(i) for i in self.file_list.selection())
        if not sel:
            messagebox.showwarning("No files selected", "Select at least one file first.")
            return
        cell_path = cell_dir(self.app.selected_group, self.app.selected_cell)
        self.app.selected_files = [os.path.join(cell_path, self._file_names[i]) for i in sel]
        self.app.data_mode = mode
        self.app.goto("DataView")


class DPDataViewScreen(ttk.Frame):
    """Data Processing - Step: actually display the data, either complete
    or with only chosen columns."""

    def __init__(self, parent, app):
        super().__init__(parent, style="TFrame")
        self.app = app

        self.title_label = ttk.Label(self, text="", style="Title.TLabel", font=FONT_BOLD)
        self.title_label.pack(anchor="w", pady=(0, 4))
        self.subtitle_label = ttk.Label(self, text="", style="TLabel", foreground=TEXT_MUTED)
        self.subtitle_label.pack(anchor="w", pady=(0, 12))

        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.body = tk.Frame(canvas, bg=BG)
        self.body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=self.body, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        register_wheel_canvas(canvas)

        self._loaded = {}
        self._col_vars = {}

    def on_show(self):
        self.title_label.config(
            text=f"{'Complete Data' if self.app.data_mode == 'complete' else 'Selected Columns'} "
                 f"\u2014 {short_group(self.app.selected_group)} / {short_cell(self.app.selected_cell)}")
        self.subtitle_label.config(
            text=f"{len(self.app.selected_files)} file(s) selected. "
                 "Use Back at the top to pick different files.")

        for child in self.body.winfo_children():
            child.destroy()
        self._loaded.clear()
        self._col_vars.clear()

        self._load_selected_files()

        if self.app.data_mode == "complete":
            self._build_complete_view()
        else:
            self._build_selected_view()

    def _load_selected_files(self):
        for fp in self.app.selected_files:
            dataframes = load_dataframes_from_cell_file(fp)
            if not dataframes:
                key = (fp, "(unreadable)")
                self._loaded[key] = pd.DataFrame()
                continue
            curve_only = curve_sheets_of(dataframes)
            if not curve_only:
                self._loaded[(fp, "(no curve data)")] = pd.DataFrame()
                continue
            for sheet_name, df in curve_only.items():
                self._loaded[(fp, sheet_name)] = df

    def _build_complete_view(self):
        notebook = ttk.Notebook(self.body)
        notebook.pack(fill="both", expand=True)

        for (fp, sheet_name), df in self._loaded.items():
            tab = tk.Frame(notebook, bg=BG)
            notebook.add(tab, text=f"{os.path.basename(fp)} \u2013 {sheet_name}"[:36])
            if df.empty:
                ttk.Label(tab, text="No data could be read from this file/sheet.",
                          style="TLabel", foreground=TEXT_MUTED).pack(anchor="w", padx=8, pady=8)
                continue
            tree_frame = tk.Frame(tab, bg=BG)
            tree_frame.pack(fill="both", expand=True, padx=8, pady=8)
            _populate_treeview_from_df(tree_frame, df)

    def _build_selected_view(self):
        picker_panel = tk.Frame(self.body, bg=PANEL, padx=16, pady=16)
        picker_panel.pack(fill="x", pady=(0, 16))

        ttk.Label(picker_panel, text="Choose columns per file", style="Panel.TLabel",
                  font=FONT_BOLD).pack(anchor="w", pady=(0, 8))
        ttk.Label(picker_panel,
                  text="Each file/sheet lists its own columns \u2014 tick the ones you want to see.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 10))

        for (fp, sheet_name), df in self._loaded.items():
            key = (fp, sheet_name)
            file_box = tk.Frame(picker_panel, bg=PANEL_ALT, padx=10, pady=10)
            file_box.pack(fill="x", pady=(0, 8))

            header_row = tk.Frame(file_box, bg=PANEL_ALT)
            header_row.pack(fill="x", pady=(0, 6))
            ttk.Label(header_row, text=f"{os.path.basename(fp)}  \u2013  {sheet_name}",
                      style="Panel.TLabel", font=FONT_BOLD).pack(side="left")

            if df.empty:
                ttk.Label(file_box, text="No columns available.",
                          style="Panel.TLabel", foreground=TEXT_MUTED).pack(anchor="w")
                continue

            select_all_var = tk.BooleanVar(value=True)

            def make_toggle_all(k=key, master_var=select_all_var):
                def toggle_all():
                    new_val = master_var.get()
                    for v in self._col_vars[k].values():
                        v.set(new_val)
                return toggle_all

            ttk.Checkbutton(header_row, text="Select all / unselect all",
                            variable=select_all_var, command=make_toggle_all()
                            ).pack(side="right")

            cols_frame = tk.Frame(file_box, bg=PANEL_ALT)
            cols_frame.pack(fill="x")
            self._col_vars[key] = {}
            for i, col in enumerate(df.columns):
                var = tk.BooleanVar(value=True)
                self._col_vars[key][col] = var
                cb = ttk.Checkbutton(cols_frame, text=str(col), variable=var)
                cb.grid(row=i // 4, column=i % 4, sticky="w", padx=(0, 14), pady=2)

        ttk.Button(picker_panel, text="Show Selected Columns \u25BC", style="Accent.TButton",
                   command=self._show_selected_results).pack(anchor="e", pady=(10, 0))

        self.results_panel = tk.Frame(self.body, bg=BG)
        self.results_panel.pack(fill="both", expand=True)

    def _show_selected_results(self):
        for child in self.results_panel.winfo_children():
            child.destroy()

        notebook = ttk.Notebook(self.results_panel)
        notebook.pack(fill="both", expand=True)

        for key, df in self._loaded.items():
            if df.empty:
                continue
            chosen_cols = [c for c, var in self._col_vars.get(key, {}).items() if var.get()]
            fp, sheet_name = key
            tab = tk.Frame(notebook, bg=BG)
            notebook.add(tab, text=f"{os.path.basename(fp)} \u2013 {sheet_name}"[:36])
            if not chosen_cols:
                ttk.Label(tab, text="No columns selected for this file/sheet.",
                          style="TLabel", foreground=TEXT_MUTED).pack(anchor="w", padx=8, pady=8)
                continue
            tree_frame = tk.Frame(tab, bg=BG)
            tree_frame.pack(fill="both", expand=True, padx=8, pady=8)
            _populate_treeview_from_df(tree_frame, df[chosen_cols])


class DataProcessingTab(tk.Frame):
    """Tab 4: browse Groups -> Cells -> view Complete or Selected column
    data, with browser-style Back / Forward navigation across the steps."""

    def __init__(self, parent):
        super().__init__(parent, bg=BG)

        self.engine_root = None
        self.engine_db = None
        self.host = None
        self.port = None
        self.user = None
        self.password = None
        self.connection_name = ""
        self.selected_group = ""
        self.selected_cell = ""
        self.selected_files = []
        self.data_mode = "complete"

        self._build_header()

        nav_bar = tk.Frame(self, bg=BG)
        nav_bar.pack(fill="x", padx=24, pady=(0, 8))
        self.home_btn = ttk.Button(nav_bar, text="\U0001F3E0 Home", style="Ghost.TButton",
                                    command=self.go_home)
        self.home_btn.pack(side="left", padx=(0, 8))
        self.back_btn = ttk.Button(nav_bar, text="\u25C0 Back", style="Ghost.TButton",
                                    command=self.go_back)
        self.back_btn.pack(side="left")
        self.forward_btn = ttk.Button(nav_bar, text="Forward \u25B6", style="Ghost.TButton",
                                       command=self.go_forward)
        self.forward_btn.pack(side="left", padx=(8, 0))

        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        conn_screen = ConnectionScreen(self.container, self)
        group_screen = DPGroupSelectScreen(self.container, self)
        cell_screen = DPCellSelectScreen(self.container, self)
        mode_screen = DPModeSelectScreen(self.container, self)
        data_screen = DPDataViewScreen(self.container, self)
        explorer_screen = DPExplorerScreen(self.container, self)

        self.frames = {
            "Connect": conn_screen,
            "GroupSelect": group_screen,
            "CellSelect": cell_screen,
            "ModeSelect": mode_screen,
            "DataView": data_screen,
            "Explorer": explorer_screen,
        }
        for f in self.frames.values():
            f.place(x=0, y=0, relwidth=1, relheight=1)

        self.nav_stack = []
        self.nav_index = -1
        self.goto("Connect")

    def transfer_to_visualization(self, group, cell, filename):
        """Send ONLY group + cell + file to the Visualization tab; the user then
        picks parameters and graph there."""
        viz = getattr(self, "viz_tab", None)
        nb = getattr(self, "main_notebook", None)
        if viz is None or nb is None:
            messagebox.showerror("Not available", "The Visualization tab is not linked.")
            return
        if not viz.receive_selection(group, cell, filename):
            return
        nb.select(viz)
        try:
            ActionHistory.record("Data Processing", "Transferred to Visualization",
                                 f"{group} / {cell} / {filename}")
        except Exception:
            pass

    def _build_header(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(header, text="\U0001F4CA Data Processing", bg=BG, fg=TEXT,
                 font=FONT_TITLE).pack(side="left")
        self.status_dot = tk.Label(header, text="\u25CF", bg=BG, fg=DANGER, font=("Segoe UI", 14))
        self.status_dot.pack(side="right")
        self.status_label = tk.Label(header, text="Not connected", bg=BG, fg=TEXT_MUTED, font=FONT_SMALL)
        self.status_label.pack(side="right", padx=(0, 8))

    def set_connected_status(self, connected: bool, detail: str = ""):
        if connected:
            self.status_dot.config(fg=ACCENT)
            self.status_label.config(text=detail or "Connected")
        else:
            self.status_dot.config(fg=DANGER)
            self.status_label.config(text="Not connected")


    def show_frame(self, name):
        self.frames[name].tkraise()
        if hasattr(self.frames[name], "on_show"):
            self.frames[name].on_show()

    def goto(self, name):
        """Navigate forward to a new step, truncating any 'forward' history
        beyond the current point (browser-tab semantics)."""
        self.nav_stack = self.nav_stack[: self.nav_index + 1]
        self.nav_stack.append(name)
        self.nav_index += 1
        self.show_frame(name)
        self._update_nav_buttons()

    def go_home(self):
        """Jump straight to the first step (Group list once connected, else Connect).
        Back still returns to where you were."""
        target = "GroupSelect" if self.engine_root is not None else "Connect"
        if self.nav_stack and self.nav_stack[self.nav_index] == target:
            return
        self.goto(target)

    def go_back(self):
        if self.nav_index > 0:
            self.nav_index -= 1
            self.show_frame(self.nav_stack[self.nav_index])
            self._update_nav_buttons()

    def go_forward(self):
        if self.nav_index < len(self.nav_stack) - 1:
            self.nav_index += 1
            self.show_frame(self.nav_stack[self.nav_index])
            self._update_nav_buttons()

    def _update_nav_buttons(self):
        here = self.nav_stack[self.nav_index] if 0 <= self.nav_index < len(self.nav_stack) else ""
        first = "GroupSelect" if self.engine_root is not None else "Connect"
        self.home_btn.state(["disabled"] if here == first else ["!disabled"])
        self.back_btn.state(["!disabled"] if self.nav_index > 0 else ["disabled"])
        self.forward_btn.state(
            ["!disabled"] if self.nav_index < len(self.nav_stack) - 1 else ["disabled"])

    def _breadcrumb_text(self, name):
        if name == "Connect":
            return "Connect"
        if name == "Explorer":
            return "Connect \u203A Data Explorer"
        parts = ["Connect"]
        if self.selected_group:
            parts.append(self.selected_group)
        if name in ("CellSelect", "ModeSelect", "DataView") and self.selected_cell:
            parts.append(self.selected_cell)
        if name in ("ModeSelect", "DataView"):
            parts.append("Complete Data" if self.data_mode == "complete" else "Selected Columns")
        return " \u203A ".join(parts)


def write_matlab_fig(path, fig, ax, label_map=None):
    """Write matplotlib axes `ax` to a MATLAB .fig file (a MAT-file holding an
    `hgS_070000` graphics-object tree). Supported: 2-D and 3-D lines and
    scatter points, bars / histograms / pie wedges / filled shapes (as
    patches), heatmaps and images, 3-D surfaces and contours, text, titles,
    axis labels, limits, scales and category tick labels. Labelled series are
    also stored as plain variables (series1_x, series1_y, ...) so the data can
    always be recovered with load('file.fig','-mat').
    Returns a list of notes about anything that could not be converted."""
    from scipy.io import savemat
    from matplotlib.colors import to_rgb, to_rgba

    label_map = label_map or {}
    skipped = []
    keys = ("type", "handle", "properties", "children", "special")
    EMPTY = np.zeros((0, 0))
    MAX_ITEMS = 4000

    def struct_array(nodes):
        if not nodes:
            return EMPTY
        arr = np.empty((1, len(nodes)), dtype=[(k, object) for k in keys])
        for i, nd in enumerate(nodes):
            for k in keys:
                arr[k][0, i] = nd[k]
        return arr

    def node(kind, handle, props, children=None):
        return {"type": kind, "handle": float(handle), "properties": props,
                "children": struct_array(children or []), "special": EMPTY}

    def rgb(c, default=(0.0, 0.447, 0.741)):
        try:
            return np.array(to_rgb(c), dtype=float).reshape(1, 3)
        except Exception:
            return np.array([default], dtype=float)

    def color_or_none(c):
        """'none' for transparent colours, else an RGB row."""
        try:
            r, g, b, a_ = to_rgba(c)
            return "none" if a_ == 0 else np.array([[r, g, b]], dtype=float)
        except Exception:
            return "none"

    def col(a_):
        return np.asarray(np.ma.filled(np.ma.asarray(a_, dtype=float), np.nan), dtype=float).reshape(-1, 1)

    def row(a_):
        return np.asarray(np.ma.filled(np.ma.asarray(a_, dtype=float), np.nan), dtype=float).reshape(1, -1)

    marker_map = {"o": "o", "s": "s", "^": "^", "v": "v", "<": "<", ">": ">", "D": "d",
                  "d": "d", "P": "+", "+": "+", "X": "x", "x": "x", ".": ".", "*": "*",
                  "p": "p", "h": "h", "None": "none", "": "none", " ": "none"}
    style_map = {"-": "-", "--": "--", ":": ":", "-.": "-.", "None": "none", "": "none", " ": "none"}

    counter = [10]

    def new_handle():
        counter[0] += 1
        return counter[0]

    is3d = hasattr(ax, "get_zlim")
    series_nodes, extras, labels_out = [], {}, []
    many_lines = len(ax.get_lines()) > 50

    def display_name(label):
        if not label or str(label).startswith("_"):
            return ""
        return str(label_map.get(label, label))

    def add_line(x, y, z, color, linestyle, linewidth, marker, msize, label, keep_data=True):
        name = display_name(label)
        props = {"XData": row(x), "YData": row(y),
                 "ZData": row(z) if z is not None else EMPTY,
                 "Color": rgb(color), "LineStyle": linestyle, "LineWidth": float(max(0.1, linewidth)),
                 "Marker": marker, "MarkerSize": float(max(1.0, msize)),
                 "MarkerEdgeColor": "auto",
                 "MarkerFaceColor": "none" if marker == "none" else rgb(color),
                 "DisplayName": name, "Visible": "on"}
        if name and keep_data and not many_lines:
            i = len(labels_out) + 1
            extras[f"series{i}_x"] = props["XData"]
            extras[f"series{i}_y"] = props["YData"]
            if z is not None:
                extras[f"series{i}_z"] = props["ZData"]
            labels_out.append(name)
        series_nodes.append(node("graph2d.lineseries", new_handle(), props))

    def add_patch(xs, ys, zs, face, edge, lw, alpha, label=""):
        props = {"XData": col(xs), "YData": col(ys), "ZData": col(zs) if zs is not None else EMPTY,
                 "FaceColor": color_or_none(face), "EdgeColor": color_or_none(edge),
                 "LineWidth": float(max(0.1, lw)), "DisplayName": display_name(label),
                 "Visible": "on"}
        if alpha is not None:
            props["FaceAlpha"] = float(alpha)
        series_nodes.append(node("patch", new_handle(), props))

    def first_color(colors, default="#0072bd"):
        try:
            return colors[0] if len(colors) else default
        except Exception:
            return default

    for ln in ax.get_lines():
        if not ln.get_visible():
            continue
        try:
            if is3d and hasattr(ln, "get_data_3d"):
                x, y, z = ln.get_data_3d()
            else:
                x, y = ln.get_data(orig=False)
                z = None
            mk = ln.get_marker()
            add_line(x, y, z, ln.get_color(), style_map.get(ln.get_linestyle(), "-"),
                     ln.get_linewidth() * 0.75, marker_map.get(mk, "o") if mk is not None else "none",
                     ln.get_markersize() * 0.75, ln.get_label())
        except Exception as exc:
            skipped.append(f"a line ({exc})")

    image_nodes = []
    colormap = None
    clim = None
    import matplotlib.collections as _mc
    for coll in list(ax.collections):
        kind = type(coll).__name__
        if kind not in ("Poly3DCollection", "Path3DCollection", "Line3DCollection",
                        "QuadContourSet3D", "QuadMesh"):
            if isinstance(coll, _mc.PolyCollection) and not hasattr(coll, "_vec"):
                kind = "PolyCollection"
            elif isinstance(coll, _mc.PathCollection):
                kind = "PathCollection"
            elif isinstance(coll, _mc.LineCollection):
                kind = "LineCollection"
            elif isinstance(coll, _mc.QuadMesh):
                kind = "QuadMesh"
        try:
            lbl = coll.get_label()
            if kind in ("PathCollection", "Path3DCollection"):
                if hasattr(coll, "_offsets3d"):
                    xs, ys, zs = (np.asarray(v, dtype=float) for v in coll._offsets3d)
                else:
                    offs = np.asarray(coll.get_offsets(), dtype=float)
                    if offs.ndim != 2 or not len(offs):
                        continue
                    xs, ys, zs = offs[:, 0], offs[:, 1], None
                add_line(xs, ys, zs, first_color(coll.get_facecolor()), "none", 0.5, "o", 5, lbl)
            elif kind == "Poly3DCollection":
                vec, sl = np.asarray(coll._vec, dtype=float), coll._segslices
                fcs = coll.get_facecolor()
                for i, sli in enumerate(sl[:MAX_ITEMS]):
                    pts = vec[:3, sli]
                    add_patch(pts[0], pts[1], pts[2],
                              fcs[i % len(fcs)] if len(fcs) else "#0072bd",
                              first_color(coll.get_edgecolor(), "none"), 0.3, None)
            elif kind == "PolyCollection":
                fcs = coll.get_facecolor()
                for i, pth in enumerate(coll.get_paths()[:MAX_ITEMS]):
                    v = pth.vertices
                    add_patch(v[:, 0], v[:, 1], None, fcs[i % len(fcs)] if len(fcs) else "#0072bd",
                              first_color(coll.get_edgecolor(), "none"), 0.5, None, lbl if i == 0 else "")
            elif kind in ("LineCollection", "Line3DCollection"):
                cols = coll.get_color()
                segs = (coll._segments3d if kind == "Line3DCollection" and hasattr(coll, "_segments3d")
                        else coll.get_segments())
                for i, sg in enumerate(list(segs)[:MAX_ITEMS]):
                    sg = np.asarray(sg, dtype=float)
                    add_line(sg[:, 0], sg[:, 1], sg[:, 2] if sg.shape[1] > 2 else None,
                             cols[i % len(cols)] if len(cols) else "#0072bd", "-", 0.75, "none", 1,
                             lbl if i == 0 else "", keep_data=False)
            elif kind in ("QuadContourSet3D", "QuadContourSet", "ContourSet"):
                levels = list(getattr(coll, "levels", []))
                cmap_ = coll.get_cmap()
                lo, hi = (min(levels), max(levels)) if levels else (0, 1)
                for li, pth in enumerate(coll.get_paths()):
                    z0 = levels[li] if li < len(levels) else 0.0
                    c = cmap_((z0 - lo) / (hi - lo)) if hi > lo else cmap_(0.5)
                    for poly in pth.to_polygons(closed_only=False):
                        add_line(poly[:, 0], poly[:, 1], np.full(len(poly), z0) if is3d else None,
                                 c, "-", 0.75, "none", 1, "", keep_data=False)
            elif kind == "QuadMesh":
                cc = np.asarray(coll.get_coordinates(), dtype=float)
                h_, w_ = cc.shape[0] - 1, cc.shape[1] - 1
                arr = np.ma.filled(np.ma.asarray(coll.get_array(), dtype=float), np.nan).reshape(h_, w_)
                xs_ = 0.5 * (cc[0, :-1, 0] + cc[0, 1:, 0])
                ys_ = 0.5 * (cc[:-1, 0, 1] + cc[1:, 0, 1])
                image_nodes.append(node("image", new_handle(), {
                    "CData": arr, "XData": np.array([[xs_[0], xs_[-1]]]),
                    "YData": np.array([[ys_[0], ys_[-1]]]), "CDataMapping": "scaled",
                    "Visible": "on"}))
                colormap, clim = coll.get_cmap(), coll.get_clim()
            else:
                skipped.append(f"{kind} (not supported in .fig)")
        except Exception as exc:
            skipped.append(f"{kind} ({exc})")

    for im in ax.images:
        try:
            arr = np.ma.filled(np.ma.asarray(im.get_array(), dtype=float), np.nan)
            l, r, b, t = im.get_extent()
            image_nodes.append(node("image", new_handle(), {
                "CData": arr, "XData": np.array([[l, r]], dtype=float),
                "YData": np.array([[b, t]], dtype=float), "CDataMapping": "scaled", "Visible": "on"}))
            colormap, clim = im.get_cmap(), im.get_clim()
        except Exception as exc:
            skipped.append(f"image ({exc})")

    for i, pt in enumerate(ax.patches[:MAX_ITEMS]):
        try:
            v = pt.get_path().transformed(pt.get_patch_transform()).vertices
            add_patch(v[:, 0], v[:, 1], None, pt.get_facecolor(), pt.get_edgecolor(),
                      pt.get_linewidth() * 0.75, pt.get_alpha(), pt.get_label())
        except Exception as exc:
            skipped.append(f"{type(pt).__name__} ({exc})")

    text_nodes = []
    for tx in ax.texts:
        try:
            if not tx.get_text():
                continue
            x_, y_ = tx.get_position()
            text_nodes.append(node("text", new_handle(), {
                "String": tx.get_text(), "Units": "data",
                "Position": np.array([[x_, y_, 0.0]], dtype=float),
                "HorizontalAlignment": tx.get_ha(), "VerticalAlignment": tx.get_va(),
                "FontSize": float(tx.get_fontsize()), "Color": rgb(tx.get_color(), (0, 0, 0)),
                "Visible": "on"}))
        except Exception:
            pass

    def text_node(handle, string, pos, rot, ha, va, size, weight):
        return node("text", handle, {
            "String": str(string), "Units": "data",
            "Position": np.array([[pos[0], pos[1], pos[2] if len(pos) > 2 else 0.0]], dtype=float),
            "Rotation": float(rot), "HorizontalAlignment": ha, "VerticalAlignment": va,
            "FontSize": float(size), "FontWeight": weight, "Visible": "on"})

    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    zlim = ax.get_zlim() if is3d else None
    h_title, h_x, h_y, h_z = 3, new_handle(), new_handle(), new_handle()
    xm, ym = (xlim[0] + xlim[1]) / 2, (ylim[0] + ylim[1]) / 2
    label_nodes = [
        text_node(h_title, ax.get_title(), (xm, ylim[1]), 0, "center", "bottom", 11, "bold"),
        text_node(h_x, ax.get_xlabel(), (xm, ylim[0]), 0, "center", "top", 10, "normal"),
        text_node(h_y, ax.get_ylabel(), (xlim[0], ym), 90, "center", "bottom", 10, "normal"),
    ]
    if is3d:
        label_nodes.append(text_node(h_z, ax.get_zlabel(), (xlim[0], ylim[0], sum(zlim) / 2),
                                     90, "center", "bottom", 10, "normal"))

    def scale_of(name):
        return name if name in ("linear", "log") else "linear"

    grid_on = any(gl.get_visible() for gl in ax.get_xgridlines())
    axes_props = {
        "Units": "normalized", "Position": np.array([[0.13, 0.11, 0.775, 0.815]]),
        "XLim": np.array([[xlim[0], xlim[1]]], dtype=float),
        "YLim": np.array([[ylim[0], ylim[1]]], dtype=float),
        "XLimMode": "manual", "YLimMode": "manual",
        "XScale": scale_of(ax.get_xscale()), "YScale": scale_of(ax.get_yscale()),
        "XGrid": "on" if grid_on else "off", "YGrid": "on" if grid_on else "off",
        "Box": "on", "Color": rgb(ax.get_facecolor()),
        "Title": float(h_title), "XLabel": float(h_x), "YLabel": float(h_y),
        "FontSize": 10.0, "NextPlot": "add",
        "Visible": "on" if ax.axison else "off",
        "XDir": "reverse" if ax.xaxis_inverted() else "normal",
        "YDir": "reverse" if ax.yaxis_inverted() else "normal",
    }
    if is3d:
        axes_props.update({
            "ZLim": np.array([[zlim[0], zlim[1]]], dtype=float), "ZLimMode": "manual",
            "ZScale": scale_of(ax.get_zscale()), "ZLabel": float(h_z),
            "ZGrid": "on" if grid_on else "off",
            "View": np.array([[ax.azim, ax.elev]], dtype=float)})
    if clim is not None:
        axes_props["CLim"] = np.array([[clim[0], clim[1]]], dtype=float)

    for name, axis in (("X", ax.xaxis), ("Y", ax.yaxis)):
        try:
            locs = axis.get_ticklocs()
            labs = [t.get_text() for t in axis.get_ticklabels()]
            def _is_num(t):
                try:
                    float(t.replace("\u2212", "-").replace(",", ""))
                    return True
                except Exception:
                    return False
            if labs and len(labs) == len(locs) and not all(_is_num(t) or not t for t in labs):
                axes_props[f"{name}Tick"] = np.asarray(locs, dtype=float).reshape(1, -1)
                axes_props[f"{name}TickLabel"] = np.array(labs, dtype=object).reshape(-1, 1)
        except Exception:
            pass

    children = label_nodes + image_nodes + series_nodes + text_nodes
    axes_node = node("axes", 2, axes_props, children)

    w_in, h_in = fig.get_size_inches()
    fig_props = {
        "Color": rgb(fig.get_facecolor()), "Units": "pixels",
        "Position": np.array([[100.0, 100.0, w_in * 100.0, h_in * 100.0]]),
        "Name": "", "NumberTitle": "on", "MenuBar": "figure", "ToolBar": "auto",
    }
    if colormap is not None:
        try:
            fig_props["Colormap"] = np.array([colormap(i / 255.0)[:3] for i in range(256)], dtype=float)
        except Exception:
            pass
    hgS = node("figure", 1, fig_props, [axes_node])
    payload = {"hgS_070000": hgS}
    if labels_out:
        payload["series_labels"] = np.array(labels_out, dtype=object).reshape(-1, 1)
    payload.update(extras)
    savemat(path, payload, format="5", oned_as="row")
    return skipped


def enable_shift_arrow_select(tree):
    """Keyboard multi-select for a Treeview: Shift+Down / Shift+Up extend the
    selection one row at a time (from the row you clicked), Ctrl+A selects all."""
    st = {"anchor": None}

    def reset(_e=None):
        st["anchor"] = None

    def extend(step):
        kids = list(tree.get_children())
        if not kids:
            return "break"
        cur = tree.focus()
        if cur not in kids:
            sel = [k for k in tree.selection() if k in kids]
            cur = sel[-1] if sel else kids[0]
        if st["anchor"] not in kids:
            st["anchor"] = cur
        i = max(0, min(len(kids) - 1, kids.index(cur) + step))
        a = kids.index(st["anchor"])
        lo, hi = min(a, i), max(a, i)
        tree.selection_set(kids[lo:hi + 1])
        tree.focus(kids[i])
        tree.see(kids[i])
        return "break"

    tree.bind("<Shift-Down>", lambda e: extend(1))
    tree.bind("<Shift-Up>", lambda e: extend(-1))
    tree.bind("<Control-a>", lambda e: (tree.selection_set(tree.get_children()), "break")[1])
    tree.bind("<Control-A>", lambda e: (tree.selection_set(tree.get_children()), "break")[1])
    tree.bind("<ButtonPress-1>", reset, add="+")
    tree.bind("<KeyPress-Up>", reset, add="+")
    tree.bind("<KeyPress-Down>", reset, add="+")


class _SaveLegendArtists(list):
    """The artists of a temporary save-legend card; .remove() takes them off."""
    def remove(self):
        for a in self:
            try:
                a.remove()
            except Exception:
                pass
        self.clear()


def _handle_hex(h):
    """Colour (hex) of a legend handle / plotted artist, or None."""
    import matplotlib.colors as _mc
    try:
        c = h.get_color() if hasattr(h, "get_color") else h.get_facecolor()
        if hasattr(c, "__len__") and not isinstance(c, str) and len(c) and hasattr(c[0], "__len__"):
            c = c[0]
        return _mc.to_hex(c)
    except Exception:
        return None


def add_save_legend_card(fig, rows, title="Legend"):
    """Draw the SAME legend card the GUI shows - a colour swatch plus every
    'Key: value' detail, wrapped across the width - BELOW the graph, so saved
    PNG / JPEG / PDF files contain the whole legend. rows = [(hex_or_None,
    [(key, value), ...]), ...]. Returns an object with .remove() (call it
    after saving) or None when there is nothing to draw."""
    import matplotlib.patches as _mp
    rows = [(c, f) for c, f in (rows or []) if f]
    if not rows:
        return None
    try:
        renderer = fig.canvas.get_renderer()
    except Exception:
        return None
    W, FS, LH, GAP, SW, PAD, M = fig.get_figwidth(), 9, 0.22, 0.24, 0.14, 0.14, 0.10
    H = fig.get_figheight()
    tr = fig.transFigure
    fx, fy = (lambda v: v / W), (lambda v: v / H)

    def width(txt, weight="normal"):
        t = fig.text(0, 0, txt, fontsize=FS, fontweight=weight)
        w = t.get_window_extent(renderer).width / fig.dpi
        t.remove()
        return w

    x0, x1 = M, W - M
    top = -0.12
    ops = [("text", x0 + PAD, top - PAD - LH / 2, str(title), ACCENT, "bold")]
    y = top - PAD - LH - 0.04
    ops.append(("line", x0 + PAD, y + 0.02, x1 - PAD))
    y -= 0.08
    for color, fields in rows:
        left = x0 + PAD + SW + 0.10
        ops.append(("swatch", x0 + PAD, y - LH / 2 - SW / 2 + 0.01, color))
        x, avail = left, x1 - PAD
        for key, val in fields:
            ktxt = f"{key}:"
            vtxt = str(val) if val not in (None, "") else "not recorded"
            wk = width(ktxt, "bold")
            wv = width(vtxt)
            while wk + 0.06 + wv > avail - left and len(vtxt) > 8:
                vtxt = vtxt[:-4] + "\u2026"
                wv = width(vtxt)
            if x + wk + 0.06 + wv > avail and x > left:
                x = left
                y -= LH
            ops.append(("text", x, y - LH / 2, ktxt, TEXT_MUTED, "bold"))
            ops.append(("text", x + wk + 0.06, y - LH / 2, vtxt,
                        TEXT if val not in (None, "") else TEXT_MUTED, "normal"))
            x += wk + 0.06 + wv + GAP
        y -= LH + 0.07
    bottom = y + 0.07 - PAD + 0.04

    out = _SaveLegendArtists()
    rect = _mp.Rectangle((fx(x0), fy(bottom)), fx(x1 - x0), fy(top - bottom), transform=tr, facecolor=PANEL_ALT,
                         edgecolor=TEXT_MUTED, linewidth=1, clip_on=False, zorder=1)
    fig.add_artist(rect)
    out.append(rect)
    for op in ops:
        if op[0] == "text":
            _k, ox, oy, txt, col, wt = op
            out.append(fig.text(fx(ox), fy(oy), txt, transform=tr, fontsize=FS, color=col, fontweight=wt,
                                va="center", ha="left", zorder=3))
        elif op[0] == "line":
            _k, ox, oy, ox2 = op
            ln = _mp.Rectangle((fx(ox), fy(oy)), fx(ox2 - ox), fy(0.008), transform=tr, facecolor=TEXT_MUTED,
                               edgecolor="none", clip_on=False, zorder=2)
            fig.add_artist(ln)
            out.append(ln)
        else:
            _k, ox, oy, col = op
            sw = _mp.Rectangle((fx(ox), fy(oy)), fx(SW), fy(SW), transform=tr, facecolor=col or ACCENT,
                               edgecolor=TEXT_MUTED, linewidth=0.8, clip_on=False, zorder=3)
            fig.add_artist(sw)
            out.append(sw)
    return out


def add_save_legend(fig, items, title_parts=None, handles_labels=None):
    """Attach a temporary figure-level legend BELOW the graph so it is written
    into saved PNG / JPEG / PDF files (the on-screen legend lives in a panel
    outside the figure). items = [(label, hex_or_None), ...]; alternatively
    pass handles_labels=(handles, labels). Returns the legend (call .remove()
    afterwards) or None when there is nothing to show."""
    import textwrap as _tw
    import matplotlib.patches as _mp
    if handles_labels:
        handles, labels = handles_labels
    else:
        handles = [_mp.Patch(facecolor=c or TEXT_MUTED, edgecolor=TEXT_MUTED) for _l, c in (items or [])]
        labels = [str(l) for l, _c in (items or [])]
    if not handles:
        return None
    title = None
    if title_parts:
        parts = [str(t) for t in title_parts]
        title = "\n".join("   |   ".join(parts[i:i + 3]) for i in range(0, len(parts), 3))
    labels = [_tw.shorten(str(l), width=90, placeholder="\u2026") for l in labels]
    leg = fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.0),
                     ncol=1 if len(labels) > 4 else min(len(labels), 4), fontsize=9,
                     title=title, facecolor=PANEL_ALT, edgecolor=TEXT_MUTED, framealpha=0.95)
    for t in leg.get_texts():
        t.set_color(TEXT)
    if leg.get_title() is not None:
        leg.get_title().set_color(TEXT)
        leg.get_title().set_fontsize(8)
    return leg


class FlowFrame(tk.Frame):
    """Container that lays its children out left-to-right and wraps onto a
    new line when the row is full, so legends / colour swatches / details
    never get cut off at the edge of a window. Children must be created
    with this frame as their parent and registered with add()."""

    def __init__(self, parent, bg=None, hgap=14, vgap=4, **kw):
        super().__init__(parent, bg=bg or PANEL, height=1, **kw)
        self._items = []
        self.hgap, self.vgap = hgap, vgap
        self._busy = False
        self.bind("<Configure>", self._layout)

    def add(self, widget):
        self._items.append(widget)
        self.after_idle(self._layout)

    def clear(self):
        for w in self._items:
            try:
                w.destroy()
            except Exception:
                pass
        self._items = []
        try:
            self.configure(height=1)
        except Exception:
            pass

    def _layout(self, _event=None):
        if self._busy:
            return
        try:
            width = self.winfo_width()
        except tk.TclError:
            return
        if width <= 1 or not self._items:
            return
        self._busy = True
        try:
            x = y = row_h = 0
            for w in self._items:
                try:
                    w.update_idletasks()
                    rw, rh = w.winfo_reqwidth(), w.winfo_reqheight()
                except tk.TclError:
                    continue
                if x and x + rw > width:
                    x = 0
                    y += row_h + self.vgap
                    row_h = 0
                w.place(x=x, y=y)
                x += rw + self.hgap
                row_h = max(row_h, rh)
            total = max(1, y + row_h)
            if int(self.cget("height")) != total:
                self.configure(height=total)
        except tk.TclError:
            pass
        finally:
            self._busy = False


class SimpleNavigationToolbar(NavigationToolbar2Tk):
    """Matplotlib toolbar with the 'Configure subplots' button removed and
    plain-English tooltips / status text."""
    toolitems = [
        ("Home", "Reset the graph to its original view", "home", "home"),
        ("Back", "Go back to the previous view", "back", "back"),
        ("Forward", "Go forward to the next view", "forward", "forward"),
        (None, None, None, None),
        ("Pan", "Move the graph: hold the left mouse button and drag.\n"
                "Zoom: hold the right mouse button and drag.", "move", "pan"),
        ("Zoom", "Zoom to rectangle", "zoom_to_rect", "zoom"),
        (None, None, None, None),
        ("Save", "Save the graph", "filesave", "save_figure"),
    ]

    rotation_getter = None

    save_handler = None
    legend_provider = None
    default_name = None

    def save_figure(self, *args):
        """Save the graph as PNG, JPEG or PDF."""
        if self.save_handler is not None:
            self.save_handler()
            return
        formats = [
            ("PNG image (*.png)", "*.png"),
            ("JPEG image (*.jpg)", "*.jpg *.jpeg"),
            ("PDF document (*.pdf)", "*.pdf"),
            ("MATLAB figure (*.fig)", "*.fig"),
        ]
        try:
            base = (self.default_name() if self.default_name else "") or "graph"
        except Exception:
            base = "graph"
        var = tk.StringVar()
        try:
            path = filedialog.asksaveasfilename(title="Save the graph", filetypes=formats,
                                                typevariable=var, initialfile=base + ".png")
        except tk.TclError:
            path = filedialog.asksaveasfilename(title="Save the graph", defaultextension=".png",
                                                filetypes=formats, initialfile=base + ".png")
        if not path:
            return
        ext = os.path.splitext(path)[1].lower()
        if ext not in (".png", ".jpg", ".jpeg", ".pdf", ".fig"):
            chosen = (var.get() or "").lower()
            ext = (".pdf" if "pdf" in chosen else ".jpg" if "jpeg" in chosen
                   else ".fig" if "matlab" in chosen else ".png")
            path += ext
        if ext == ".fig":
            try:
                fig = self.canvas.figure
                notes = write_matlab_fig(path, fig, fig.axes[0])
            except Exception as exc:
                messagebox.showerror("Could not save", f"The MATLAB figure could not be saved:\n{exc}")
                return
            msg = f"Your graph was saved to:\n{path}"
            if notes:
                msg += ("\n\nNote: some elements could not be converted to MATLAB:\n  - "
                        + "\n  - ".join(sorted(set(notes))[:6]))
            messagebox.showinfo("Graph saved", msg)
            return
        save_leg = None
        try:
            fig = self.canvas.figure
            if self.legend_provider is not None:
                try:
                    _items, _meta = self.legend_provider()
                    _fields = []
                    for _p in (_meta or []):
                        _k, _sep, _v = str(_p).partition(":")
                        _fields.append((_k.strip(), _v.strip()) if _sep else (str(_p), ""))
                    _col = _items[0][1] if _items else None
                    save_leg = add_save_legend_card(fig, [(_col, _fields)])
                except Exception:
                    save_leg = None
            angle = 0
            try:
                angle = int(self.rotation_getter()) % 360 if self.rotation_getter else 0
            except Exception:
                angle = 0
            if angle:
                import io
                from PIL import Image
                from matplotlib.colors import to_hex
                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=200, facecolor=fig.get_facecolor(),
                            bbox_inches="tight")
                buf.seek(0)
                img = Image.open(buf).convert("RGB")
                img = img.rotate(angle, expand=True, resample=Image.BICUBIC,
                                 fillcolor=to_hex(fig.get_facecolor()))
                img.save(path)
            else:
                fig.savefig(path, dpi=200, facecolor=fig.get_facecolor(), bbox_inches="tight")
            messagebox.showinfo("Graph saved", f"Your graph was saved to:\n{path}")
        except Exception as exc:
            messagebox.showerror("Could not save", f"The graph could not be saved:\n{exc}")
        finally:
            if save_leg is not None:
                try:
                    save_leg.remove()
                    self.canvas.draw_idle()
                except Exception:
                    pass

    def set_message(self, s):
        s = str(s)
        s = s.replace("pan/zoom", "Move / zoom mode")
        s = s.replace("zoom rect", "Zoom to rectangle")
        super().set_message(s)


class GraphInteraction:
    HOVER_RADIUS_PX = 9

    def __init__(self, canvas, fig, ax, is_3d=False, points_3d=None,
                 category_bars=False, heatmap=False, readout_cb=None):
        self.readout_cb = readout_cb
        self._bg = None
        self.canvas = canvas
        self.fig = fig
        self.ax = ax
        self.is_3d = is_3d
        self.points_3d = points_3d
        self.category_bars = category_bars
        self.heatmap = heatmap
        self._last_key = None
        self._orig = self._get_limits()

        self.tip = fig.text(0, 0, "", fontsize=8, fontweight="bold", color="#111827",
                            va="bottom", ha="left", zorder=1000, visible=False,
                            bbox=dict(boxstyle="round,pad=0.35", fc="#fde047", ec="#ec4899",
                                      lw=1.8, alpha=0.98))
        from matplotlib.lines import Line2D
        from matplotlib.transforms import IdentityTransform
        self.ring = Line2D([0], [0], marker="o", ms=13, mfc="none", mec="#ec4899", mew=2.2,
                           ls="none", transform=IdentityTransform(), zorder=999, visible=False)
        fig.add_artist(self.ring)
        self.cur = fig.text(0, 0, "", fontsize=7.5, color="white", va="bottom", ha="left",
                            zorder=998, visible=False,
                            bbox=dict(boxstyle="round,pad=0.25", fc="#0284c7", ec="white",
                                      lw=0.8, alpha=0.92))
        self._overlays = [self.cur, self.ring, self.tip]
        for a in self._overlays:
            a.set_animated(True)
        self._cids = [
            canvas.mpl_connect("scroll_event", self._on_scroll),
            canvas.mpl_connect("motion_notify_event", self._on_motion),
            canvas.mpl_connect("button_press_event", self._on_click),
            canvas.mpl_connect("figure_leave_event", lambda e: self._hide()),
            canvas.mpl_connect("draw_event", self._on_draw),
        ]

    def disconnect(self):
        for cid in self._cids:
            try:
                self.canvas.mpl_disconnect(cid)
            except Exception:
                pass
        self._cids = []

    def _get_limits(self):
        ax = self.ax
        if self.is_3d:
            return (ax.get_xlim3d(), ax.get_ylim3d(), ax.get_zlim3d())
        return (ax.get_xlim(), ax.get_ylim())

    def _set_limits(self, lims):
        ax = self.ax
        if self.is_3d:
            ax.set_xlim3d(*lims[0]); ax.set_ylim3d(*lims[1]); ax.set_zlim3d(*lims[2])
        else:
            ax.set_xlim(*lims[0]); ax.set_ylim(*lims[1])

    @staticmethod
    def _scale(lo, hi, factor, center=None):
        c = (lo + hi) / 2.0 if center is None else center
        new_lo, new_hi = (c - (c - lo) * factor, c + (hi - c) * factor)
        if lo > 0 and new_lo <= 0:
            new_lo = lo * 1e-3 if factor > 1 else lo
        return (new_lo, new_hi)

    def zoom(self, factor, xdata=None, ydata=None):
        """factor < 1 zooms in, factor > 1 zooms out."""
        ax = self.ax
        if self.is_3d:
            lims = [self._scale(lo, hi, factor) for lo, hi in self._get_limits()]
        else:
            (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
            lims = [self._scale(x0, x1, factor, xdata), self._scale(y0, y1, factor, ydata)]
        self._set_limits(lims)
        self._hide(redraw=False)
        self.canvas.draw_idle()

    def reset(self):
        self._set_limits(self._orig)
        self._hide(redraw=False)
        self.canvas.draw_idle()

    def _on_scroll(self, event):
        if event.inaxes is not self.ax:
            return
        factor = 0.8 if event.button == "up" else 1.25
        self.zoom(factor, event.xdata, event.ydata)

    def _on_click(self, event):
        if getattr(event, "dblclick", False) and event.inaxes is self.ax:
            self.reset()

    def _on_draw(self, event=None):
        """Cache the clean graph so overlays can be blitted on top quickly."""
        try:
            self._bg = self.canvas.copy_from_bbox(self.fig.bbox)
        except Exception:
            self._bg = None

    def _blit(self):
        if self._bg is None:
            self.canvas.draw()
        if self._bg is None:
            return
        self.canvas.restore_region(self._bg)
        for a in self._overlays:
            if a.get_visible():
                self.fig.draw_artist(a)
        self.canvas.blit(self.fig.bbox)

    def _hide(self, redraw=True):
        was = any(a.get_visible() for a in self._overlays)
        for a in self._overlays:
            a.set_visible(False)
        if self.readout_cb:
            self.readout_cb(None, False)
        if was and redraw:
            self._blit()

    @staticmethod
    def _place(text_artist, event, w, h):
        right = event.x > w * 0.7
        top = event.y > h * 0.85
        text_artist.set_ha("right" if right else "left")
        text_artist.set_va("top" if top else "bottom")
        dx = -10 if right else 10
        dy = -10 if top else 10
        text_artist.set_position(text_artist.figure.transFigure.inverted().transform(
            (event.x + dx, event.y + dy)))

    @staticmethod
    def _fmt(v):
        try:
            return f"{float(v):.6g}"
        except Exception:
            return str(v)

    def _on_motion(self, event):
        if event.inaxes is not self.ax or event.x is None:
            self._hide()
            return
        w, h = self.fig.canvas.get_width_height()
        try:
            hit = self._find_3d(event) if self.is_3d else self._find_2d(event)
        except Exception:
            hit = None

        if self.is_3d:
            near = self._nearest_3d(event)
            self.cur.set_visible(False)
            if near is not None:
                x, y, z = self.points_3d[near[0]]
                if self.readout_cb:
                    self.readout_cb(f"Nearest data point:   X = {self._fmt(x)}    "
                                    f"Y = {self._fmt(y)}    Z = {self._fmt(z)}", hit is not None)
        else:
            live = f"X: {self._fmt(event.xdata)}\nY: {self._fmt(event.ydata)}"
            self.cur.set_text(live)
            self._place(self.cur, event, w, h)
            self.cur.set_visible(hit is None)
            if self.readout_cb:
                self.readout_cb(f"X = {self._fmt(event.xdata)}      Y = {self._fmt(event.ydata)}",
                                hit is not None)

        if hit is None:
            self.tip.set_visible(False)
            self.ring.set_visible(False)
        else:
            self.tip.set_text(hit[0])
            self._place(self.tip, event, w, h)
            self.tip.set_visible(True)
            pos = hit[2] if len(hit) > 2 else None
            if pos is not None:
                self.ring.set_data([pos[0]], [pos[1]])
                self.ring.set_visible(True)
            else:
                self.ring.set_visible(False)
        self._blit()

    def _nearest_3d(self, event):
        if self.points_3d is None or len(self.points_3d) == 0:
            return None
        from mpl_toolkits.mplot3d import proj3d
        ax = self.ax
        P = self.points_3d
        x2, y2, _ = proj3d.proj_transform(P[:, 0], P[:, 1], P[:, 2], ax.get_proj())
        disp = ax.transData.transform(np.column_stack([x2, y2]))
        d = np.hypot(disp[:, 0] - event.x, disp[:, 1] - event.y)
        i = int(np.nanargmin(d))
        return i, float(d[i]), tuple(disp[i])

    def _find_3d(self, event):
        near = self._nearest_3d(event)
        if near is None or near[1] > self.HOVER_RADIUS_PX:
            return None
        i, _, pos = near
        x, y, z = self.points_3d[i]
        ax = self.ax
        text = (f"{ax.get_xlabel()}: {self._fmt(x)}\n{ax.get_ylabel()}: {self._fmt(y)}\n"
                f"{ax.get_zlabel()}: {self._fmt(z)}")
        return text, ("3d", i), pos

    def _find_2d(self, event):
        ax = self.ax
        xl, yl = ax.get_xlabel(), ax.get_ylabel()

        if self.heatmap and ax.collections:
            mesh = ax.collections[0]
            arr = mesh.get_array()
            n = int(round(len(arr) ** 0.5)) if arr is not None else 0
            if n:
                col, row = int(event.xdata), int(event.ydata)
                if 0 <= row < n and 0 <= col < n:
                    xt = [t.get_text() for t in ax.get_xticklabels()]
                    yt = [t.get_text() for t in ax.get_yticklabels()]
                    val = np.asarray(arr).reshape(n, n)[row, col]
                    return (f"{yt[row] if row < len(yt) else row} / "
                            f"{xt[col] if col < len(xt) else col}\nvalue: {self._fmt(val)}", ("hm", row, col))
            return None

        best = (self.HOVER_RADIUS_PX + 1, None, None, None)

        def consider(disp, data, kind):
            nonlocal best
            if len(disp) == 0:
                return
            d = np.hypot(disp[:, 0] - event.x, disp[:, 1] - event.y)
            i = int(np.nanargmin(d))
            if d[i] < best[0]:
                best = (d[i], (kind, id(disp), i), data[i], tuple(disp[i]))

        for ln in ax.lines:
            if ln.get_transform() != ax.transData:
                continue
            xy = np.asarray(ln.get_xydata(), dtype=float)
            if xy.ndim != 2 or len(xy) < 2 and len(xy) == 0:
                continue
            xy = xy[~np.isnan(xy).any(axis=1)]
            consider(ax.transData.transform(xy), xy, ("line", ln.get_label()))

        for coll in ax.collections:
            if coll.__class__.__name__ != "PathCollection":
                continue
            off = np.asarray(coll.get_offsets(), dtype=float)
            if off.ndim != 2 or len(off) == 0:
                continue
            off = off[~np.isnan(off).any(axis=1)]
            consider(coll.get_offset_transform().transform(off), off, ("sc", 0))

        if best[1] is not None:
            x, y = best[2]
            return f"{xl}: {self._fmt(x)}\n{yl}: {self._fmt(y)}", best[1], best[3]

        from matplotlib.patches import Rectangle
        for i, r in enumerate(ax.patches):
            if not isinstance(r, Rectangle):
                continue
            contains, _ = r.contains(event)
            if contains:
                h = r.get_height()
                if self.category_bars:
                    labs = [t.get_text() for t in ax.get_xticklabels()]
                    cat = labs[i] if i < len(labs) and labs[i] else self._fmt(r.get_x() + r.get_width() / 2)
                    return f"{xl}: {cat}\n{yl}: {self._fmt(h)}", ("bar", i)
                x0, w = r.get_x(), r.get_width()
                return (f"{xl}: {self._fmt(x0)} to {self._fmt(x0 + w)}\n{yl}: {self._fmt(h)}", ("bar", i))
        return None


_SHORT_REGISTRY = {}


def short_group(name) -> str:
    """'G01' -> 'G1'."""
    m = re.fullmatch(r"[gG](\d+)", str(name or "").strip())
    if not m:
        return str(name or "")
    s = f"G{int(m.group(1))}"
    _SHORT_REGISTRY[s.lower()] = str(name).strip()
    return s


def short_cell(name) -> str:
    """'C01' -> 'C1'."""
    m = re.fullmatch(r"[cC](\d+)", str(name or "").strip())
    if not m:
        return str(name or "")
    s = f"C{int(m.group(1))}"
    _SHORT_REGISTRY[s.lower()] = str(name).strip()
    return s


def real_name(token) -> str:
    """Map a short display name ('g1' / 'c1') back to the real folder name."""
    t = str(token or "").strip()
    return _SHORT_REGISTRY.get(t.lower(), t)


def pretty_group(name) -> str:
    """'G01' / 'G1' -> 'Group 1' (for exports and reports)."""
    m = re.fullmatch(r"[gG](\d+)", str(name or "").strip())
    return f"Group {int(m.group(1))}" if m else str(name or "")


def pretty_cell(name) -> str:
    """'C01' / 'C1' -> 'Cell 1' (for exports and reports)."""
    m = re.fullmatch(r"[cC](\d+)", str(name or "").strip())
    return f"Cell {int(m.group(1))}" if m else str(name or "")


def pretty_name(raw) -> str:
    """Readable form of a stored SQL name: 'MY_DATA__CHARGE_CYCLE_1' ->
    'My Data - Charge Cycle 1', 'CURRENT_A' -> 'Current A'. Names that
    already contain lower-case letters (typed by a person) are left alone."""
    text_ = str(raw if raw is not None else "").strip()
    if not text_ or re.search(r"[a-z]", text_):
        return text_
    parts = []
    for chunk in re.split(r"_{2,}", text_):
        words = []
        for w in chunk.split("_"):
            if not w:
                continue
            words.append(w if (len(w) <= 2 or any(ch.isdigit() for ch in w)) else w.capitalize())
        if words:
            parts.append(" ".join(words))
    return " - ".join(parts) or text_


_TABLE_TAGS_RE = re.compile(
    r"(?:^|_)(?:D|T)_?(?P<dim>\d+(?:_\d+)?)_NC(?:T_?)?(?P<nc>\d+(?:_\d+)?)"
    r"_NOC(?:T_?)?(?P<noc>\d+)_BD(?:T_?)?(?P<bd>\d{2}_\d{2}_\d{4}|UNKNOWN)"
    r"(?:_SOC(?:T_?)?(?P<soc>\d+(?:_\d+)?))?(?=_|$)", re.IGNORECASE)


def parse_table_tags(table):
    """Split an imported table name such as
    'G1_C1_D786_NC3_5_NOC300_BD14_10_2026_SOC100_MYDATA__SHEET1' into
    (readable leftover name, {dim, nc, noc, bd, soc}). Names without the
    tag pattern come back unchanged with an empty dict."""
    t = str(table or "")
    m = _TABLE_TAGS_RE.search(t)
    if not m:
        return t, {}
    d = m.groupdict()
    tags = {k: (v or "").replace("_", ".") for k, v in d.items()}
    if tags["bd"].upper() == "UNKNOWN":
        tags["bd"] = ""
    before = re.sub(r"(?i)^G\d+_C\d+_?", "", t[:m.start()]).strip("_")
    after = t[m.end():].lstrip("_")
    return "_".join(x for x in (before, after) if x), tags


def pretty_dataset(table) -> str:
    """Readable dataset name without the technical D/NC/NOC/BD/SOC tags."""
    rest, tags = parse_table_tags(table)
    if not tags:
        return pretty_name(table)
    return pretty_name(rest) or "Dataset"


def dataset_details(db, cell, table) -> list:
    """[(label, value), ...] in plain words for one dataset: Dimension,
    Nominal Capacity, No. of Cycles, Bought Date, State of Charge. Values
    come from the group / cell characteristics, falling back to the tags
    encoded in the table name. Empty values are left out."""
    _rest, tags = parse_table_tags(table)
    try:
        gm = load_group_meta(db) if db else {}
    except Exception:
        gm = {}
    try:
        cm = load_cell_meta(db, cell) if db and cell else {}
    except Exception:
        cm = {}

    def pick(*vals):
        for v in vals:
            if v not in (None, ""):
                return str(v).strip()
        return ""

    cap = pick((gm or {}).get("nominal_capacity"), tags.get("nc"))
    try:
        cap = f"{float(cap):g}"
    except (TypeError, ValueError):
        pass
    bd = pick((cm or {}).get("bought_date"), tags.get("bd"))
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            bd = datetime.datetime.strptime(bd, fmt).strftime("%d.%m.%Y")
            break
        except Exception:
            pass
    cyc = pick((cm or {}).get("cycles"), tags.get("noc"))
    soc = pick(tags.get("soc"))
    return [("Dimension", pick((gm or {}).get("dimension"), tags.get("dim"))),
            ("Nominal Capacity", f"{cap} Ah" if cap else ""),
            ("No. of Cycles", cyc),
            ("Bought Date", bd),
            ("State of Charge", f"{soc}%" if soc else "")]


def pretty_columns(columns) -> list:
    """pretty_name() for every column, keeping the result unique."""
    out, seen = [], {}
    for c in columns:
        base = pretty_name(c) or str(c)
        if base in seen:
            seen[base] += 1
            base = f"{base} ({seen[base]})"
        else:
            seen[base] = 1
        out.append(base)
    return out


_FILE_NAME_RE = re.compile(
    r"^[gG](?P<g>\d+)_[cC](?P<c>\d+)_(?:T_|d)?(?P<dim>.+?)_NC(?:T_?)?(?P<nc>.+?)"
    r"_NOC(?:T_)?(?P<noc>[^_]+)_BD(?:T_)?(?P<bd>\d{2}[._]\d{2}[._]\d{4}|UNKNOWN)"
    r"(?:_SOC(?:T_)?(?P<soc>\d+(?:[._]\d+)?))?_(?P<name>.+)$",
    re.IGNORECASE)


def parse_data_filename(filename: str) -> dict:
    """Split an imported file name into its parts. Understands the new short
    names (G1_C1_D786_NC783_NOC300_BD01.07.2002_SOC50_name.xlsx) AND the older
    ones that carried a stray 'T_' (G01_C01_T_786_NCT_3_5_NOC300_BD..._SOCT_50_...).
    Files not named by the importer keep their full name and blank details."""
    out = {"name": filename, "g": None, "c": None, "dim": "", "nc": "", "noc": "",
           "bd": "", "soc": "", "parsed": False,
           "type": os.path.splitext(filename)[1].lstrip(".").upper()}
    m = _FILE_NAME_RE.match(filename)
    if m:
        d = m.groupdict()
        out.update(name=d["name"], g=int(d["g"]), c=int(d["c"]), parsed=True,
                   dim=d["dim"], nc=d["nc"].replace("_", "."), noc=d["noc"],
                   bd=d["bd"].replace("_", "."), soc=(d["soc"] or "").replace("_", "."))
        for k in ("dim", "nc", "noc", "bd"):
            if out[k].lower() == "unknown":
                out[k] = ""
    return out


_TAG_PREFIX = (("dim", "D"), ("nc", "NC"), ("noc", "NOC"), ("bd", "BD"), ("soc", "SOC"))


def file_tag_list(p: dict, with_gc=True) -> list:
    """['G1', 'C1', 'D786', 'NC783', 'NOC300', 'BD01.07.2002', 'SOC50']"""
    bits = []
    if with_gc and p.get("g") is not None:
        bits.append(f"G{p['g']}")
    if with_gc and p.get("c") is not None:
        bits.append(f"C{p['c']}")
    for key, prefix in _TAG_PREFIX:
        if p.get(key):
            bits.append(prefix + p[key])
    return bits


def friendly_file_text(filename: str, with_gc=False) -> str:
    """One-line description of a file for lists:
    'mydata.xlsx  \u00b7  d786  \u00b7  nc783  \u00b7  noc300  \u00b7  bd01.07.2002  \u00b7  soc50'"""
    p = parse_data_filename(filename)
    return "  \u00b7  ".join([p["name"]] + file_tag_list(p, with_gc))


def file_short_name(filename: str) -> str:
    """'mydata.xlsx soc50' - compact name for legends."""
    p = parse_data_filename(filename)
    return p["name"] + (f" SOC{p['soc']}" if p["soc"] else "")


def legend_detail_fields(group, cell, filename) -> list:
    """Details every legend must show, in this order:
    SOC, Dimension, Group, Cell Format, No. of Cycles, Bought Date, File Name.
    Values come from the group / cell metadata, falling back to what is encoded
    in the file name. Returns [(field, value_or_empty), ...]."""
    p = parse_data_filename(filename or "")
    try:
        gm = load_group_meta(group) if group else {}
    except Exception:
        gm = {}
    try:
        cm = load_cell_meta(group, cell) if group and cell else {}
    except Exception:
        cm = {}

    def pick(*vals):
        for v in vals:
            if v not in (None, ""):
                return str(v).strip()
        return ""

    bd = pick(cm.get("bought_date"), p.get("bd"))
    try:
        bd = datetime.datetime.strptime(bd, "%Y-%m-%d").strftime("%d.%m.%Y")
    except Exception:
        pass
    soc = pick(p.get("soc"))
    return [
        ("SOC", f"{soc}%" if soc else ""),
        ("Dimension", pick(gm.get("dimension"), p.get("dim"))),
        ("Group", short_group(group) if group else (f"G{p['g']}" if p.get("g") is not None else "")),
        ("Cell", short_cell(cell) if cell else (f"C{p['c']}" if p.get("c") is not None else "")),
        ("Cell Format", pick(gm.get("format"))),
        ("No. of Cycles", pick(cm.get("cycles"), p.get("noc"))),
        ("Bought Date", bd),
        ("File Name", pick(p.get("name"), filename)),
    ]


def legend_detail_label(group, cell, filename) -> str:
    """One-line version of legend_detail_fields (used as the series label)."""
    bits = []
    for key, val in legend_detail_fields(group, cell, filename):
        if not val:
            continue
        bits.append({"No. of Cycles": f"{val} cycles", "Dimension": f"Dim {val}",
                     "SOC": f"SOC {val}", "Bought Date": f"Bought {val}"}.get(key, val))
    return "  \u00b7  ".join(bits) or str(filename or "")


def _natural_key(value):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(value))]


def parse_search_query(text: str) -> list:
    """'group 1 and nmc' -> [['g1'], ['nmc']].
    * 'group 1', 'g 1', 'g01', 'g1' all become 'g1'; 'cell 2' -> 'c2';
      'nc 783' -> 'nc783' (same for d, noc, bd, soc).
    * words separated by spaces must ALL match (narrowing);
    * 'and' (or a comma / + / &) starts another search whose matches are
      ADDED, so 'group 1 and nmc' lists group 1 plus every NMC group."""
    q = (text or "").lower()
    q = re.sub(r"\b(?:group|grp)\s*0*(\d+)\b", r"g\1", q)
    q = re.sub(r"\bcell\s*0*(\d+)\b", r"c\1", q)
    q = re.sub(r"\bstate\s*(?:of)?\s*charge\s*[:=]?\s*(?=\d)", "soc", q)
    q = re.sub(r"\b(nct|nc|noc|bd|soc|g|c|d)\s*[:=]?\s*(?=\d)", r"\1", q)
    parts = re.split(r"\s+and\s+|\s*[,;+&]\s*", q)
    return [p.split() for p in parts if p.strip()]


def _same_value(a, b) -> bool:
    try:
        return float(a) == float(b)
    except (TypeError, ValueError):
        return str(a).strip().lower() == str(b).strip().lower()


def item_matches(item: dict, clauses: list) -> bool:
    if not clauses:
        return True
    return any(all(_token_matches(item, t) for t in clause) for clause in clauses)


def _token_matches(item: dict, t: str) -> bool:
    f = item.get("fields", {})
    m = re.fullmatch(r"g0*(\d+)", t)
    if m and f.get("g") is not None:
        return f["g"] == int(m.group(1))
    m = re.fullmatch(r"c0*(\d+)", t)
    if m and f.get("c") is not None:
        return f["c"] == int(m.group(1))
    m = re.fullmatch(r"(nct|nc|noc|bd|soc|d)(\d[\w.\-]*)", t)
    if m:
        key = {"d": "dim", "nct": "nc"}.get(m.group(1), m.group(1))
        if key in f:
            have = str(f.get(key) or "")
            if not have:
                return False
            return have.lower().startswith(m.group(2)) if key == "bd" else _same_value(have, m.group(2))
    if t.isdigit() and f.get("num") is not None:
        return f["num"] == int(t)
    return t in item["hay"]


class SearchPickerDialog(tk.Toplevel):
    """Modal 'find and choose one' window: live search box, sortable columns,
    optional dropdown filters. `result` is the chosen value or None."""

    MAX_ROWS = 3000

    def __init__(self, parent, title, items, columns, current="", noun="item",
                 filter_cols=(), tip=""):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=PANEL)
        self.geometry("1000x660")
        self.minsize(760, 500)
        self.transient(parent)
        self.result = None
        self._items = items
        self._columns = columns
        self._noun = noun
        self._col_index = {c[0]: i for i, c in enumerate(columns)}
        self._sort_col = None
        self._sort_rev = False
        self._after = None
        self._current = current
        try:
            self._prev_grab = self.grab_current()
        except Exception:
            self._prev_grab = None

        for i, it in enumerate(items):
            it["idx"] = i
            it["hay"] = (it["value"] + " " + " ".join(str(c) for c in it["cells"]) + " "
                         + str(it.get("fields", {}).get("extra", ""))).lower()

        head = tk.Frame(self, bg=PANEL)
        head.pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(head, text=f"Choose a {noun}", bg=PANEL, fg=TEXT,
                 font=(FONT[0], 13, "bold")).pack(side="left")
        self._count_lbl = tk.Label(head, text="", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL)
        self._count_lbl.pack(side="right")

        if tip != "":
            tk.Label(self, text=tip or "Type to search, click a row, then press Choose (or double-click).",
                     bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL, justify="left", anchor="w",
                     wraplength=960).pack(fill="x", padx=16)

        srow = tk.Frame(self, bg=PANEL)
        srow.pack(fill="x", padx=16, pady=(10, 4))
        tk.Label(srow, text="\U0001F50D  Search:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
        self._search_var = tk.StringVar()
        self._entry = ttk.Entry(srow, textvariable=self._search_var, font=FONT)
        self._entry.pack(side="left", fill="x", expand=True, padx=8)
        ttk.Button(srow, text="\u2715 Clear", style="Ghost.TButton", width=8,
                   command=self._clear).pack(side="left")
        self._search_var.trace_add("write", lambda *_: self._schedule_refresh())

        self._filter_vars = {}
        frow = tk.Frame(self, bg=PANEL)
        shown_any = False
        for cid in filter_cols:
            idx = self._col_index.get(cid)
            if idx is None:
                continue
            vals = sorted({str(it["cells"][idx]) for it in items if str(it["cells"][idx]) != ""},
                          key=_natural_key)
            if len(vals) < 2:
                continue
            shown_any = True
            heading = [c[1] for c in columns if c[0] == cid][0]
            tk.Label(frow, text=f"{heading}:", bg=PANEL, fg=TEXT_MUTED,
                     font=FONT_SMALL).pack(side="left", padx=(0, 4))
            var = tk.StringVar(value="All")
            cb = ttk.Combobox(frow, textvariable=var, state="readonly", font=FONT_SMALL,
                              width=12, values=["All"] + vals)
            cb.pack(side="left", padx=(0, 14))
            cb.bind("<<ComboboxSelected>>", lambda e: self._refresh())
            self._filter_vars[cid] = var
        if shown_any:
            frow.pack(fill="x", padx=16, pady=(2, 4))

        body = tk.Frame(self, bg=PANEL)
        body.pack(fill="both", expand=True, padx=16, pady=(6, 4))
        self._tree = ttk.Treeview(body, columns=[c[0] for c in columns], show="headings",
                                  selectmode="browse")
        for cid, heading, width, anchor in columns:
            self._tree.heading(cid, text=heading, command=lambda c=cid: self._sort_by(c))
            self._tree.column(cid, width=width, anchor=anchor, stretch=(cid == columns[0][0]))
        ysb = ttk.Scrollbar(body, orient="vertical", command=self._tree.yview)
        xsb = ttk.Scrollbar(body, orient="horizontal", command=self._tree.xview)
        self._tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)
        self._tree.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="ew")
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=1)
        self._tree.bind("<<TreeviewSelect>>", lambda e: self._on_select())
        self._tree.bind("<Double-1>", lambda e: self._choose_if_row(e))
        self._tree.bind("<Return>", lambda e: self._ok())

        self._more_lbl = tk.Label(self, text="", bg=PANEL, fg="#f2b134", font=FONT_SMALL, anchor="w")
        self._more_lbl.pack(fill="x", padx=16)

        sel = tk.Frame(self, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
        sel.pack(fill="x", padx=16, pady=(4, 6))
        tk.Label(sel, text="Highlighted:", bg=PANEL_ALT, fg=TEXT_MUTED,
                 font=FONT_SMALL).pack(anchor="w", padx=8, pady=(4, 0))
        self._sel_lbl = tk.Label(sel, text="(nothing highlighted)", bg=PANEL_ALT, fg=TEXT,
                                 font=(FONT[0], 10, "bold"), anchor="w", justify="left",
                                 wraplength=940)
        self._sel_lbl.pack(fill="x", padx=8, pady=(0, 5))

        btns = tk.Frame(self, bg=PANEL)
        btns.pack(fill="x", padx=16, pady=(0, 14))
        ttk.Button(btns, text="Cancel", style="Ghost.TButton", command=self._cancel).pack(side="right")
        self._ok_btn = ttk.Button(btns, text=f"\u2714 Choose this {noun}", style="Accent.TButton",
                                  command=self._ok)
        self._ok_btn.pack(side="right", padx=8)

        self.bind("<Escape>", lambda e: self._cancel())
        self._entry.bind("<Down>", lambda e: self._move(1))
        self._entry.bind("<Up>", lambda e: self._move(-1))
        self._entry.bind("<Return>", lambda e: self._ok())
        self.protocol("WM_DELETE_WINDOW", self._cancel)

        self.update_idletasks()
        try:
            px, py = parent.winfo_rootx(), parent.winfo_rooty()
            pw, ph = parent.winfo_width(), parent.winfo_height()
            self.geometry(f"+{max(0, px + (pw - 1000) // 2)}+{max(0, py + (ph - 660) // 3)}")
        except Exception:
            pass

        self._refresh()
        try:
            self.wait_visibility()
            self.grab_set()
        except tk.TclError:
            pass
        self._entry.focus_set()
        self.wait_window(self)

    def _clear(self):
        self._search_var.set("")
        for v in self._filter_vars.values():
            v.set("All")
        self._refresh()
        self._entry.focus_set()

    def _schedule_refresh(self):
        if self._after:
            self.after_cancel(self._after)
        self._after = self.after(160, self._refresh)

    def _sort_key(self, it, cid):
        sk = it.get("sortkeys", {}).get(cid)
        return sk if sk is not None else _natural_key(it["cells"][self._col_index[cid]])

    def _sort_by(self, cid):
        self._sort_rev = (not self._sort_rev) if self._sort_col == cid else False
        self._sort_col = cid
        for c, heading, *_ in self._columns:
            arrow = (" \u25BC" if self._sort_rev else " \u25B2") if c == cid else ""
            self._tree.heading(c, text=heading + arrow)
        self._refresh()

    def _refresh(self):
        self._after = None
        clauses = parse_search_query(self._search_var.get())
        flt = {cid: v.get() for cid, v in self._filter_vars.items() if v.get() not in ("", "All")}
        rows = []
        for it in self._items:
            if clauses and not item_matches(it, clauses):
                continue
            if any(str(it["cells"][self._col_index[cid]]) != val for cid, val in flt.items()):
                continue
            rows.append(it)
        if self._sort_col:
            try:
                rows.sort(key=lambda it: self._sort_key(it, self._sort_col), reverse=self._sort_rev)
            except TypeError:
                pass
        total = len(self._items)
        self._tree.delete(*self._tree.get_children())
        shown = rows[:self.MAX_ROWS]
        keep = None
        for it in shown:
            self._tree.insert("", "end", iid=str(it["idx"]), values=it["cells"])
            if it["value"] == self._current:
                keep = str(it["idx"])
        if len(rows) == total:
            self._count_lbl.config(text=f"{total:,} {self._noun}s in total")
        else:
            self._count_lbl.config(text=f"{len(rows):,} of {total:,} {self._noun}s match")
        self._more_lbl.config(
            text=(f"Showing the first {self.MAX_ROWS:,} of {len(rows):,} matches \u2014 "
                  f"type more letters to narrow it down.") if len(rows) > self.MAX_ROWS else
                 ("No match \u2014 try fewer or different words, or press Clear." if not rows else ""))
        target = keep or (str(shown[0]["idx"]) if shown else None)
        if target:
            self._tree.selection_set(target)
            self._tree.focus(target)
            self._tree.see(target)
        else:
            self._on_select()

    def _selected_item(self):
        sel = self._tree.selection()
        return self._items[int(sel[0])] if sel else None

    def _on_select(self):
        it = self._selected_item()
        self._sel_lbl.config(text=(it.get("full") or it["value"]) if it else "(nothing highlighted)")
        self._ok_btn.config(state="normal" if it else "disabled")

    def _move(self, step):
        kids = self._tree.get_children()
        if not kids:
            return "break"
        sel = self._tree.selection()
        i = kids.index(sel[0]) + step if sel and sel[0] in kids else 0
        i = max(0, min(len(kids) - 1, i))
        self._tree.selection_set(kids[i])
        self._tree.focus(kids[i])
        self._tree.see(kids[i])
        return "break"

    def _choose_if_row(self, event):
        if self._tree.identify_region(event.x, event.y) in ("cell", "tree"):
            self._ok()

    def _ok(self):
        it = self._selected_item()
        if it is None:
            return
        self.result = it["value"]
        self._close()

    def _cancel(self):
        self.result = None
        self._close()

    def _close(self):
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
        try:
            if self._prev_grab is not None and self._prev_grab.winfo_exists():
                self._prev_grab.grab_set()
        except Exception:
            pass


class PickerField(tk.Frame):
    """Combobox look-alike: a card showing the current choice in plain words,
    a big 'Browse / search' button and previous / next arrows.

        kind    'group' | 'cell' | 'file'
        context callable -> the group name (kind='cell') or the folder path
                (kind='file'); used for the extra details shown in the table.
    """

    KINDS = {
        "group": dict(noun="group",
                      cols=[("name", "Group", 90, "w"), ("chem", "Chemistry", 150, "w"),
                            ("fmt", "Format", 120, "w"), ("dim", "Dimension", 120, "w"),
                            ("nc", "Nominal Capacity", 160, "w")],
                      filters=("chem", "fmt"),
                      tip=""),
        "cell": dict(noun="cell",
                     cols=[("name", "Cell", 90, "w"), ("bd", "Bought Date", 150, "w"),
                           ("cycles", "Number of Cycles", 150, "w")],
                     filters=(),
                     tip=""),
        "file": dict(noun="file",
                     cols=[("name", "File Name", 330, "w"), ("soc", "State of Charge", 120, "center"),
                           ("dim", "Dimension", 90, "center"), ("nc", "Nominal Capacity", 130, "center"),
                           ("noc", "Number of Cycles", 130, "center"), ("bd", "Bought Date", 110, "center"),
                           ("mod", "Date Created", 135, "center"), ("type", "Type", 60, "center")],
                     filters=("soc", "type")),
    }

    def __init__(self, parent, textvariable, kind="file", context=None, locked_hint="",
                 state="normal", bg=None):
        self._bg = bg or PANEL
        super().__init__(parent, bg=self._bg)
        self.kind = kind
        self._spec = self.KINDS[kind]
        self._noun = self._spec["noun"]
        self._context = context
        self._var = textvariable
        self._values = []
        self._state_on = state != "disabled"
        self._locked_hint_set = bool(locked_hint)
        self._locked_hint = locked_hint or "Choose the previous step first"
        self.gate = None

        top = tk.Frame(self, bg=self._bg)
        top.pack(fill="x")
        self._card = tk.Frame(top, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER,
                              cursor="hand2")
        self._card.pack(side="left", fill="x", expand=True)
        self._icon = tk.Label(self._card, text="\U0001F50D", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL,
                              cursor="hand2")
        self._icon.place(relx=1.0, x=-8, y=6, anchor="ne")
        self._title = tk.Label(self._card, text="", bg=PANEL_ALT, fg=TEXT, anchor="w", justify="left",
                               font=(FONT[0], 10, "bold"))
        self._title.pack(fill="x", padx=(8, 30), pady=(6, 0))
        self._detail = tk.Label(self._card, text="", bg=PANEL_ALT, fg=TEXT_MUTED, anchor="w",
                                justify="left", font=FONT_SMALL)
        self._detail.pack(fill="x", padx=8, pady=(0, 6))
        for w in (self._card, self._title, self._detail, self._icon):
            w.bind("<Button-1>", lambda e: self._open())
        self._card.bind("<Configure>", self._on_card_resize)

        ToolTip(self._card, f"Click to open a searchable list of every {self._noun}")

        self._var.trace_add("write", lambda *_: self._render())
        self._render()

    def __getitem__(self, key):
        return tuple(self._values) if key == "values" else super().__getitem__(key)

    def __setitem__(self, key, value):
        if key == "values":
            self._values = [str(v) for v in value]
            self._render()
        else:
            super().__setitem__(key, value)

    def configure(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        if "state" in kw:
            self._state_on = kw.pop("state") != "disabled"
            self._render()
        if "values" in kw:
            self["values"] = kw.pop("values")
        if kw:
            super().configure(**kw)
    config = configure

    def set(self, value):
        self._var.set(value)

    def get(self):
        return self._var.get()

    def current(self, index=None):
        if index is None:
            v = self._var.get()
            return self._values.index(v) if v in self._values else -1
        if 0 <= index < len(self._values):
            self._var.set(self._values[index])

    def _enabled(self):
        return self._state_on and bool(self._values)

    def _on_card_resize(self, e):
        wrap = max(120, e.width - 40)
        self._title.config(wraplength=wrap)
        self._detail.config(wraplength=wrap)

    def _describe(self, value):
        """-> (title, detail, cells, sortkeys, fields, full_text) for one value."""
        ctx = None
        try:
            ctx = self._context() if self._context else None
        except Exception:
            ctx = None
        if self.kind == "file":
            p = parse_data_filename(value)
            tags = file_tag_list(p)
            fpath = os.path.join(ctx, value) if ctx else value
            mod_txt, mod_ts = file_modified_text(fpath), file_modified_ts(fpath)
            cells = (p["name"], f"SOC{p['soc']}" if p["soc"] else "", f"D{p['dim']}" if p["dim"] else "",
                     f"NC{p['nc']}" if p["nc"] else "", f"NOC{p['noc']}" if p["noc"] else "",
                     f"BD{p['bd']}" if p["bd"] else "", mod_txt, p["type"])
            fields = {"g": p["g"], "c": p["c"], "dim": p["dim"], "nc": p["nc"], "noc": p["noc"],
                      "bd": p["bd"], "soc": p["soc"], "extra": " ".join(tags) + " " + mod_txt}
            return (p["name"], "  \u00b7  ".join(tags + ([f"Created {mod_txt}"] if mod_ts else []))
                    or p["type"] + " file",
                    cells, {"mod": mod_ts}, fields, friendly_file_text(value, with_gc=True))
        if self.kind == "cell":
            n = parse_cell_number(value)
            short = short_cell(value)
            meta = load_cell_meta(ctx, value) if ctx else {}
            bd = str(meta.get("bought_date", "") or "")
            cy = "" if meta.get("cycles") in (None, "") else str(meta.get("cycles"))
            bits = [b for b in ((f"BD{bd}" if bd else ""), (f"NOC{cy}" if cy else "")) if b]
            fields = {"c": n, "num": n, "bd": bd, "noc": cy, "extra": f"cell {n} c{n} C{n} {value}"}
            return (short, "  \u00b7  ".join(bits) or "Cell folder",
                    (short, f"BD{bd}" if bd else "", f"NOC{cy}" if cy else ""), {}, fields, short)
        m = re.fullmatch(r"[gG](\d+)", str(value))
        n = int(m.group(1)) if m else None
        short = short_group(value)
        meta = load_group_meta(value)
        chem, fmt = str(meta.get("chemistry", "") or ""), str(meta.get("format", "") or "")
        dim = str(meta.get("dimension", "") or "")
        raw_nc = meta.get("nominal_capacity")
        nc = "" if raw_nc in (None, "") else (f"{raw_nc:g}" if isinstance(raw_nc, (int, float)) else str(raw_nc))
        bits = [b for b in (chem, fmt, (f"D{dim}" if dim else ""), (f"NC{nc}" if nc else "")) if b]
        fields = {"g": n, "num": n, "dim": dim, "nc": nc, "extra": f"group {n} g{n} G{n} {value}"}
        return (short, "  \u00b7  ".join(bits) or "Data group",
                (short, chem, fmt, f"D{dim}" if dim else "", f"NC{nc}" if nc else ""), {}, fields, short)

    def _render(self):
        if not self.winfo_exists():
            return
        value = self._var.get()
        n = len(self._values)
        on = self._enabled()
        if value:
            title, detail = self._describe(value)[:2]
            self._title.config(text=title, fg=TEXT if on or self._state_on else TEXT_MUTED)
            self._detail.config(text=detail)
        elif not self._state_on or not n:
            self._title.config(text=f"\U0001F512  {self._locked_hint}" if self._locked_hint_set
                               else f"No {self._noun}s found", fg=TEXT_MUTED)
            self._detail.config(text="")
        else:
            self._title.config(text=f"Nothing chosen yet", fg="#f2b134")
            self._detail.config(text=f"Click here to search and pick a {self._noun} ({n:,} available)")
        self._card.config(cursor="hand2" if on else "arrow")

    def _choose(self, value):
        self._var.set(value)
        self.event_generate("<<ComboboxSelected>>")

    def _step(self, delta):
        if not self._values:
            return
        if self.gate is not None and not self.gate():
            return
        cur = self._var.get()
        i = self._values.index(cur) + delta if cur in self._values else (0 if delta > 0 else -1)
        self._choose(self._values[i % len(self._values)])

    def _open(self):
        if not self._enabled():
            return
        if self.gate is not None and not self.gate():
            return
        items = []
        for v in self._values:
            _t, _d, cells, keys, fields, full = self._describe(v)
            items.append({"value": v, "cells": cells, "fields": fields, "full": full,
                          "sortkeys": {k: x for k, x in keys.items() if x is not None}})
        dlg = SearchPickerDialog(self.winfo_toplevel(), f"Choose a {self._noun}", items,
                                 self._spec["cols"], current=self._var.get(), noun=self._noun,
                                 filter_cols=self._spec["filters"], tip=self._spec.get("tip"))
        if dlg.result is not None:
            self._choose(dlg.result)


class VisualizationTab(tk.Frame):
    """Data visualization tab with step-by-step selection interface."""
    
    GRAPHS_1_VAR = [
        "Histogram", "KDE Plot", "Box Plot", "Violin Plot", 
        "ECDF Plot", "Density Plot", "Area Plot", "Bar Chart"
    ]
    
    GRAPHS_2_VAR = [
        "Scatter Plot", "Line Plot", "Regression Plot", 
        "Impedance Plot", "Efficiency Plot", "Temperature Analysis",
        "2D Histogram", "Heatmap", "Box Plot", "Bar Chart"
    ]

    GRAPHS_3_VAR = [
        "3D Scatter Plot", "3D Bubble Plot", "3D Line Plot",
        "3D Surface Plot", "3D Wireframe Plot", "3D Contour Plot",
        "3D Trisurf Plot"
    ]
    
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        
        self.engine_root = None
        self.engine_db = None
        self.host = None
        self.port = None
        self.user = None
        self.password = None
        self.connection_name = ""
        self.selected_group = ""
        self.selected_cell = ""
        
        self.selected_params = []
        self.selected_graph = None
        self.current_data = None
        self.current_sheet = None
        
        self.x_multiplier = 1
        self.y_multiplier = 1
        self.x_log = False
        self.y_log = False
        self.compare_sets = []
        self.compare_cfg = {}

        self.limit_auto_vars = {}
        self.limit_min_vars = {}
        self.limit_max_vars = {}
        self.limit_widgets = {}
        self.limit_info_labels = {}
        
        self._build_header()
        self._build_ui()
        register_theme_redraw(self, self.redraw_for_theme)
        
        self.frames = {"ConnectionScreen": self.viz_conn_screen}
        
    def _build_header(self):
        """Build the visualization tab header."""
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(header, text="📊 Data Visualization", bg=BG, fg=TEXT,
                 font=FONT_TITLE).pack(side="left")
        self.viz_status_dot = tk.Label(header, text="●", bg=BG, fg=DANGER, font=("Segoe UI", 14))
        self.viz_status_dot.pack(side="right")
        self.viz_status_label = tk.Label(header, text="Not connected", bg=BG, fg=TEXT_MUTED, font=FONT_SMALL)
        self.viz_status_label.pack(side="right", padx=(0, 8))
        
        self.viz_connect_btn = ttk.Button(header, text="Connect", 
                                         command=self.show_connection_dialog,
                                         style="Accent.TButton")
        self.viz_connect_btn.pack(side="right", padx=(8, 0))
        
        self.viz_refresh_btn = ttk.Button(header, text="🔄 Refresh Data",
                                         command=self.refresh_available_data)
        self.viz_refresh_btn.pack(side="right", padx=(8, 0))
        ToolTip(self.viz_refresh_btn, "Reload groups/cells/files from the database "
                                       "and disk without restarting the app")
        
    def _build_ui(self):
        """Build the visualization tab UI."""
        self.viz_conn_screen = ConnectionScreen(self, self)
        self.viz_conn_screen.place(x=0, y=0, relwidth=1, relheight=1)
        
        self.viz_main_frame = tk.Frame(self, bg=BG)
        
        main_container = ttk.Frame(self.viz_main_frame, style="Panel.TFrame")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        header = ttk.Frame(main_container, style="Panel.TFrame")
        header.pack(fill="x", pady=(0, 20))
        
        header_left = ttk.Frame(header, style="Panel.TFrame")
        header_left.pack(side="left")
        
        ttk.Label(header_left, text="📊 Data Visualization", style="PanelTitle.TLabel").pack(anchor="w")
        
        self.viz_status_frame = ttk.Frame(header, style="Panel.TFrame")
        self.viz_status_frame.pack(side="right")
        
        self.viz_status_dot = tk.Label(self.viz_status_frame, text="●", bg=PANEL, fg=TEXT_MUTED, 
                                      font=("Segoe UI", 12))
        self.viz_status_dot.pack(side="right", padx=(5, 0))
        
        self.viz_status_label = ttk.Label(self.viz_status_frame, text="Ready", 
                                          style="Muted.TLabel")
        self.viz_status_label.pack(side="right")
        
        selection_scroll_frame = ttk.Frame(main_container, style="Panel.TFrame")
        selection_scroll_frame.pack(side="left", fill="y", padx=(0, 20))
        
        selection_canvas = tk.Canvas(selection_scroll_frame, bg=PANEL, highlightthickness=0, width=390)
        selection_scrollbar = ttk.Scrollbar(selection_scroll_frame, orient="vertical", command=selection_canvas.yview)
        selection_panel_frame = ttk.Frame(selection_canvas, style="Panel.TFrame")
        
        selection_panel_frame.bind("<Configure>", lambda e: selection_canvas.configure(scrollregion=selection_canvas.bbox("all")))
        selection_canvas_window = selection_canvas.create_window((0, 0), window=selection_panel_frame, anchor="nw")
        selection_canvas.configure(yscrollcommand=selection_scrollbar.set)
        selection_canvas.bind("<Configure>", lambda e: selection_canvas.itemconfig(
            selection_canvas_window, width=e.width))
        
        selection_canvas.pack(side="left", fill="both", expand=True)
        selection_scrollbar.pack(side="right", fill="y")
        
        register_wheel_canvas(selection_canvas)
        
        self._build_step_group(selection_panel_frame)
        
        self._build_step_cell(selection_panel_frame)
        
        self._build_step_file_sheet(selection_panel_frame)
        
        self._build_step_parameters(selection_panel_frame)
        
        self._build_step_limits(selection_panel_frame)

        self._build_step_graph(selection_panel_frame)
        
        self._build_generate_button(selection_panel_frame)
        self._autowrap_tree(selection_panel_frame)
        
        self.viz_panel = ttk.Frame(main_container, style="Panel.TFrame")
        self.viz_panel.pack(side="right", fill="both", expand=True)
        
        self.viz_button_bar = ttk.Frame(self.viz_panel, style="Panel.TFrame")
        self.viz_button_bar.pack(side="top", fill="x")
        
        btn_col = ttk.Frame(self.viz_button_bar, style="Panel.TFrame")
        btn_col.pack(side="left", anchor="n", padx=(0, 12), pady=(0, 6))
        self._btn_col = btn_col

        self.flip_x_btn = ttk.Button(btn_col, text="Multiply X-Axis by -1",
                                      command=self._flip_x_axis)
        self.flip_y_btn = ttk.Button(btn_col, text="Multiply Y-Axis by -1",
                                      command=self._flip_y_axis)
        self.compare_btn = ttk.Button(btn_col, text="Compare",
                                      style="Accent.TButton",
                                      command=self._open_compare_dialog)
        self._btn_layout = None

        self.stats_frame = tk.Frame(self.viz_button_bar, bg=PANEL_ALT, padx=10, pady=4,
                                    highlightthickness=1, highlightbackground=BORDER)
        self.stats_frame.pack(side="left", anchor="n", pady=(0, 6))
        self._clear_stats_panel()
        self.viz_button_bar.bind("<Configure>", self._relayout_button_bar)
        self._relayout_button_bar()

        self._build_rotate_bar()

        self._build_viz_placeholder()

        self._resize_after_id = None
        self.viz_panel.bind("<Configure>", self._on_viz_panel_resize)
        
    def _autowrap_tree(self, widget):
        """Hint/description labels fill the card width and re-wrap when the panel is resized."""
        for ch in widget.winfo_children():
            if isinstance(ch, ttk.Label) and str(ch.cget("wraplength")) not in ("0", ""):
                try:
                    ch.pack_configure(fill="x")
                    ch.bind("<Configure>", lambda e, w=ch: w.configure(wraplength=max(120, e.width - 4)))
                except Exception:
                    pass
            self._autowrap_tree(ch)

    def show_connection_dialog(self):
        """Show connection dialog and switch to main UI if successful."""
        self.viz_conn_screen.tkraise()
        
    def set_connected_status(self, connected: bool, detail: str = ""):
        """Update connection status."""
        if connected:
            self.viz_status_dot.config(fg=ACCENT)
            self.viz_status_label.config(text=detail or "Connected")
            self.viz_connect_btn.config(text="Disconnect", command=self.disconnect)
            self.viz_conn_screen.place_forget()
            self.viz_main_frame.place(x=0, y=0, relwidth=1, relheight=1)
            self._load_groups()
        else:
            self.viz_status_dot.config(fg=DANGER)
            self.viz_status_label.config(text="Not connected")
            self.viz_connect_btn.config(text="Connect", command=self.show_connection_dialog)
            self.viz_main_frame.place_forget()
            self.viz_conn_screen.place(x=0, y=0, relwidth=1, relheight=1)
            
    def disconnect(self):
        """Disconnect from database."""
        self.engine_root = None
        self.engine_db = None
        self.selected_group = ""
        self.selected_cell = ""
        self.set_connected_status(False)
        
    def show_frame(self, name):
        """Show a specific frame (for ConnectionScreen compatibility)."""
        if name == "ConnectionScreen":
            self.viz_conn_screen.tkraise()
        else:
            self.viz_main_frame.tkraise()
        
    def _build_step_group(self, parent):
        """Build step 1: Group selection."""
        step_frame = ttk.LabelFrame(parent, text="Step 1: Select Group", style="Step.TLabelframe")
        step_frame.pack(fill="x", pady=(0, 14), padx=(4, 8), ipady=3)
        
        ttk.Label(step_frame, text="Choose a group", style="PanelBold.TLabel").pack(anchor="w", padx=10, pady=(10, 5))
        
        self.group_var = tk.StringVar()
        self.group_combo = PickerField(step_frame, self.group_var, kind="group",
                                       locked_hint="Connect to the database first")
        self.group_combo.pack(fill="x", padx=10, pady=(0, 10))
        self.group_combo.bind("<<ComboboxSelected>>", self._on_group_selected)
        
        self._load_groups()
        
    def _build_step_cell(self, parent):
        """Build step 2: Cell selection."""
        step_frame = ttk.LabelFrame(parent, text="Step 2: Select Cell", style="Step.TLabelframe")
        step_frame.pack(fill="x", pady=(0, 14), padx=(4, 8), ipady=3)
        
        ttk.Label(step_frame, text="Choose a cell", style="PanelBold.TLabel").pack(anchor="w", padx=10, pady=(10, 5))
        
        self.cell_var = tk.StringVar()
        self.cell_combo = PickerField(step_frame, self.cell_var, kind="cell",
                                      context=lambda: self.selected_group,
                                      state="disabled", locked_hint="Choose a group in Step 1 first")
        self.cell_combo.pack(fill="x", padx=10, pady=(0, 10))
        self.cell_combo.bind("<<ComboboxSelected>>", self._on_cell_selected)
        
    def _build_step_file_sheet(self, parent):
        """Build step 3: File selection (curve sheets are used automatically)."""
        step_frame = ttk.LabelFrame(parent, text="Step 3: Select File", style="Step.TLabelframe")
        step_frame.pack(fill="x", pady=(0, 14), padx=(4, 8), ipady=3)
        
        ttk.Label(step_frame, text="Choose a file", style="PanelBold.TLabel").pack(anchor="w", padx=10, pady=(10, 5))
        
        file_row = ttk.Frame(step_frame, style="Panel.TFrame")
        file_row.pack(fill="x", padx=10, pady=(0, 10))
        
        self.file_var = tk.StringVar()
        self.file_combo = PickerField(
            file_row, self.file_var, kind="file", state="disabled",
            context=lambda: (cell_dir(self.selected_group, self.selected_cell)
                             if self.selected_group and self.selected_cell else ""),
            locked_hint="Choose a cell in Step 2 first")
        self.file_combo.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.file_combo.bind("<<ComboboxSelected>>", self._on_file_selected)
        
        refresh_btn = ttk.Button(file_row, text="🔄", command=self._refresh_files, 
                                 style="Ghost.TButton", width=3)
        refresh_btn.pack(side="top", anchor="n")
        ToolTip(refresh_btn, "Refresh file list to detect newly added files")
        
        
    def _refresh_files(self):
        """Refresh the file list to detect newly added files."""
        self._update_status("Refreshing file list...", ACCENT)
        self._load_files()
        self._update_status("File list refreshed", ACCENT)
        
    def _on_file_selected(self, event=None):
        """Handle file selection."""
        selected_file = self.file_var.get()
        self.current_sheet = None
        self.selected_params = []
        self.selected_graph = None
        
        self._reset_axis_selection()
        
        self.graph_combo['values'] = []
        self.graph_combo.set('')
        self.graph_combo.config(state="disabled")
        self.graph_info_label.config(text="Select parameters to unlock graph options")
        
        self.generate_btn.config(state="disabled")
        
        if selected_file:
            self._load_sheets()
            
    def _load_sheets(self):
        """Load the selected file and automatically use ONLY its curve
        sheet(s) - there is no sheet picker any more."""
        if not self.selected_group or not self.selected_cell:
            return

        selected_file = self.file_var.get()
        cell_path = cell_dir(self.selected_group, self.selected_cell)
        file_path = os.path.join(cell_path, selected_file)

        self.current_sheet = None
        self.current_data = None
        try:
            dataframes = load_dataframes_from_cell_file(file_path)
            df, label = combine_curve_sheets(dataframes)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")
            return
        if df is None:
            self._update_status("This file has no curve data.", DANGER)
            messagebox.showwarning("No curve data",
                                   f"'{selected_file}' contains no curve sheet, so there is nothing to plot.")
            return
        self.current_sheet = label
        self.current_data = df
        self._populate_axis_dropdowns(self.current_data.columns)
        self._update_limit_info()
        self._update_status(f"Loaded {len(self.current_data)} curve rows from {selected_file}", ACCENT)

    def _build_step_parameters(self, parent):
        """Build step 4: Axis selection - separate X-Axis / Y-Axis / Z-Axis
        dropdown menus (rather than one shared "parameter" box). Choosing a
        Z-Axis unlocks 3D graph types."""
        step_frame = ttk.LabelFrame(parent, text="Step 4: Select Axes", style="Step.TLabelframe")
        step_frame.pack(fill="x", pady=(0, 14), padx=(4, 8), ipady=3)

        ttk.Label(step_frame,
                  text="Pick a column for each axis. Y-Axis and Z-Axis are optional \u2014 "
                       "add a Z-Axis to unlock 3D graphs.",
                  style="Muted.TLabel", wraplength=310, justify="left").pack(
                      anchor="w", padx=10, pady=(10, 8))

        ttk.Label(step_frame, text="X-Axis", style="PanelBold.TLabel").pack(anchor="w", padx=10)
        self.x_axis_var = tk.StringVar()
        self.x_axis_combo = ttk.Combobox(step_frame, textvariable=self.x_axis_var,
                                          state="disabled", font=FONT_SMALL)
        self.x_axis_combo.pack(fill="x", padx=10, pady=(3, 10))
        self.x_axis_combo.bind("<<ComboboxSelected>>", self._on_axis_selected)
        ToolTip(self.x_axis_combo, "Column to plot on the X-axis")

        ttk.Label(step_frame, text="Y-Axis  (optional)", style="PanelBold.TLabel").pack(anchor="w", padx=10)
        self.y_axis_var = tk.StringVar()
        self.y_axis_combo = ttk.Combobox(step_frame, textvariable=self.y_axis_var,
                                          state="disabled", font=FONT_SMALL)
        self.y_axis_combo.pack(fill="x", padx=10, pady=(3, 10))
        self.y_axis_combo.bind("<<ComboboxSelected>>", self._on_axis_selected)
        ToolTip(self.y_axis_combo, "Column to plot on the Y-axis (leave blank for single-variable graphs)")

        ttk.Label(step_frame, text="Z-Axis  (optional \u2014 enables 3D graphs)",
                  style="PanelBold.TLabel").pack(anchor="w", padx=10)
        self.z_axis_var = tk.StringVar()
        self.z_axis_combo = ttk.Combobox(step_frame, textvariable=self.z_axis_var,
                                          state="disabled", font=FONT_SMALL)
        self.z_axis_combo.pack(fill="x", padx=10, pady=(3, 6))
        self.z_axis_combo.bind("<<ComboboxSelected>>", self._on_axis_selected)
        ToolTip(self.z_axis_combo, "Column to plot on the Z-axis (requires X and Y to be set too)")

        clear_axes_btn = ttk.Button(step_frame, text="\U0001F504 Clear Axes",
                                     command=self._clear_axes, style="Ghost.TButton")
        clear_axes_btn.pack(anchor="e", padx=10, pady=(4, 8))
        ToolTip(clear_axes_btn, "Clear the X/Y/Z axis selections")

        self.param_count_label = ttk.Label(step_frame, text="No axes selected",
                                            style="Muted.TLabel")
        self.param_count_label.pack(anchor="e", padx=10, pady=(0, 10))


    def _populate_axis_dropdowns(self, columns):
        """Fill the X/Y/Z axis dropdowns with the current sheet's columns.
        Y and Z are optional so they also get a blank first entry."""
        cols = [str(c) for c in columns]
        self.x_axis_combo['values'] = cols
        self.y_axis_combo['values'] = [''] + cols
        self.z_axis_combo['values'] = [''] + cols
        self.x_axis_combo.config(state="readonly")
        self.y_axis_combo.config(state="readonly")
        self.z_axis_combo.config(state="readonly")

    def _reset_axis_selection(self):
        """Clear and disable the X/Y/Z axis dropdowns (used whenever an
        earlier step - group/cell/file/sheet - changes)."""
        self.selected_params = []
        for combo, var in ((getattr(self, "x_axis_combo", None), getattr(self, "x_axis_var", None)),
                            (getattr(self, "y_axis_combo", None), getattr(self, "y_axis_var", None)),
                            (getattr(self, "z_axis_combo", None), getattr(self, "z_axis_var", None))):
            if combo is not None:
                combo['values'] = []
                combo.config(state="disabled")
            if var is not None:
                var.set('')
        if hasattr(self, "param_count_label"):
            self.param_count_label.config(text="No axes selected")
        if getattr(self, "limit_auto_vars", None):
            self._reset_axis_limits_fields()

    def _clear_axes(self):
        """Clear just the current X/Y/Z selections without disabling the
        dropdowns (columns stay available to re-pick)."""
        self.x_axis_var.set('')
        self.y_axis_var.set('')
        self.z_axis_var.set('')
        self.selected_params = []
        self._update_param_count()
        self._update_graph_options()
        self._reset_axis_limits_fields()
        self._update_status("Select axes", TEXT_MUTED)

    def _current_axis_values(self):
        """Return the chosen axis columns in [X, Y, Z] order. Y only counts
        if X is set, and Z only counts if both X and Y are set - this keeps
        the dependency between 1D/2D/3D graphs unambiguous."""
        x = self.x_axis_var.get().strip()
        y = self.y_axis_var.get().strip()
        z = self.z_axis_var.get().strip()
        vals = []
        if x:
            vals.append(x)
            if y:
                vals.append(y)
                if z:
                    vals.append(z)
        return vals

    def _on_axis_selected(self, event=None):
        """Handle any of the X/Y/Z axis dropdowns changing."""
        self.selected_params = self._current_axis_values()
        self._update_param_count()
        self._update_graph_options()
        self._update_limit_info()
        if self.selected_params:
            self._update_status(f"{len(self.selected_params)} axis(es) selected", ACCENT)
        else:
            self._update_status("Select axes", TEXT_MUTED)
        

    VERTICAL_1VAR_GRAPHS = {"Box Plot", "Violin Plot"}

    def _build_step_limits(self, parent):
        """Build step 5: optional manual X/Y/Z axis limits.

        Each axis gets an 'Auto' checkbox plus Min/Max entries, and a live
        readout of the selected column's actual values (min / max / mean /
        count) so the user knows what range makes sense to type.
        """
        step_frame = ttk.LabelFrame(parent, text="Step 5: Axis Limits (optional)",
                                    style="Step.TLabelframe")
        step_frame.pack(fill="x", pady=(0, 14), padx=(4, 8), ipady=3)

        ttk.Label(step_frame,
                  text="Leave 'Auto' ticked to show the full data range. Untick it to zoom "
                       "into a range of your own.",
                  style="Muted.TLabel", wraplength=310, justify="left").pack(
                      anchor="w", padx=10, pady=(10, 8))

        for key, label in (("x", "X-Axis"), ("y", "Y-Axis"), ("z", "Z-Axis")):
            card = tk.Frame(step_frame, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
            card.pack(fill="x", padx=10, pady=(0, 8))

            auto_var = tk.BooleanVar(value=True)
            min_var = tk.StringVar()
            max_var = tk.StringVar()
            self.limit_auto_vars[key] = auto_var
            self.limit_min_vars[key] = min_var
            self.limit_max_vars[key] = max_var

            top = tk.Frame(card, bg=PANEL)
            top.pack(fill="x", padx=8, pady=(6, 2))
            tk.Label(top, text=label, bg=PANEL, fg=TEXT, font=FONT_BOLD).pack(side="left")
            auto_chk = ttk.Checkbutton(top, text="Auto", variable=auto_var,
                                       command=lambda k=key: self._on_limit_auto_toggled(k))
            auto_chk.pack(side="right")
            ToolTip(auto_chk, f"Let the plot choose the {label} range automatically")

            fields = tk.Frame(card, bg=PANEL)
            fields.pack(fill="x", padx=8, pady=(0, 4))
            fields.grid_columnconfigure(1, weight=1)
            fields.grid_columnconfigure(3, weight=1)
            tk.Label(fields, text="Min", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL).grid(row=0, column=0, sticky="w")
            min_entry = ttk.Entry(fields, textvariable=min_var, width=8, font=FONT_SMALL)
            min_entry.grid(row=0, column=1, sticky="ew", padx=(4, 10))
            tk.Label(fields, text="Max", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL).grid(row=0, column=2, sticky="w")
            max_entry = ttk.Entry(fields, textvariable=max_var, width=8, font=FONT_SMALL)
            max_entry.grid(row=0, column=3, sticky="ew", padx=(4, 0))

            ToolTip(min_entry, f"Lowest value to show on the {label}")
            ToolTip(max_entry, f"Highest value to show on the {label}")

            for entry in (min_entry, max_entry):
                entry.bind("<Return>", lambda e: self._apply_axis_limits())

            info = ttk.Label(card, text="", style="Muted.TLabel", wraplength=300, justify="left")
            info.pack(fill="x", padx=8, pady=(0, 6))
            self.limit_info_labels[key] = info

            self.limit_widgets[key] = [auto_chk, min_entry, max_entry]

        btn_row = ttk.Frame(step_frame, style="Panel.TFrame")
        btn_row.pack(fill="x", padx=10, pady=(2, 10))

        apply_btn = ttk.Button(btn_row, text="\u2713 Apply Limits",
                               command=self._apply_axis_limits, style="Accent.TButton")
        apply_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))
        ToolTip(apply_btn, "Apply these limits to the current graph (or they are "
                           "used the next time you press Generate)")

        reset_btn = ttk.Button(btn_row, text="\u21ba Reset to Auto",
                               command=self._reset_axis_limits, style="Ghost.TButton")
        reset_btn.pack(side="left", fill="x", expand=True, padx=(4, 0))
        ToolTip(reset_btn, "Clear all manual limits and show the full data range again")

        self.limit_error_label = ttk.Label(step_frame, text="", style="Muted.TLabel",
                                           wraplength=310, justify="left")
        self.limit_error_label.pack(anchor="w", padx=10, pady=(0, 8))

        self._on_limit_auto_toggled("x")
        self._on_limit_auto_toggled("y")
        self._on_limit_auto_toggled("z")
        self._update_limit_info()

    def _relayout_button_bar(self, event=None):
        """Buttons in one line when there is room next to the Statistics box,
        otherwise stacked in a column."""
        btns = (self.flip_x_btn, self.flip_y_btn, self.compare_btn)
        one_line_w = sum(b.winfo_reqwidth() for b in btns) + 16 + 12
        stats_w = self.stats_frame.winfo_reqwidth() + 12
        avail = self.viz_button_bar.winfo_width()
        if avail <= 1:
            mode = "row"
        else:
            mode = "row" if one_line_w + stats_w <= avail else "col"
        if mode == self._btn_layout:
            return
        self._btn_layout = mode
        for b in btns:
            b.pack_forget()
        if mode == "row":
            for i, b in enumerate(btns):
                b.pack(side="left", padx=(0, 8 if i < 2 else 0))
        else:
            for i, b in enumerate(btns):
                b.pack(fill="x", pady=(0, 4 if i < 2 else 0))

    STATS_HEADERS = ("Mean", "Median", "Std", "Min", "Max", "Total")

    @staticmethod
    def _fmt_stat(value):
        """Short number format for the statistics section (max ~8 characters)."""
        try:
            v = float(value)
        except (TypeError, ValueError):
            return str(value)
        if v == 0:
            return "0"
        if abs(v) >= 1e6 or abs(v) < 1e-3:
            return f"{v:.1e}"
        if abs(v) >= 1e4:
            return f"{v:.0f}"
        return f"{v:.4g}"

    def _stats_reset_frame(self):
        frame = getattr(self, "stats_frame", None)
        if frame is None:
            return None
        for child in frame.winfo_children():
            child.destroy()
        return frame

    def _clear_stats_panel(self):
        """Empty state: shown before a graph exists (or after it is cleared)."""
        frame = self._stats_reset_frame()
        if frame is None:
            return
        tk.Label(frame, text="Statistics", bg=PANEL_ALT, fg=ACCENT, font=FONT_BOLD,
                 anchor="w").pack(anchor="w")
        tk.Label(frame, text="Generate a graph to see\nmean, median, std, min, max, total",
                 bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL, justify="left",
                 anchor="w").pack(anchor="w")

    def _update_stats_panel(self):
        """Fill the statistics section for the columns of the current graph."""
        frame = self._stats_reset_frame()
        if frame is None:
            return
        cols = list(self.selected_params)
        if self.current_data is None or not cols:
            self._clear_stats_panel()
            return

        tk.Label(frame, text="Statistics", bg=PANEL_ALT, fg=ACCENT, font=FONT_BOLD,
                 anchor="w").grid(row=0, column=0, columnspan=7, sticky="w")
        for j, head in enumerate(self.STATS_HEADERS):
            lab = tk.Label(frame, text=head, bg=PANEL_ALT, fg=TEXT_MUTED, font=STATS_FONT,
                           anchor="e", padx=3)
            lab.grid(row=1, column=j + 1, sticky="e")
            if head == "Total":
                ToolTip(lab, "Total number of values in the column")

        for j in range(1, len(self.STATS_HEADERS) + 1):
            frame.grid_columnconfigure(j, uniform="stat")

        for i, col in enumerate(cols[:3]):
            axis = "XYZ"[i]
            row_lab = tk.Label(frame, text=axis, bg=PANEL_ALT, fg=TEXT, font=FONT_BOLD,
                               anchor="w", width=2)
            row_lab.grid(row=i + 2, column=0, sticky="w")
            ToolTip(row_lab, f"{axis}-Axis: {col}")
            series = self._axis_series(i)
            if series is not None:
                vals = (series.mean(), series.median(),
                        series.std() if len(series) > 1 else 0.0,
                        series.min(), series.max())
                texts = [self._fmt_stat(v) for v in vals] + [f"{len(series):,}"]
            else:
                n = 0
                if col in self.current_data.columns:
                    n = int(self.current_data[col].notna().sum())
                texts = ["\u2013"] * 5 + [f"{n:,}"]
            for j, t in enumerate(texts):
                tk.Label(frame, text=t, bg=PANEL_ALT, fg=TEXT, font=STATS_FONT,
                         anchor="e", padx=3).grid(row=i + 2, column=j + 1, sticky="e")

    def _axis_series(self, index):
        """Numeric values of the selected axis column (index 0=X, 1=Y, 2=Z),
        with the '-1' multiplier applied, or None."""
        if self.current_data is None or index >= len(self.selected_params):
            return None
        col = self.selected_params[index]
        if col not in self.current_data.columns:
            return None
        series = pd.to_numeric(self.current_data[col], errors="coerce").dropna()
        if series.empty:
            return None
        if index == 0 and self.x_multiplier == -1:
            series = series * -1
        if index == 1 and self.y_multiplier == -1:
            series = series * -1
        return series

    @staticmethod
    def _fmt_limit_value(value):
        """Compact, readable number formatting for the info readouts."""
        try:
            av = abs(float(value))
        except (TypeError, ValueError):
            return str(value)
        if value == 0:
            return "0"
        if av >= 1e5 or av < 1e-3:
            return f"{value:.3e}"
        return f"{value:,.4g}"

    def _update_limit_info(self):
        """Refresh the per-axis readouts with the real values of the chosen
        columns, and enable/disable each row depending on what is selected."""
        if not self.limit_info_labels:
            return
        for idx, key in enumerate(("x", "y", "z")):
            info = self.limit_info_labels[key]
            widgets = self.limit_widgets.get(key, [])
            if idx >= len(self.selected_params):
                usable = (key == "y" and len(self.selected_params) >= 1)
                if usable:
                    info.config(text="Y-Axis: derived values (count / density) \u2014 "
                                     "limits still apply to the vertical axis.")
                else:
                    info.config(text=f"{key.upper()}-Axis: no column selected.")
                for w in widgets:
                    try:
                        w.config(state="normal" if usable else "disabled")
                    except Exception:
                        pass
                if usable:
                    self._on_limit_auto_toggled(key)
                continue

            for w in widgets:
                try:
                    w.config(state="normal")
                except Exception:
                    pass
            self._on_limit_auto_toggled(key)

            col = self.selected_params[idx]
            series = self._axis_series(idx)
            if series is None:
                info.config(text=f"{col}: non-numeric column \u2014 limits may not apply.")
                continue
            note = ""
            if (idx == 0 and len(self.selected_params) == 1
                    and self.selected_graph in self.VERTICAL_1VAR_GRAPHS):
                note = "  (drawn on the vertical axis)"

            lo_s = self._fmt_limit_value(series.min()).replace(",", "")
            hi_s = self._fmt_limit_value(series.max()).replace(",", "")
            info.config(text=f"{col}{note}  \u2014  data range: {lo_s} to {hi_s}")
            is_auto = self.limit_auto_vars[key].get()
            if is_auto or not self.limit_min_vars[key].get():
                self.limit_min_vars[key].set(lo_s)
            if is_auto or not self.limit_max_vars[key].get():
                self.limit_max_vars[key].set(hi_s)

    def _on_limit_auto_toggled(self, key):
        """Grey out the Min/Max boxes for an axis while 'Auto' is ticked."""
        widgets = self.limit_widgets.get(key)
        if not widgets:
            return
        auto = self.limit_auto_vars[key].get()
        if str(widgets[0].cget("state")) == "disabled":
            return
        state = "disabled" if auto else "normal"
        for w in widgets[1:]:
            try:
                w.config(state=state)
            except Exception:
                pass

    def _resolve_axis_limits(self):
        """Read the Min/Max boxes and return {'x': (lo, hi), ...} for every
        axis the user has taken off Auto. Returns None if anything is invalid
        (an explanatory message is shown to the user)."""
        limits = {}
        for key in ("x", "y", "z"):
            if key not in self.limit_auto_vars or self.limit_auto_vars[key].get():
                continue
            raw_lo = self.limit_min_vars[key].get().strip()
            raw_hi = self.limit_max_vars[key].get().strip()
            if not raw_lo and not raw_hi:
                continue
            lo = hi = None
            for raw, name in ((raw_lo, "Min"), (raw_hi, "Max")):
                if not raw:
                    continue
                try:
                    value = _robust_atof(raw)
                except Exception:
                    messagebox.showerror(
                        "Invalid axis limit",
                        f"{key.upper()}-Axis {name} value '{raw}' is not a number.")
                    return None
                if name == "Min":
                    lo = value
                else:
                    hi = value
            if lo is not None and hi is not None and lo == hi:
                messagebox.showerror(
                    "Invalid axis limit",
                    f"{key.upper()}-Axis Min and Max cannot be the same value.")
                return None
            limits[key] = (lo, hi)
        return limits

    @staticmethod
    def _crowding_hint(ax, is_3d):
        """Return a hint string if most visible points are squeezed into the
        first 15% of the X or Y range on a linear axis, else None."""
        if is_3d:
            return None
        try:
            import numpy as np
            offs = []
            for coll in ax.collections:
                o = np.asarray(coll.get_offsets(), dtype=float)
                if o.size:
                    offs.append(o)
            for ln in ax.lines:
                xy = np.column_stack([np.asarray(ln.get_xdata(), float), np.asarray(ln.get_ydata(), float)])
                if len(xy) > 3:
                    offs.append(xy)
            if not offs:
                return None
            pts = np.vstack(offs)
            for i, name in ((0, "X"), (1, "Y")):
                axis = ax.xaxis if i == 0 else ax.yaxis
                if axis.get_scale() != "linear":
                    continue
                lo, hi = sorted(ax.get_xlim() if i == 0 else ax.get_ylim())
                v = pts[:, i]
                v = v[(v >= lo) & (v <= hi)]
                if len(v) >= 8 and hi > lo and np.mean((v - lo) / (hi - lo) < 0.15) > 0.6:
                    return f"Most points are crowded at the low end of {name}"
        except Exception:
            pass
        return None

    def _apply_scale(self, ax, is_3d):
        """Apply linear/log scale to the axes (2D only)."""
        if is_3d:
            return
        swap = (len(self.selected_params) == 1
                and self.selected_graph in self.VERTICAL_1VAR_GRAPHS)
        for flag, axis_name in ((self.x_log, "y" if swap else "x"), (self.y_log, "x" if swap else "y")):
            if not flag:
                continue
            try:
                lo, hi = (ax.get_xlim() if axis_name == "x" else ax.get_ylim())
                if min(lo, hi) > 0:
                    (ax.set_xscale if axis_name == "x" else ax.set_yscale)("log")
                else:
                    (ax.set_xscale if axis_name == "x" else ax.set_yscale)("symlog", linthresh=max(1e-6, abs(max(lo, hi)) * 1e-4))
            except Exception:
                pass

    COMPARE_GRAPHS = ("Scatter Plot", "Line Plot", "Impedance Plot", "Efficiency Plot")
    COMPARE_FILE_GRAPHS = ("Scatter Plot", "Line Plot", "Line + Markers", "Step Plot", "Area Plot",
                           "Regression Plot", "Smoothed Line", "Normalized Line",
                           "Impedance Plot", "Efficiency Plot")
    COMPARE_FILE_GRAPHS_3D = ("3D Scatter Plot", "3D Line Plot", "3D Bubble Plot", "3D Trisurf Plot")
    COMPARE_COLORS = ["#22e6ff", "#ff5c8a", "#a3e635", "#c084fc", "#facc15", "#fb923c"]
    COMPARE_MARKERS = ["^", "s", "D", "v", "P", "X"]
    MAX_COMPARE = 6

    @staticmethod
    def _compare_label(group, cell, file):
        """Legend / list text: 'G01 / C02 \u00b7 file'."""
        return legend_detail_label(group, cell, file)

    @staticmethod
    def _col_key(df, name):
        """The real column key of df whose text equals `name` (or None)."""
        for c in df.columns:
            if str(c) == str(name):
                return c
        return None

    def _refresh_compare_button(self):
        n = len(self.compare_sets)
        try:
            self.compare_btn.config(text=f"Compare ({n})" if n else "Compare")
        except Exception:
            pass

    def _open_compare_dialog(self):
        if not list(self.group_combo["values"]):
            messagebox.showinfo("Compare", "No groups are available yet - connect to the database first.")
            return
        dlg = tk.Toplevel(self)
        dlg.title("Compare")
        dlg.configure(bg=PANEL)
        dlg.resizable(False, False)
        dlg.transient(self.winfo_toplevel())
        body = tk.Frame(dlg, bg=PANEL, padx=22, pady=18)
        body.pack(fill="both", expand=True)
        tk.Label(body, text="How do you want to compare?", bg=PANEL, fg=TEXT,
                 font=FONT_BOLD).pack(anchor="w", pady=(0, 10))

        def card(title, desc, cmd):
            c = tk.Frame(body, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
            c.pack(fill="x", pady=5)
            ttk.Button(c, text=title, style="Accent.TButton",
                       command=lambda: (dlg.destroy(), cmd())).pack(anchor="w", padx=10, pady=(10, 4))
            tk.Label(c, text=desc, bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL, wraplength=430,
                     justify="left").pack(anchor="w", padx=12, pady=(0, 10))

        card("1   Compare using files",
             "Say how many files to compare. The window is split into that many timelines - pick the first "
             "file, choose and lock the X / Y (/ Z) parameters, and the other timelines then only offer "
             "files that contain them. Press Generate Visualization to draw it.", self._open_compare_files)
        card("2   Compare using parameters",
             "Lists every parameter found in every file on the server. Pick X / Y (and Z) from the list, "
             "set their limits, choose which files to include and overlay them in one graph.",
             self._open_compare_params)
        ttk.Button(body, text="Cancel", style="Ghost.TButton", command=dlg.destroy).pack(anchor="e", pady=(8, 0))
        dlg.bind("<Escape>", lambda e: dlg.destroy())
        dlg.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - dlg.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - dlg.winfo_height()) // 3
        dlg.geometry(f"+{max(0, x)}+{max(0, y)}")
        dlg.grab_set()

    def _ask_file_count(self, lo=2, hi=6):
        """Small modal asking how many files to compare. Returns int or None."""
        res = {"n": None}
        d = tk.Toplevel(self)
        d.title("Compare using files")
        d.configure(bg=PANEL)
        d.resizable(False, False)
        d.transient(self.winfo_toplevel())
        b = tk.Frame(d, bg=PANEL, padx=22, pady=18)
        b.pack()
        tk.Label(b, text="How many files do you want to compare?", bg=PANEL, fg=TEXT,
                 font=FONT_BOLD).pack(anchor="w")
        tk.Label(b, text=f"Between {lo} and {hi}. The window will be split into that many columns.",
                 bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL).pack(anchor="w", pady=(2, 10))
        var = tk.StringVar(value="2")
        sp = ttk.Spinbox(b, from_=lo, to=hi, textvariable=var, width=6, font=FONT)
        sp.pack(anchor="w")
        err = tk.Label(b, text="", bg=PANEL, fg=DANGER, font=FONT_SMALL)
        err.pack(anchor="w", pady=(6, 0))

        def ok(_e=None):
            try:
                n = int(float(var.get()))
            except ValueError:
                n = 0
            if not lo <= n <= hi:
                err.config(text=f"Enter a whole number from {lo} to {hi}.")
                return
            res["n"] = n
            d.destroy()

        row = tk.Frame(b, bg=PANEL)
        row.pack(fill="x", pady=(12, 0))
        ttk.Button(row, text="Cancel", style="Ghost.TButton", command=d.destroy).pack(side="right")
        ttk.Button(row, text="Continue", style="Accent.TButton", command=ok).pack(side="right", padx=8)
        d.bind("<Return>", ok)
        d.bind("<Escape>", lambda e: d.destroy())
        d.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - d.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - d.winfo_height()) // 3
        d.geometry(f"+{max(0, x)}+{max(0, y)}")
        d.grab_set()
        sp.focus_set()
        d.wait_window()
        return res["n"]

    @staticmethod
    def _draw_compare_series(ax, x, y, graph, color, marker, label):
        """One series of a 2D comparison graph (shared by both methods)."""
        xa, ya = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        if graph == "Scatter Plot":
            ax.scatter(x, y, color=color, alpha=0.7, marker=marker, s=34, label=label, zorder=3)
        elif graph == "Line + Markers":
            ax.plot(x, y, color=color, linewidth=LINE_WIDTH, marker=marker, markersize=5,
                    markevery=max(1, len(xa) // 25), label=label, zorder=3)
        elif graph == "Step Plot":
            ax.step(xa, ya, where="mid", color=color, linewidth=LINE_WIDTH, label=label, zorder=3)
        elif graph == "Area Plot":
            order = np.argsort(xa)
            ax.fill_between(xa[order], ya[order], alpha=0.22, color=color, zorder=2)
            ax.plot(xa[order], ya[order], color=color, linewidth=LINE_WIDTH, label=label, zorder=3)
        elif graph == "Regression Plot":
            ax.scatter(x, y, color=color, alpha=0.55, marker=marker, s=26, label=label, zorder=3)
            try:
                if len(xa) >= 2 and np.ptp(xa) > 0:
                    k, b = np.polyfit(xa, ya, 1)
                    xs = np.array([xa.min(), xa.max()])
                    ax.plot(xs, k * xs + b, color=color, linestyle="--", linewidth=2.2, zorder=4)
            except Exception:
                pass
        elif graph == "Smoothed Line":
            ax.scatter(x, y, color=color, alpha=0.18, marker=marker, s=14, zorder=2)
            win_n = max(3, len(ya) // 20)
            sm = pd.Series(ya).rolling(win_n, center=True, min_periods=1).mean().to_numpy()
            ax.plot(xa, sm, color=color, linewidth=LINE_WIDTH + 0.6, label=label, zorder=3)
        else:
            ax.plot(x, y, color=color, linewidth=LINE_WIDTH, marker=marker, markersize=4,
                    markevery=max(1, len(x) // 40), label=label, zorder=3)
        if graph == "Efficiency Plot":
            ax.axhline(y=100, color="#f2b134", linestyle="--", alpha=0.85)

    @staticmethod
    def _style_compare_axes(ax, fontsize=9):
        ax.set_facecolor(PANEL_ALT)
        ax.title.set_color(TEXT)
        ax.title.set_fontsize(fontsize + 1)
        ax.title.set_fontweight("bold")
        ax.xaxis.label.set_color(TEXT)
        ax.yaxis.label.set_color(TEXT)
        ax.tick_params(colors=TEXT, labelsize=max(6, fontsize - 1))
        for sp in ax.spines.values():
            sp.set_edgecolor(TEXT_MUTED)
        ax.grid(True, alpha=0.3)

    def _open_compare_files(self):
        n = self._ask_file_count()
        if not n:
            return
        groups = list(self.group_combo["values"])

        win = tk.Toplevel(self)
        win.title(f"Compare using files  ({n} files)")
        win.configure(bg=PANEL)
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        w, h = min(sw - 40, 460 * n + 60 if n > 2 else 1280), sh - 80
        win.geometry(f"{w}x{h}+{max(0, (sw - w) // 2)}+10")
        win.minsize(900, 600)
        win.transient(self.winfo_toplevel())

        outer = tk.Frame(win, bg=PANEL)
        outer.pack(fill="both", expand=True)
        cv = tk.Canvas(outer, bg=PANEL, highlightthickness=0)
        vsb = ttk.Scrollbar(outer, orient="vertical", command=cv.yview)
        page = tk.Frame(cv, bg=PANEL)
        page.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        pid = cv.create_window((0, 0), window=page, anchor="nw")
        cv.bind("<Configure>", lambda e: cv.itemconfig(pid, width=e.width))
        cv.configure(yscrollcommand=vsb.set)
        cv.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        register_wheel_canvas(cv)

        state = {"locked": False, "inter": None}
        x_var, y_var, z_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
        graph_var = tk.StringVar(value="Line Plot")
        layout_var = tk.StringVar(value="Overlay in one graph")
        flipx_var, flipy_var = tk.BooleanVar(value=False), tk.BooleanVar(value=False)

        top = tk.Frame(page, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
        top.pack(side="top", fill="x", padx=12, pady=(12, 6))
        tk.Label(top, text="Step 2 — Parameters (taken from File 1, compared in every file)", bg=PANEL_ALT, fg=ACCENT,
                 font=FONT_BOLD).grid(row=0, column=0, columnspan=8, sticky="w", padx=12, pady=(8, 0))
        lock_lbl = tk.Label(top, text="", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL, anchor="w",
                            justify="left", wraplength=1000)
        lock_lbl.grid(row=1, column=0, columnspan=8, sticky="w", padx=12)
        combos = {}
        for col_i, (key, title, var) in enumerate((("x", "X-Axis", x_var), ("y", "Y-Axis", y_var),
                                                   ("z", "Z-Axis (optional)", z_var))):
            tk.Label(top, text=title, bg=PANEL_ALT, fg=TEXT, font=FONT).grid(
                row=2, column=col_i * 2, sticky="w", padx=(12, 4), pady=8)
            cb = ttk.Combobox(top, textvariable=var, state="disabled", width=24, font=FONT_SMALL)
            cb.grid(row=2, column=col_i * 2 + 1, padx=(0, 10))
            combos[key] = cb
        tk.Label(top, text="Graph", bg=PANEL_ALT, fg=TEXT, font=FONT).grid(row=2, column=6, sticky="w", padx=(4, 4))
        graph_combo = ttk.Combobox(top, textvariable=graph_var, state="readonly", width=16,
                                    values=list(self.COMPARE_FILE_GRAPHS), font=FONT_SMALL)
        graph_combo.grid(row=2, column=7, padx=(0, 12))
        btns = tk.Frame(top, bg=PANEL_ALT)
        btns.grid(row=3, column=0, columnspan=8, sticky="w", padx=12, pady=(0, 10))
        lock_btn = ttk.Button(btns, text="\U0001F512 Lock parameters", style="Accent.TButton",
                              command=lambda: lock(), state="disabled")
        lock_btn.pack(side="left", padx=(0, 8))
        unlock_btn = ttk.Button(btns, text="\U0001F513 Change parameters", style="Ghost.TButton",
                                command=lambda: unlock(), state="disabled")
        unlock_btn.pack(side="left", padx=(0, 8))
        ttk.Button(btns, text="Close", style="Ghost.TButton", command=win.destroy).pack(side="left")

        tk.Label(page, text="Step 1 — Choose File 1, then choose and lock the parameters (Step 2). Only after that "
                            "can File 2, File 3 … be chosen, and they only offer files that contain the locked parameters",
                 bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL, anchor="w", justify="left",
                 wraplength=1000).pack(side="top", fill="x", padx=14)
        area = tk.Frame(page, bg=PANEL)
        area.pack(side="top", fill="x", padx=12, pady=(4, 6))
        for i in range(n):
            area.grid_columnconfigure(i, weight=1, uniform="cmp")
        cols = []

        def make_column(i):
            frame = tk.Frame(area, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
            frame.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 6, 0))
            c = {"i": i, "df": None, "label": "",
                 "g": tk.StringVar(), "c": tk.StringVar(), "f": tk.StringVar()}
            colr = self.COMPARE_COLORS[i % len(self.COMPARE_COLORS)]
            head = tk.Frame(frame, bg=PANEL_ALT)
            head.pack(fill="x", padx=10, pady=(8, 4))
            tk.Frame(head, bg=colr, width=14, height=14, highlightthickness=1,
                     highlightbackground=TEXT_MUTED).pack(side="left", padx=(0, 8))
            tk.Label(head, text=f"File {i + 1}", bg=PANEL_ALT, fg=TEXT, font=FONT_BOLD).pack(side="left")
            if i > 0:
                same = tk.Frame(frame, bg=PANEL_ALT)
                same.pack(fill="x", padx=10, pady=(0, 6))
                c["same_g"] = ttk.Button(same, text="\u21C4 Same group", width=14,
                                         state="disabled", command=lambda c=c: apply_same(c, False))
                c["same_g"].pack(side="left", padx=(0, 6))
                c["same_c"] = ttk.Button(same, text="\u21C4 Same cell", width=14,
                                         state="disabled", command=lambda c=c: apply_same(c, True))
                c["same_c"].pack(side="left")
                ToolTip(c["same_g"], "Use the same group as File 1 (available after the parameters are locked)")
                ToolTip(c["same_c"], "Use the same group AND cell as File 1 (available after the parameters are locked)")
            sel = tk.Frame(frame, bg=PANEL_ALT)
            sel.pack(fill="x", padx=10)
            for key, title, hint in (("g", "Group", ""), ("c", "Cell", "Choose a group first"),
                                     ("f", "File", "Choose a cell first")):
                tk.Label(sel, text=title, bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL).pack(anchor="w")
                kind = {"g": "group", "c": "cell", "f": "file"}[key]
                ctx = {"g": None, "c": (lambda c=c: c["g"].get()),
                       "f": (lambda c=c: cell_dir(c["g"].get(), c["c"].get())
                             if c["g"].get() and c["c"].get() else "")}[key]
                pf = PickerField(sel, c[key], kind=kind, context=ctx, locked_hint=hint, bg=PANEL_ALT,
                                 state=("normal" if key == "g" else "disabled"))
                pf.pack(fill="x", pady=(0, 6))
                c["pf_" + key] = pf
            c["pf_g"]["values"] = groups
            if i > 0:
                c["pf_g"].gate = lambda i=i: may_pick_other_files(i)
            c["note"] = tk.Label(frame, text="", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL,
                                 anchor="w", justify="left", wraplength=380)
            c["note"].pack(fill="x", padx=10, pady=(0, 8))

            def on_g(_e=None, c=c):
                try:
                    c["pf_c"]["values"] = list_cells(c["g"].get())
                except Exception:
                    c["pf_c"]["values"] = []
                c["c"].set("")
                c["pf_c"].configure(state="normal")
                c["pf_f"]["values"] = []
                c["f"].set("")
                c["pf_f"].configure(state="disabled")
                clear_col(c)

            def on_c(_e=None, c=c):
                c["f"].set("")
                clear_col(c)
                refresh_files(c)

            c["on_g"], c["on_c"] = on_g, on_c
            c["pf_g"].bind("<<ComboboxSelected>>", on_g)
            c["pf_c"].bind("<<ComboboxSelected>>", on_c)
            c["pf_f"].bind("<<ComboboxSelected>>", lambda _e, c=c: load_col(c))
            return c

        def may_pick_other_files(i):
            """Gate for File 2, File 3 ... Returns True when allowed, otherwise explains why."""
            if state["locked"] and cols[0]["df"] is not None:
                return True
            if cols[0]["df"] is None:
                messagebox.showinfo(
                    "Compare — choose File 1 first",
                    f"Please choose File 1 first.\n\n"
                    f"The parameters (X-Axis, Y-Axis and optional Z-Axis) are taken from File 1. "
                    f"After you choose them and press 'Lock parameters', File {i + 1} and the other "
                    f"files can be chosen.", parent=win)
            else:
                messagebox.showinfo(
                    "Compare — choose the parameters first",
                    f"Before choosing File {i + 1}, please choose the parameters (X-Axis and Y-Axis, "
                    f"optionally Z-Axis) from File 1 and press 'Lock parameters'.\n\n"
                    f"Why? The parameters are required because, after you lock them, only files that "
                    f"contain these same parameters are shown in File {i + 1} and the other timelines. "
                    f"This guarantees that every file can be compared on the same axes.", parent=win)
                try:
                    combos["x"].focus_set()
                except Exception:
                    pass
            return False

        def update_same_btns():
            """'Same group' / 'Same cell' only work once the parameters are locked and File 1 is loaded."""
            if not cols:
                return
            ok = state["locked"] and cols[0]["df"] is not None
            g0, c0 = cols[0]["g"].get(), cols[0]["c"].get()
            for col in cols[1:]:
                if "same_g" in col:
                    col["same_g"].config(state="normal" if ok and g0 else "disabled")
                    col["same_c"].config(state="normal" if ok and g0 and c0 else "disabled")

        def apply_same(c, with_cell):
            if not (state["locked"] and cols[0]["df"] is not None):
                return
            g0, c0 = cols[0]["g"].get(), cols[0]["c"].get()
            if not g0 or (with_cell and not c0):
                return
            if c["g"].get() != g0:
                c["g"].set(g0)
                c["on_g"]()
            if with_cell and c["c"].get() != c0:
                if c0 not in list(c["pf_c"]["values"]):
                    messagebox.showinfo("Compare", f"{short_cell(c0)} was not found in {short_group(g0)}.",
                                        parent=win)
                    return
                c["c"].set(c0)
                c["on_c"]()

        def clear_col(c):
            c["df"] = None
            c["label"] = ""
            c["note"].config(text="", fg=TEXT_MUTED)
            update_same_btns()

        def has_params(path):
            df, _l = load_curve_data(path)
            if df is None:
                return False
            return all(self._col_key(df, p) is not None for p in (x_var.get(), y_var.get(), z_var.get()) if p)

        def refresh_files(c):
            """List this column's files; once the parameters are locked only files that
            contain all of them are offered."""
            if not (c["g"].get() and c["c"].get()):
                return
            try:
                files = list_cell_files(c["g"].get(), c["c"].get(), extensions=(".xlsx", ".xls", ".dta"))
            except Exception:
                files = []
            total = len(files)
            if state["locked"]:
                keep = []
                win.config(cursor="watch")
                for k, f in enumerate(files, 1):
                    if k % 4 == 1:
                        c["note"].config(text=f"Checking files… {k} of {total}", fg=TEXT_MUTED)
                        win.update_idletasks()
                    if has_params(os.path.join(cell_dir(c["g"].get(), c["c"].get()), f)):
                        keep.append(f)
                win.config(cursor="")
                files = keep
                c["note"].config(
                    text=(f"{len(files)} of {total} files in this cell contain the locked parameters"
                          if files else "No file in this cell contains the locked parameters."),
                    fg=(TEXT_MUTED if files else "#f2b134"))
            else:
                c["note"].config(text="", fg=TEXT_MUTED)
            c["pf_f"]["values"] = files
            c["pf_f"].configure(state="normal" if files else "disabled")
            if c["f"].get() not in files:
                c["f"].set("")
                clear_col(c)
                if state["locked"] and files:
                    pass

        def refresh_lock_labels():
            if state["locked"]:
                zt = f"     Z: {z_var.get()}" if z_var.get() else ""
                lock_lbl.config(text=f"\U0001F512 Locked — X: {x_var.get()}     Y: {y_var.get()}{zt}.   "
                                     "Every timeline now only lists files that contain these parameters.",
                                fg=ACCENT)
            elif combos["x"]["values"]:
                lock_lbl.config(text="Pick X and Y (and Z if you want 3D) from File 1, then press "
                                     "'Lock parameters'. File 2, 3 … stay unavailable until you do.", fg=TEXT_MUTED)
            else:
                lock_lbl.config(text="Choose File 1 first — its columns fill these lists.",
                                fg=TEXT_MUTED)
            unlock_btn.config(state="normal" if state["locked"] else "disabled")
            lock_btn.config(state="normal" if (not state["locked"] and combos["x"]["values"]) else "disabled")
            update_same_btns()

        def graph_options(_e=None):
            opts = list(self.COMPARE_FILE_GRAPHS_3D if z_var.get() else self.COMPARE_FILE_GRAPHS)
            graph_combo["values"] = opts
            if graph_var.get() not in opts:
                graph_var.set(opts[0] if z_var.get() else "Line Plot")

        def load_col(c):
            path = os.path.join(cell_dir(c["g"].get(), c["c"].get()), c["f"].get())
            win.config(cursor="watch")
            win.update_idletasks()
            try:
                df, _lbl = load_curve_data(path)
            finally:
                win.config(cursor="")
            if df is None:
                messagebox.showwarning("Compare", "That file has no curve data, so it can't be compared.\n"
                                                  "Please pick another file.", parent=win)
                c["f"].set("")
                clear_col(c)
                return
            c["df"] = df
            c["label"] = self._compare_label(c["g"].get(), c["c"].get(), c["f"].get())
            c["note"].config(text="✔ " + friendly_file_text(c["f"].get()), fg=ACCENT)
            update_same_btns()
            if c["i"] == 0 and not state["locked"] and not combos["x"]["values"]:
                names = [str(k) for k in df.columns]
                combos["x"]["values"] = names
                combos["y"]["values"] = names
                combos["z"]["values"] = [""] + names
                for cb in combos.values():
                    cb.config(state="readonly")
                refresh_lock_labels()

        def lock():
            if not x_var.get() or not y_var.get():
                messagebox.showinfo("Compare", "Choose at least the X-Axis and the Y-Axis.", parent=win)
                return
            state["locked"] = True
            for cb in combos.values():
                cb.config(state="disabled")
            graph_options()
            refresh_lock_labels()
            for c in cols:
                refresh_files(c)

        def unlock():
            state["locked"] = False
            for cb in combos.values():
                cb.config(state="readonly")
            refresh_lock_labels()
            for c in cols:
                refresh_files(c)

        def datasets():
            return [{"label": c["label"], "df": c["df"], "group": c["g"].get(), "cell": c["c"].get(),
                     "file": c["f"].get(), "i": c["i"]} for c in cols if c["df"] is not None]

        def generate():
            if not state["locked"]:
                messagebox.showinfo("Compare", "Choose and lock the parameters first.", parent=win)
                return
            ds = datasets()
            if len(ds) < 2:
                messagebox.showinfo("Compare", "Choose a file in at least two timelines first.", parent=win)
                return
            xp, yp, zp = x_var.get(), y_var.get(), z_var.get()
            is3d = bool(zp)
            graph = graph_var.get()
            names = [xp, yp] + ([zp] if is3d else [])
            xl = xp + (" (\u00D7 -1)" if flipx_var.get() else "")
            yl = yp + (" (\u00D7 -1)" if flipy_var.get() else "")
            series = []
            for d in ds:
                keys = [self._col_key(d["df"], nm) for nm in names]
                if any(k is None for k in keys):
                    continue
                data = pd.DataFrame({k: pd.to_numeric(d["df"][kk], errors="coerce")
                                     for k, kk in zip(("x", "y", "z"), keys)}).dropna()
                if not data.empty and graph == "Normalized Line":
                    lo_, hi_ = data["y"].min(), data["y"].max()
                    data["y"] = (data["y"] - lo_) / (hi_ - lo_) if hi_ > lo_ else 0.0
                if not data.empty:
                    if flipx_var.get():
                        data["x"] = -data["x"]
                    if flipy_var.get():
                        data["y"] = -data["y"]
                    series.append((d, data))
            for ch in result.winfo_children():
                ch.destroy()
            if state["inter"] is not None:
                try:
                    state["inter"].disconnect()
                except Exception:
                    pass
                state["inter"] = None
            if len(series) < 2:
                tk.Label(result, text="Fewer than two files have numeric data for these parameters.",
                         bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT).pack(expand=True)
                return
            from matplotlib.figure import Figure
            import textwrap as _tw
            fig = Figure(figsize=(11, 4.8), dpi=100, facecolor=PANEL)
            side = layout_var.get().startswith("Side")
            proj = "3d" if is3d else None
            axes = ([fig.add_subplot(1, len(series), k + 1, projection=proj) for k in range(len(series))]
                    if side else [fig.add_subplot(111, projection=proj)])

            def draw(ax, data, i, label):
                color = OPTIMIZED_LINE_PALETTE[i % len(OPTIMIZED_LINE_PALETTE)]
                if is3d:
                    if graph == "3D Line Plot":
                        ax.plot(data["x"], data["y"], data["z"], color=color, linewidth=1.6, label=label)
                    elif graph == "3D Bubble Plot":
                        zz = data["z"].to_numpy(dtype=float)
                        rng = zz.max() - zz.min()
                        norm = (zz - zz.min()) / rng if rng > 0 else np.full(len(zz), 0.5)
                        ax.scatter(data["x"], data["y"], data["z"], s=12 + 90 * norm, color=color,
                                   alpha=0.45, label=label)
                    elif graph == "3D Trisurf Plot":
                        try:
                            ax.plot_trisurf(data["x"].to_numpy(dtype=float), data["y"].to_numpy(dtype=float),
                                            data["z"].to_numpy(dtype=float), color=color, alpha=0.55,
                                            linewidth=0.2)
                            ax.plot([], [], [], color=color, label=label)
                        except Exception:
                            ax.scatter(data["x"], data["y"], data["z"], color=color, s=14, alpha=0.75,
                                       label=label)
                    else:
                        ax.scatter(data["x"], data["y"], data["z"], color=color, s=14, alpha=0.75, label=label)
                else:
                    self._draw_compare_series(ax, data["x"], data["y"], graph, color,
                                              self.COMPARE_MARKERS[i % len(self.COMPARE_MARKERS)], label)

            for k, (d, data) in enumerate(series):
                ax = axes[k] if side else axes[0]
                draw(ax, data, d["i"], d["label"])
            allx = pd.concat([dt for _d, dt in series])
            legend_data = []
            for k, ax in enumerate(axes):
                hs, ls = ax.get_legend_handles_labels()
                legend_data.append((hs, ls))

            for k, ax in enumerate(axes):
                ax.set_xlabel(xl)
                ax.set_ylabel(yl + (" (normalized 0–1)" if graph == "Normalized Line" else ""))
                if is3d:
                    ax.set_zlabel(zp)
                    ax.xaxis.set_pane_color((0, 0, 0, 0))
                    ax.yaxis.set_pane_color((0, 0, 0, 0))
                    ax.zaxis.set_pane_color((0, 0, 0, 0))
                    ax.set_facecolor(PANEL_ALT)
                    ax.title.set_color(TEXT)
                    for a_ in (ax.xaxis, ax.yaxis, ax.zaxis):
                        a_.label.set_color(TEXT)
                    ax.tick_params(colors=TEXT, labelsize=7)
                else:
                    self._style_compare_axes(ax)
                if side:
                    d = series[k][0]
                    ax.set_title(f"{short_group(d['group'])} / {short_cell(d['cell'])}")
                    for lim, setter in (("x", ax.set_xlim), ("y", ax.set_ylim)):
                        lo, hi = allx[lim].min(), allx[lim].max()
                        pad = (hi - lo) * 0.04 or 1
                        setter(lo - pad, hi + pad)
                    if is3d:
                        lo, hi = allx["z"].min(), allx["z"].max()
                        ax.set_zlim(lo - ((hi - lo) * 0.04 or 1), hi + ((hi - lo) * 0.04 or 1))
                else:
                    ax.set_title(f"{xl} vs {yl}" + (f" vs {zp}" if is3d else "") + f"  —  {len(series)} files")

            try:
                if side:
                    fig.tight_layout(pad=1.8)
                else:
                    fig.subplots_adjust(left=0.08, right=0.92, top=0.92, bottom=0.12)
            except Exception:
                pass
            legend_panels = []
            for k, ax in enumerate(axes):
                hs, ls = legend_data[k]
                items = []
                for h, l in zip(hs, ls):
                    try:
                        import matplotlib.colors as _mc
                        col = h.get_color() if hasattr(h, "get_color") else h.get_facecolor()
                        if hasattr(col, "__len__") and not isinstance(col, str) and len(col) and hasattr(col[0], "__len__"):
                            col = col[0]
                        col = _mc.to_hex(col)
                    except Exception:
                        col = None
                    items.append((l, col))
                if side:
                    d_ = series[k][0]
                    legend_panels.append((f"{short_group(d_['group'])} / {short_cell(d_['cell'])}", items))
                elif k == 0:
                    legend_panels.append(("", items))

            def _add_save_legends():
                """Temporary in-figure legends so SAVED images contain them."""
                added = []
                for k, ax in enumerate(axes):
                    hs, ls = legend_data[k]
                    if hs and (side or k == 0):
                        lg = ax.legend(hs, [_tw.shorten(l, 110, placeholder="…") for l in ls],
                                       loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=8,
                                       facecolor=PANEL_ALT, edgecolor=TEXT_MUTED)
                        for t in lg.get_texts():
                            t.set_color(TEXT)
                        added.append((ax, lg))
                return added

            canvas = FigureCanvasTkAgg(fig, master=result)
            canvas.draw()
            holder = ttk.Frame(result, style="Panel.TFrame")
            holder.pack(side="top", fill="x")
            nav = SimpleNavigationToolbar(canvas, holder)
            ds_saved = [d for d, _ in series]
            def _save_with_legends():
                added = []
                try:
                    self._save_compare_figure(win, fig, axes[0], ds_saved)
                finally:
                    for _ax, lg in added:
                        try:
                            lg.remove()
                        except Exception:
                            pass
                    canvas.draw_idle()
            nav.save_handler = _save_with_legends
            nav.update()
            idle = "Move the mouse over the graph to see its coordinates"
            readout = CoordBanner(result, text=idle)
            readout.pack(side="top", fill="x")

            def upd(text, on_point, _l=readout):
                try:
                    if text is None:
                        _l.config(text=idle, fg=TEXT_MUTED, bg=PANEL_ALT)
                    elif on_point:
                        _l.config(text="ON A DATA POINT   " + text, fg="#111827", bg="#fde047")
                    else:
                        _l.config(text="CURSOR   " + text, fg="white", bg="#0284c7")
                except Exception:
                    pass

            leg_row = tk.Frame(result, bg=PANEL_ALT)
            leg_row.pack(side="bottom", fill="x", padx=6, pady=(0, 6))
            for cidx, (ttl, items) in enumerate(legend_panels):
                leg_row.grid_columnconfigure(cidx, weight=1, uniform="lg")
                card = tk.Frame(leg_row, bg=PANEL, highlightthickness=1, highlightbackground=TEXT_MUTED)
                card.grid(row=0, column=cidx, sticky="nsew", padx=3)
                tk.Label(card, text=("Legend — " + ttl) if ttl else "Legend", bg=PANEL, fg=ACCENT,
                         font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x", padx=8, pady=(4, 2))
                for lbl, colr in items:
                    row_ = tk.Frame(card, bg=PANEL)
                    row_.pack(fill="x", padx=8, pady=1)
                    tk.Frame(row_, bg=colr or ACCENT, width=12, height=12, highlightthickness=1,
                             highlightbackground=TEXT_MUTED).pack(side="left", padx=(0, 6))
                    tk.Label(row_, text=_tw.shorten(str(lbl), 110, placeholder="…"), bg=PANEL, fg=TEXT,
                             font=("Segoe UI", 9), anchor="w").pack(side="left")
            canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
            if not side:
                pts = np.vstack([dt[["x", "y", "z"]].to_numpy(dtype=float) for _d, dt in series]) if is3d else None
                state["inter"] = GraphInteraction(canvas, fig, axes[0], is_3d=is3d, points_3d=pts,
                                                  readout_cb=upd)
            else:
                def _upd_side(text, on_point, _u=upd):
                    if text is not None:
                        _u(text, on_point)

                inters = []
                for k, ax in enumerate(axes):
                    dt = series[k][1]
                    pts_k = dt[["x", "y", "z"]].to_numpy(dtype=float) if is3d else None
                    inters.append(GraphInteraction(canvas, fig, ax, is_3d=is3d, points_3d=pts_k,
                                                   readout_cb=_upd_side))

                def _side_motion(ev, _axes=tuple(axes)):
                    if ev.inaxes not in _axes:
                        upd(None, False)

                cid_m = canvas.mpl_connect("motion_notify_event", _side_motion)

                class _Multi:
                    def disconnect(self_):
                        for it in inters:
                            it.disconnect()
                        try:
                            canvas.mpl_disconnect(cid_m)
                        except Exception:
                            pass

                state["inter"] = _Multi()

        for i in range(n):
            cols.append(make_column(i))

        gen = tk.Frame(page, bg=PANEL)
        gen.pack(side="top", fill="x", padx=12, pady=(4, 4))
        ttk.Button(gen, text="\U0001F680 Generate Visualization", style="Accent.TButton",
                   command=generate).pack(side="left")
        tk.Label(gen, text="Layout", bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=(16, 4))
        ttk.Combobox(gen, textvariable=layout_var, state="readonly", width=22, font=FONT_SMALL,
                     values=["Overlay in one graph", "Side by side"]).pack(side="left")

        def _redraw_if_shown():
            if state["inter"] is not None:
                generate()
        register_theme_redraw(win, _redraw_if_shown)
        ttk.Checkbutton(gen, text="Multiply X-Axis by -1", variable=flipx_var,
                        command=_redraw_if_shown).pack(side="left", padx=(16, 4))
        ttk.Checkbutton(gen, text="Multiply Y-Axis by -1", variable=flipy_var,
                        command=_redraw_if_shown).pack(side="left", padx=(4, 0))
        result = tk.Frame(page, bg=PANEL_ALT, height=640)
        result.pack(side="top", fill="x", padx=12, pady=(4, 14))
        result.pack_propagate(False)
        tk.Label(result, text="Your visualization appears here after you press Generate Visualization.",
                 bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT).pack(expand=True)

        for cb in combos.values():
            cb.bind("<<ComboboxSelected>>", lambda _e: graph_options() if not state["locked"] else None)
        refresh_lock_labels()
        win.protocol("WM_DELETE_WINDOW", lambda: (state["inter"] and state["inter"].disconnect(), win.destroy()))

    def _open_compare_params(self):
        win = tk.Toplevel(self)
        win.title("Compare using parameters")
        win.configure(bg=PANEL)
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        w, h = min(sw - 40, 1440), min(sh - 80, 880)
        win.geometry(f"{w}x{h}+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 3)}")
        win.minsize(1100, 640)
        win.transient(self.winfo_toplevel())

        st = {"entries": [], "params": {}, "stop": False, "scanning": False, "total": 0, "done": 0,
              "fig": None, "inter": None, "last_agg": 0}
        flipx_var, flipy_var = tk.BooleanVar(value=False), tk.BooleanVar(value=False)
        groups = list(self.group_combo["values"])
        AX = ("x", "y", "z")

        main = tk.Frame(win, bg=PANEL)
        main.pack(fill="both", expand=True, padx=10, pady=10)
        left = tk.Frame(main, bg=PANEL, width=520)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        right = tk.Frame(main, bg=PANEL)
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        tk.Label(left, text="1. Parameters found in every file", bg=PANEL, fg=ACCENT,
                 font=FONT_BOLD).pack(anchor="w")
        tk.Label(left, text="The list is filled automatically from every file in every group and cell "
                            "(press Refresh to re-read). Double-click a parameter to put it on the next free axis.",
                 bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL, wraplength=500, justify="left").pack(anchor="w", pady=(2, 6))
        srow = tk.Frame(left, bg=PANEL)
        srow.pack(fill="x")
        scan_btn = ttk.Button(srow, text="\u21BB Refresh", style="Accent.TButton", command=lambda: start_scan())
        scan_btn.pack(side="left")
        stop_btn = ttk.Button(srow, text="Stop", style="Ghost.TButton", state="disabled",
                              command=lambda: st.update(stop=True))
        stop_btn.pack(side="left", padx=(6, 10))
        prog = ttk.Progressbar(srow, mode="determinate")
        prog.pack(side="left", fill="x", expand=True)
        status = tk.Label(left, text="Loading parameters\u2026", bg=PANEL,
                          fg=TEXT_MUTED, font=FONT_SMALL, anchor="w", justify="left", wraplength=500)
        status.pack(fill="x", pady=(4, 4))
        qrow = tk.Frame(left, bg=PANEL)
        qrow.pack(fill="x", pady=(0, 4))
        tk.Label(qrow, text="\U0001F50D Filter:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
        pq = tk.StringVar()
        ttk.Entry(qrow, textvariable=pq, font=FONT).pack(side="left", fill="x", expand=True, padx=6)
        tw = tk.Frame(left, bg=PANEL)
        tw.pack(fill="both", expand=True)
        ptree = ttk.Treeview(tw, columns=("p", "n", "lo", "hi"), show="headings", selectmode="browse", height=9)
        for cid, head, wd, anc in (("p", "Parameter", 190, "w"), ("n", "In files", 60, "center"),
                                   ("lo", "Min", 110, "e"), ("hi", "Max", 110, "e")):
            ptree.heading(cid, text=head)
            ptree.column(cid, width=wd, anchor=anc, stretch=(cid == "p"))
        psb = ttk.Scrollbar(tw, orient="vertical", command=ptree.yview)
        ptree.configure(yscrollcommand=psb.set)
        ptree.pack(side="left", fill="both", expand=True)
        psb.pack(side="left", fill="y")

        tk.Label(left, text="2. Axes and limits", bg=PANEL, fg=ACCENT, font=FONT_BOLD).pack(anchor="w", pady=(10, 2))
        axbox = tk.Frame(left, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
        axbox.pack(fill="x")
        ui = {}
        for k in AX:
            card = tk.Frame(axbox, bg=PANEL_ALT)
            card.pack(fill="x", padx=10, pady=(8, 2))
            r1 = tk.Frame(card, bg=PANEL_ALT)
            r1.pack(fill="x")
            tk.Label(r1, text=f"{k.upper()}-Axis" + (" (optional - 3D)" if k == "z" else ""),
                     bg=PANEL_ALT, fg=TEXT, font=FONT_BOLD, width=18, anchor="w").pack(side="left")
            var = tk.StringVar()
            combo = ttk.Combobox(r1, textvariable=var, state="readonly", font=FONT_SMALL, values=[""])
            combo.pack(side="left", fill="x", expand=True)
            use = ttk.Button(r1, text="← Use selected", style="Ghost.TButton", width=13,
                             command=lambda k=k: use_selected(k))
            use.pack(side="left", padx=(6, 0))
            r2 = tk.Frame(card, bg=PANEL_ALT)
            r2.pack(fill="x", pady=(3, 0))
            auto = tk.BooleanVar(value=True)
            mn, mx, lg = tk.StringVar(), tk.StringVar(), tk.BooleanVar(value=False)
            ac = ttk.Checkbutton(r2, text="Auto", variable=auto, command=lambda k=k: auto_toggle(k))
            ac.pack(side="left")
            tk.Label(r2, text="Min", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left", padx=(8, 2))
            e1 = ttk.Entry(r2, textvariable=mn, width=11, font=FONT_SMALL)
            e1.pack(side="left")
            tk.Label(r2, text="Max", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left", padx=(8, 2))
            e2 = ttk.Entry(r2, textvariable=mx, width=11, font=FONT_SMALL)
            e2.pack(side="left")
            info = tk.Label(card, text="No parameter chosen", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL,
                            anchor="w", justify="left", wraplength=480)
            info.pack(fill="x", pady=(2, 0))
            ui[k] = dict(var=var, combo=combo, auto=auto, mn=mn, mx=mx, log=lg, info=info, e1=e1, e2=e2)
            e1.config(state="disabled")
            e2.config(state="disabled")
        brow = tk.Frame(axbox, bg=PANEL_ALT)
        brow.pack(fill="x", padx=10, pady=(6, 10))
        ttk.Button(brow, text="↔ Use full data range", style="Ghost.TButton",
                   command=lambda: full_range()).pack(side="left")
        ttk.Button(brow, text="↺ Clear axes", style="Ghost.TButton",
                   command=lambda: clear_axes()).pack(side="left", padx=6)

        tk.Label(right, text="3. Files that contain the chosen parameters", bg=PANEL, fg=ACCENT,
                 font=FONT_BOLD).pack(anchor="w")
        frow = tk.Frame(right, bg=PANEL)
        frow.pack(fill="x", pady=(4, 4))
        gq, cq = tk.StringVar(), tk.StringVar()
        tk.Label(frow, text="Group", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left")
        ttk.Entry(frow, textvariable=gq, width=9, font=FONT_SMALL).pack(side="left", padx=(4, 12))
        tk.Label(frow, text="Cell", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left")
        ttk.Entry(frow, textvariable=cq, width=9, font=FONT_SMALL).pack(side="left", padx=(4, 12))
        count_lbl = tk.Label(frow, text="", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL)
        count_lbl.pack(side="right")
        ttk.Button(frow, text="Clear selection", style="Ghost.TButton",
                   command=lambda: ftree.selection_remove(ftree.get_children())).pack(side="right", padx=4)
        ttk.Button(frow, text="Select all", style="Ghost.TButton",
                   command=lambda: ftree.selection_set(ftree.get_children())).pack(side="right")
        fw = tk.Frame(right, bg=PANEL)
        fw.pack(fill="x")
        ftree = ttk.Treeview(fw, columns=("g", "c", "f", "soc"), show="headings", selectmode="extended", height=6)
        for cid, head, wd, anc in (("g", "Group", 70, "center"), ("c", "Cell", 70, "center"),
                                   ("f", "File", 640, "w"), ("soc", "SOC", 70, "center")):
            ftree.heading(cid, text=head)
            ftree.column(cid, width=wd, anchor=anc, stretch=(cid == "f"))
        fsb = ttk.Scrollbar(fw, orient="vertical", command=ftree.yview)
        ftree.configure(yscrollcommand=fsb.set)
        enable_shift_arrow_select(ftree)
        ftree.pack(side="left", fill="x", expand=True)
        fsb.pack(side="left", fill="y")

        crow = tk.Frame(right, bg=PANEL)
        crow.pack(fill="x", pady=(8, 4))
        tk.Label(crow, text="Graph", bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
        gvar = tk.StringVar()
        gcombo = ttk.Combobox(crow, textvariable=gvar, state="readonly", width=18, font=FONT_SMALL)
        gcombo.pack(side="left", padx=(6, 12))
        ttk.Button(crow, text="Generate Comparison", style="Accent.TButton",
                   command=lambda: generate()).pack(side="left")
        ttk.Button(crow, text="Close", style="Ghost.TButton", command=win.destroy).pack(side="right")

        def _redraw_if_shown():
            if st["inter"] is not None:
                generate()
        register_theme_redraw(win, _redraw_if_shown)
        ttk.Checkbutton(crow, text="Multiply X-Axis by -1", variable=flipx_var,
                        command=_redraw_if_shown).pack(side="left", padx=(14, 4))
        ttk.Checkbutton(crow, text="Multiply Y-Axis by -1", variable=flipy_var,
                        command=_redraw_if_shown).pack(side="left", padx=(4, 0))
        note = tk.Label(right, text="", bg=PANEL, fg="#f2b134", font=FONT_SMALL, anchor="w",
                        justify="left", wraplength=800)
        note.pack(fill="x")
        gframe = tk.Frame(right, bg=PANEL_ALT)
        gframe.pack(fill="both", expand=True, pady=(4, 0))
        tk.Label(gframe, text="Pick X / Y (and Z), choose files, then Generate Comparison.",
                 bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT).pack(expand=True)

        def chosen():
            return [ui[k]["var"].get() for k in AX if ui[k]["var"].get()]

        def matching_entries():
            ch = chosen()
            if not ch:
                return []
            return [(i, e) for i, e in enumerate(st["entries"]) if all(p in e["cols"] for p in ch)]

        def fill_params(_e=None):
            q = pq.get().strip().lower()
            ptree.delete(*ptree.get_children())
            for p in sorted(st["params"], key=_natural_key):
                if q and q not in p.lower():
                    continue
                d = st["params"][p]
                ptree.insert("", "end", iid=p, values=(p, d["n"], self._fmt_limit_value(d["lo"]),
                                                       self._fmt_limit_value(d["hi"])))
            combos = [""] + sorted(st["params"], key=_natural_key)
            for k in AX:
                ui[k]["combo"]["values"] = combos

        pq.trace_add("write", fill_params)

        def aggregate():
            params = {}
            for e in st["entries"]:
                for p, (lo, hi, _n) in e["cols"].items():
                    d = params.setdefault(p, {"n": 0, "lo": lo, "hi": hi})
                    d["n"] += 1
                    d["lo"], d["hi"] = min(d["lo"], lo), max(d["hi"], hi)
            st["params"] = params
            fill_params()

        def scan_worker():
            tasks = []
            try:
                for g in groups:
                    for c in list_cells(g):
                        for f in list_cell_files(g, c, extensions=(".xlsx", ".xls", ".dta")):
                            tasks.append((g, c, f))
            except Exception:
                pass
            st["total"] = len(tasks)
            for i, (g, c, f) in enumerate(tasks):
                if st["stop"]:
                    break
                path = os.path.join(cell_dir(g, c), f)
                try:
                    df, _l = combine_curve_sheets(load_dataframes_from_cell_file(path))
                except Exception:
                    df = None
                st["done"] = i + 1
                if df is None:
                    continue
                cols = {}
                for col in df.columns:
                    s = pd.to_numeric(df[col], errors="coerce").dropna()
                    if len(s):
                        cols[str(col)] = (float(s.min()), float(s.max()), len(s))
                if cols:
                    st["entries"].append({"g": g, "c": c, "f": f, "path": path, "cols": cols})
            st["scanning"] = False

        def poll():
            if not win.winfo_exists():
                return
            if st["scanning"]:
                tot = max(1, st["total"])
                prog.config(maximum=tot, value=st["done"])
                status.config(text=f"Loading parameters… {st['done']:,} of {st['total']:,} files "
                                   f"({len(st['entries']):,} with curve data)")
                now = time.time()
                if st["entries"] and now - st["last_agg"] > 1.0:
                    st["last_agg"] = now
                    aggregate()
                win.after(200, poll)
            else:
                scan_btn.config(state="normal")
                stop_btn.config(state="disabled")
                aggregate()
                prog.config(value=prog["maximum"])
                status.config(text=f"{len(st['params']):,} different parameters found in "
                                   f"{len(st['entries']):,} files"
                                   + (" (stopped early)" if st["stop"] else "."))
                on_axis_change()

        def start_scan():
            if st["scanning"]:
                return
            st.update(entries=[], params={}, stop=False, scanning=True, total=0, done=0, last_agg=0)
            scan_btn.config(state="disabled")
            stop_btn.config(state="normal")
            ptree.delete(*ptree.get_children())
            threading.Thread(target=scan_worker, daemon=True).start()
            poll()

        def use_selected(k):
            sel = ptree.selection()
            if sel:
                ui[k]["var"].set(sel[0])
                on_axis_change()

        def on_dbl(_e=None):
            sel = ptree.selection()
            if not sel:
                return
            for k in AX:
                if not ui[k]["var"].get():
                    ui[k]["var"].set(sel[0])
                    break
            on_axis_change()

        ptree.bind("<Double-1>", on_dbl)

        def auto_toggle(k):
            u = ui[k]
            has = bool(u["var"].get())
            s = "disabled" if (u["auto"].get() or not has) else "normal"
            u["e1"].config(state=s)
            u["e2"].config(state=s)

        def refresh_ranges():
            m = matching_entries()
            for k in AX:
                u = ui[k]
                p = u["var"].get()
                if not p:
                    u["info"].config(text="No parameter chosen")
                    if u["auto"].get():
                        u["mn"].set("")
                        u["mx"].set("")
                    auto_toggle(k)
                    continue
                if m:
                    lo = min(e["cols"][p][0] for _i, e in m)
                    hi = max(e["cols"][p][1] for _i, e in m)
                    u["info"].config(text=f"{p}  —  data range in {len(m)} file(s): "
                                          f"{self._fmt_limit_value(lo)} to {self._fmt_limit_value(hi)}")
                    if u["auto"].get():
                        u["mn"].set(self._fmt_limit_value(lo).replace(",", ""))
                        u["mx"].set(self._fmt_limit_value(hi).replace(",", ""))
                else:
                    u["info"].config(text=f"{p}  —  no file contains all chosen parameters")
                auto_toggle(k)

        def refresh_files(_e=None):
            ftree.delete(*ftree.get_children())
            m = matching_entries()
            shown = 0
            for i, e in m:
                if gq.get().strip() and not self._id_matches_simple(gq.get(), e["g"]):
                    continue
                if cq.get().strip() and not self._id_matches_simple(cq.get(), e["c"]):
                    continue
                p = parse_data_filename(e["f"])
                ftree.insert("", "end", iid=str(i), values=(short_group(e["g"]), short_cell(e["c"]),
                                                            p["name"], f"SOC{p['soc']}" if p["soc"] else ""))
                shown += 1
            kids = ftree.get_children()
            ftree.selection_set(kids[:20])
            count_lbl.config(text=(f"{shown:,} file(s) match" if chosen() else "Choose a parameter first"))

        def graph_options():
            opts = (["3D Scatter Plot", "3D Line Plot"] if ui["z"]["var"].get()
                    else list(self.COMPARE_GRAPHS))
            gcombo["values"] = opts
            if gvar.get() not in opts:
                gvar.set(opts[0] if ui["z"]["var"].get() else self.COMPARE_GRAPHS[1])

        def on_axis_change(_e=None):
            refresh_ranges()
            refresh_files()
            graph_options()

        for k in AX:
            ui[k]["combo"].bind("<<ComboboxSelected>>", on_axis_change)
        gq.trace_add("write", refresh_files)
        cq.trace_add("write", refresh_files)

        def full_range():
            for k in AX:
                ui[k]["auto"].set(True)
            refresh_ranges()

        def clear_axes():
            for k in AX:
                ui[k]["var"].set("")
                ui[k]["auto"].set(True)
                ui[k]["mn"].set("")
                ui[k]["mx"].set("")
            on_axis_change()

        def read_limits():
            out = {}
            for k in AX:
                u = ui[k]
                if not u["var"].get() or u["auto"].get():
                    continue
                lo = hi = None
                for raw, nm in ((u["mn"].get().strip(), "Min"), (u["mx"].get().strip(), "Max")):
                    if not raw:
                        continue
                    try:
                        v = _robust_atof(raw)
                    except Exception:
                        messagebox.showerror("Invalid limit", f"{k.upper()}-Axis {nm} '{raw}' is not a number.",
                                             parent=win)
                        return None
                    if nm == "Min":
                        lo = v
                    else:
                        hi = v
                if lo is not None and hi is not None and lo >= hi:
                    messagebox.showerror("Invalid limit", f"{k.upper()}-Axis: Min must be smaller than Max.",
                                         parent=win)
                    return None
                out[k] = (lo, hi)
            return out

        def generate():
            xp, yp, zp = (ui[k]["var"].get() for k in AX)
            if not xp or not yp:
                messagebox.showwarning("Compare", "Choose at least an X-Axis and a Y-Axis parameter.", parent=win)
                return
            sel = [int(i) for i in ftree.selection()]
            if not sel:
                messagebox.showwarning("Compare", "Select at least one file in the list.", parent=win)
                return
            lims = read_limits()
            if lims is None:
                return
            graph = gvar.get()
            is3d = bool(zp)
            if len(sel) > 20:
                sel = sel[:20]
                note.config(text="Only the first 20 selected files are drawn.")
            else:
                note.config(text="")
            if st["inter"] is not None:
                try:
                    st["inter"].disconnect()
                except Exception:
                    pass
                st["inter"] = None
            for ch in gframe.winfo_children():
                ch.destroy()
            win.config(cursor="watch")
            win.update_idletasks()
            from matplotlib.figure import Figure
            fig = Figure(figsize=(9, 6), dpi=100, facecolor=PANEL)
            ax = fig.add_subplot(111, projection="3d") if is3d else fig.add_subplot(111)
            ax.set_facecolor(PANEL_ALT)
            names = [xp, yp] + ([zp] if is3d else [])
            skipped, datasets, pts = [], [], []
            for n_i, idx in enumerate(sel):
                e = st["entries"][idx]
                label = self._compare_label(e["g"], e["c"], e["f"])
                try:
                    df, _l = load_curve_data(e["path"])
                    keys = [self._col_key(df, nm) for nm in names]
                    data = pd.DataFrame({nm: pd.to_numeric(df[kk], errors="coerce")
                                         for nm, kk in zip(["x", "y", "z"], keys)}).dropna()
                except Exception:
                    skipped.append(label)
                    continue
                for key, (lo, hi) in lims.items():
                    if lo is not None:
                        data = data[data[key] >= lo]
                    if hi is not None:
                        data = data[data[key] <= hi]
                if data.empty:
                    skipped.append(label)
                    continue
                if flipx_var.get():
                    data["x"] = -data["x"]
                if flipy_var.get():
                    data["y"] = -data["y"]
                color = OPTIMIZED_LINE_PALETTE[n_i % len(OPTIMIZED_LINE_PALETTE)]
                mk = self.COMPARE_MARKERS[n_i % len(self.COMPARE_MARKERS)]
                datasets.append({"label": label, "group": e["g"], "cell": e["c"], "file": e["f"]})
                if is3d:
                    if graph == "3D Line Plot":
                        ax.plot(data["x"], data["y"], data["z"], color=color, linewidth=1.6, label=label)
                    else:
                        ax.scatter(data["x"], data["y"], data["z"], color=color, s=14, alpha=0.75, label=label)
                    pts.append(data[["x", "y", "z"]].to_numpy(dtype=float))
                else:
                    self._draw_compare_series(ax, data["x"], data["y"], graph, color, mk, label)
            win.config(cursor="")
            if not datasets:
                tk.Label(gframe, text="No values fall inside your limits (or the files could not be read).",
                         bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT).pack(expand=True)
                return
            xl = xp + (" (\u00D7 -1)" if flipx_var.get() else "")
            yl = yp + (" (\u00D7 -1)" if flipy_var.get() else "")
            ax.set_xlabel(xl)
            ax.set_ylabel(yl)
            if is3d:
                ax.set_zlabel(zp)
            ax.set_title(f"{xl} vs {yl}" + (f" vs {zp}" if is3d else "") + f"  —  {len(datasets)} file(s)")
            if is3d:
                ax.xaxis.set_pane_color((0, 0, 0, 0))
                ax.yaxis.set_pane_color((0, 0, 0, 0))
                ax.zaxis.set_pane_color((0, 0, 0, 0))
                ax.title.set_color(TEXT)
                for a_ in (ax.xaxis, ax.yaxis, ax.zaxis):
                    a_.label.set_color(TEXT)
                ax.tick_params(colors=TEXT, labelsize=8)
            else:
                self._style_compare_axes(ax)
            for k, setter in (("x", ax.set_xlim), ("y", ax.set_ylim)):
                if k in lims:
                    cur = ax.get_xlim() if k == "x" else ax.get_ylim()
                    lo_l, hi_l = lims[k]
                    if (k == "x" and flipx_var.get()) or (k == "y" and flipy_var.get()):
                        lo_l, hi_l = (None if hi_l is None else -hi_l), (None if lo_l is None else -lo_l)
                    setter(cur[0] if lo_l is None else lo_l,
                           cur[1] if hi_l is None else hi_l)
            if is3d and "z" in lims:
                cur = ax.get_zlim()
                ax.set_zlim(cur[0] if lims["z"][0] is None else lims["z"][0],
                            cur[1] if lims["z"][1] is None else lims["z"][1])
            if not is3d:
                for k, setter in (("x", ax.set_xscale), ("y", ax.set_yscale)):
                    if ui[k]["log"].get() and not (flipx_var.get() if k == "x" else flipy_var.get()):
                        try:
                            setter("log")
                        except Exception:
                            pass
            import textwrap as _tw
            hs, ls = ax.get_legend_handles_labels()
            fig.subplots_adjust(left=0.09, right=0.97, top=0.92, bottom=0.11)
            leg_items = []
            for h_, l_ in zip(hs, ls):
                try:
                    import matplotlib.colors as _mc
                    c_ = h_.get_color() if hasattr(h_, "get_color") else h_.get_facecolor()
                    if hasattr(c_, "__len__") and not isinstance(c_, str) and len(c_) and hasattr(c_[0], "__len__"):
                        c_ = c_[0]
                    leg_items.append(_mc.to_hex(c_))
                except Exception:
                    leg_items.append(None)
            canvas = FigureCanvasTkAgg(fig, master=gframe)
            canvas.draw()
            holder = ttk.Frame(gframe, style="Panel.TFrame")
            holder.pack(side="top", fill="x")
            nav = SimpleNavigationToolbar(canvas, holder)
            do_save = lambda: self._save_compare_figure(win, fig, ax, datasets, friendly_legend=True)
            nav.save_handler = do_save
            nav.update()
            idle = "Move the mouse over the graph to see its coordinates"
            readout = CoordBanner(gframe, text=idle)
            readout.pack(side="top", fill="x")

            def upd(text, on_point, _l=readout):
                try:
                    if text is None:
                        _l.config(text=idle, fg=TEXT_MUTED, bg=PANEL_ALT)
                    elif on_point:
                        _l.config(text="ON A DATA POINT   " + text, fg="#111827", bg="#fde047")
                    else:
                        _l.config(text="CURSOR   " + text, fg="white", bg="#0284c7")
                except Exception:
                    pass

            self._build_compare_param_legend(gframe, datasets, leg_items).pack(side="bottom", fill="x", padx=4, pady=(4, 0))
            canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
            st["inter"] = GraphInteraction(canvas, fig, ax, is_3d=is3d,
                                           points_3d=(np.vstack(pts) if is3d and pts else None),
                                           readout_cb=upd)
            if skipped:
                note.config(text=note.cget("text") + ("  " if note.cget("text") else "")
                            + "No data inside limits / unreadable: " + ", ".join(skipped[:4])
                            + (" …" if len(skipped) > 4 else ""))

        def on_close():
            st["stop"] = True
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", on_close)
        graph_options()
        refresh_ranges()
        win.after(50, start_scan)

    def _build_compare_param_legend(self, parent, datasets, colors):
        """Neat legend card for 'Compare using parameters': one row per file with
        its colour swatch and SOC / Dimension / Group / Cell / Cell Format /
        No. of Cycles / Bought Date / File Name. Scrolls when there are many files."""
        bg = PANEL_ALT
        outer = tk.Frame(parent, bg=bg, highlightthickness=1, highlightbackground=TEXT_MUTED)
        tk.Label(outer, text="\U0001F4CB  Legend", bg=bg, fg=ACCENT, font=("Segoe UI", 10, "bold"),
                 anchor="w").pack(fill="x", padx=10, pady=(6, 2))
        tk.Frame(outer, bg=TEXT_MUTED, height=1).pack(fill="x", padx=10, pady=(0, 4))
        body = tk.Frame(outer, bg=bg)
        body.pack(fill="x", padx=4, pady=(0, 6))
        cv = tk.Canvas(body, bg=bg, highlightthickness=0, height=min(150, 30 + 34 * len(datasets)))
        sb = ttk.Scrollbar(body, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=sb.set)
        if len(datasets) > 4:
            sb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(cv, bg=bg)
        win_id = cv.create_window((0, 0), window=inner, anchor="nw")
        cv.bind("<Configure>", lambda e: cv.itemconfigure(win_id, width=e.width))
        inner.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        for i, d in enumerate(datasets):
            _t, fields = self._compare_dataset_info(d)
            row = tk.Frame(inner, bg=bg)
            row.pack(fill="x", anchor="w", pady=2, padx=6)
            col = colors[i] if i < len(colors) else None
            tk.Frame(row, bg=col or ACCENT, width=14, height=14, highlightthickness=1,
                     highlightbackground=TEXT_MUTED).pack(side="left", padx=(0, 8), anchor="n", pady=2)
            det = FlowFrame(row, bg=bg, hgap=14, vgap=2)
            det.pack(side="left", fill="x", expand=True)
            for key, value, _ in fields:
                item = tk.Frame(det, bg=bg)
                det.add(item)
                tk.Label(item, text=f"{key}:", bg=bg, fg=TEXT_MUTED, font=("Segoe UI", 9, "bold")).pack(side="left")
                tk.Label(item, text=value if value else "not recorded", bg=bg,
                         fg=TEXT if value else TEXT_MUTED,
                         font=("Segoe UI", 9, "" if value else "italic")).pack(side="left", padx=(4, 0))
        return outer

    def _id_matches_simple(self, query, name):
        """Group / Cell filter used by the compare window: '1', 'g1', 'c01',
        'group 1' all work (same rules as the Search tab)."""
        return SearchTab._id_matches(query, name)

    SAVE_TYPES = [("PNG image (*.png)", "*.png"),
                  ("JPEG image (*.jpg)", "*.jpg *.jpeg"),
                  ("PDF document (*.pdf)", "*.pdf"),
                  ("MATLAB figure (*.fig)", "*.fig")]

    @staticmethod
    def _compare_default_name(datasets):
        """'g01c01 g02c02 g03c03 comparison' from the datasets being compared."""
        parts = []
        for d in datasets:
            g, c = str(d.get("group") or ""), str(d.get("cell") or "")
            if g or c:
                parts.append(re.sub(r"[^A-Za-z0-9]+", "", f"{short_group(g)}{short_cell(c)}").lower())
        return (" ".join(parts) + " comparison").strip() if parts else "comparison"

    def _compare_short_label(self, d):
        """One-line legend text for saved images: 'g01 / C01  |  NMC, PRISMATIC, 21700'."""
        group, cell = d.get("group") or "", d.get("cell") or ""
        gm = load_group_meta(group) if group else {}
        bits = [str(gm.get(k)).strip() for k in ("chemistry", "format", "dimension")
                if gm.get(k) not in (None, "")]
        head = f"{short_group(group)} / {short_cell(cell)}" if group else str(d.get("label", ""))
        return head + ("   |   " + ", ".join(bits) if bits else "")

    def _save_compare_figure(self, parent, fig, ax, datasets, friendly_legend=False):
        """Save a comparison graph as PNG, JPEG, PDF or MATLAB .fig, offering a
        default file name such as 'g01c01 g02c02 comparison'. With
        friendly_legend=True (big window, where the legend lives outside the
        figure) a legend naming each dataset is added to the saved file."""
        var = tk.StringVar()
        try:
            path = filedialog.asksaveasfilename(
                parent=parent, title="Save comparison graph",
                filetypes=self.SAVE_TYPES, typevariable=var,
                initialfile=self._compare_default_name(datasets) + ".png")
        except tk.TclError:
            path = filedialog.asksaveasfilename(
                parent=parent, title="Save comparison graph", defaultextension=".png",
                filetypes=self.SAVE_TYPES,
                initialfile=self._compare_default_name(datasets) + ".png")
        if not path:
            return
        ext = os.path.splitext(path)[1].lower()
        if ext not in (".png", ".jpg", ".jpeg", ".pdf", ".fig"):
            chosen = (var.get() or "").lower()
            ext = (".pdf" if "pdf" in chosen else ".jpg" if "jpeg" in chosen
                   else ".fig" if "matlab" in chosen else ".png")
            path += ext

        label_map = {d.get("label"): self._compare_short_label(d) for d in datasets}
        added_legend = None
        fig_notes = []
        try:
            if ext != ".fig" and not any(a.get_legend() for a in fig.axes):
                cmap, ordered = {}, []
                for a in fig.axes:
                    hs, ls = a.get_legend_handles_labels()
                    for h, l in zip(hs, ls):
                        if l not in cmap:
                            cmap[l] = _handle_hex(h)
                            ordered.append(cmap[l])
                rows = []
                for i, d in enumerate(datasets):
                    _t, fields = self._compare_dataset_info(d)
                    col = cmap.get(d.get("label")) or (ordered[i] if i < len(ordered) else None)
                    rows.append((col, [(k, v) for k, v, _ in fields]))
                added_legend = add_save_legend_card(fig, rows)
            if ext == ".fig":
                fig_notes = write_matlab_fig(path, fig, ax, label_map=label_map)
            else:
                kw = {"dpi": 200, "facecolor": fig.get_facecolor(), "bbox_inches": "tight"}
                if ext in (".jpg", ".jpeg"):
                    kw["pil_kwargs"] = {"quality": 95}
                fig.savefig(path, **kw)
        except Exception as exc:
            messagebox.showerror("Could not save", f"The graph could not be saved:\n{exc}", parent=parent)
            return
        finally:
            if added_legend is not None:
                try:
                    added_legend.remove()
                    fig.canvas.draw_idle()
                except Exception:
                    pass
        msg = f"Your graph was saved to:\n{path}"
        if fig_notes:
            msg += ("\n\nNote: some elements could not be converted to MATLAB:\n  - "
                    + "\n  - ".join(sorted(set(fig_notes))[:6]))
        messagebox.showinfo("Graph saved", msg, parent=parent)

    @staticmethod
    def _friendly_date(value):
        try:
            return datetime.datetime.strptime(str(value), "%Y-%m-%d").strftime("%d %b %Y")
        except Exception:
            return str(value) if value else ""

    def _compare_dataset_info(self, d):
        """Human-friendly facts about one compared dataset:
        (title, [(field, value, recorded_bool), ...])."""
        group, cell = d.get("group") or "", d.get("cell") or ""
        gm = load_group_meta(group) if group else {}
        cm = load_cell_meta(group, cell) if group and cell else {}
        title = f"{short_group(group)}  \u2022  {short_cell(cell)}" if group else str(d.get("label", ""))

        def val(v):
            return str(v).strip() if v not in (None, "") else ""
        fields = [(k, v, True) for k, v in
                  legend_detail_fields(group, cell, d.get("file") or "")]
        return title, fields

    def _build_compare_legend_frame(self, parent, legend_items, datasets, meta_parts):
        """Legend card for the compare big window: one block per dataset with
        its colour swatch, a plain 'Group \u2022 Cell' heading and its Chemistry /
        Format / Dimension / capacity / cycles / purchase date / file."""
        bg = PANEL_ALT
        frame = tk.Frame(parent, bg=bg, bd=1, relief="solid",
                         highlightthickness=1, highlightbackground=TEXT_MUTED)
        tk.Label(frame, text="\U0001F4CB  Legend \u2014 what is being compared", bg=bg, fg=ACCENT,
                 font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x", padx=12, pady=(8, 2))
        tk.Frame(frame, bg=TEXT_MUTED, height=1).pack(fill="x", padx=12, pady=(0, 6))
        content = tk.Frame(frame, bg=bg)
        content.pack(fill="x", padx=12, pady=(0, 10))

        colors = {lbl: col for lbl, col in legend_items}
        for d in datasets:
            title, fields = self._compare_dataset_info(d)
            row = tk.Frame(content, bg=bg)
            row.pack(fill="x", anchor="w", pady=3)
            tk.Frame(row, bg=colors.get(d.get("label")) or ACCENT, width=14, height=14,
                     highlightthickness=1, highlightbackground=TEXT_MUTED).pack(
                side="left", padx=(0, 8), anchor="n", pady=2)
            box = tk.Frame(row, bg=bg)
            box.pack(side="left", fill="x", expand=True)
            tk.Label(box, text=title, bg=bg, fg=TEXT, font=("Segoe UI", 10, "bold"),
                     anchor="w").pack(fill="x")
            det = FlowFrame(box, bg=bg, hgap=16, vgap=2)
            det.pack(fill="x", anchor="w")
            for key, value, _ in fields:
                item = tk.Frame(det, bg=bg)
                det.add(item)
                tk.Label(item, text=f"{key}:", bg=bg, fg=TEXT_MUTED,
                         font=("Segoe UI", 9, "bold")).pack(side="left")
                tk.Label(item, text=value if value else "not recorded", bg=bg,
                         fg=TEXT if value else TEXT_MUTED,
                         font=("Segoe UI", 9, "" if value else "italic")).pack(side="left", padx=(4, 0))
        if meta_parts:
            tk.Frame(content, bg=TEXT_MUTED, height=1).pack(fill="x", pady=(6, 4))
            meta_row = FlowFrame(content, bg=bg, hgap=18, vgap=2)
            meta_row.pack(fill="x", anchor="w")
            for part in meta_parts:
                key, sep, v = part.partition(":")
                item = tk.Frame(meta_row, bg=bg)
                meta_row.add(item)
                tk.Label(item, text=f"{key.strip()}:", bg=bg, fg=TEXT_MUTED,
                         font=("Segoe UI", 9, "bold")).pack(side="left")
                tk.Label(item, text=v.strip(), bg=bg, fg=TEXT,
                         font=("Segoe UI", 9)).pack(side="left", padx=(4, 0))
        return frame

    def _open_compare_popup(self, parent, datasets, xname, yname, graph):
        """Big window for a generated comparison - same features as the
        Visualization tab's Big Window: font size + family, legend on/off,
        live cursor coordinates, per-series colour picker, and the legend /
        details panel BELOW the graph."""
        popup = tk.Toplevel(parent)
        popup.title(f"Comparison \u2013 {graph}")
        popup.geometry(f"{min(1300, popup.winfo_screenwidth() - 60)}x{min(900, popup.winfo_screenheight() - 100)}+20+20")
        popup.minsize(820, 560)
        popup.configure(bg=PANEL)
        popup.transient(parent)

        font_size_var = tk.IntVar(value=12)
        font_family_var = tk.StringVar(value="Segoe UI")
        legend_var = tk.BooleanVar(value=True)
        state = {"colors": {}}
        FONT_CHOICES = ["Segoe UI", "Arial", "Calibri", "Times New Roman",
                        "Georgia", "Verdana", "Consolas", "Comic Sans MS"]

        from matplotlib.figure import Figure
        fig = Figure(figsize=(11.5, 7.0), dpi=100, facecolor=PANEL)
        ax = fig.add_subplot(111)

        canvas_frame = ttk.Frame(popup, style="Panel.TFrame")
        canvas = FigureCanvasTkAgg(fig, master=canvas_frame)

        idle_text = "Move the mouse over the graph to see its coordinates"
        coord_label = CoordBanner(popup, text=idle_text)

        def _update_readout(text, on_point, _lbl=coord_label, _idle=idle_text):
            try:
                if text is None:
                    _lbl.config(text=_idle, fg=TEXT_MUTED, bg=PANEL_ALT)
                elif on_point:
                    _lbl.config(text="ON A DATA POINT   " + text, fg="#111827", bg="#fde047")
                else:
                    _lbl.config(text="CURSOR   " + text, fg="white", bg="#0284c7")
            except Exception:
                pass

        interaction = {"obj": None}
        controls = ttk.Frame(popup, style="Panel.TFrame")
        controls.pack(side="top", fill="x", padx=12, pady=(10, 4))
        color_row = FlowFrame(popup, bg=PANEL, hgap=6, vgap=4)
        color_row.pack(side="top", fill="x", padx=12, pady=(0, 6))
        info_holder = ttk.Frame(popup, style="Panel.TFrame")
        info_holder.pack(side="bottom", fill="x", padx=12, pady=(4, 12))
        info_state = {"frame": None}

        meta_parts = [f"Datasets: {len(datasets)}", f"X: {xname}", f"Y: {yname}",
                      f"Graph Type: {graph}"]

        def _text_color_for(bg_hex):
            try:
                h = (bg_hex or "#3b82f6").lstrip("#")
                r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
                return "#000000" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff"
            except Exception:
                return "#ffffff"

        def build_color_row(series):
            color_row.clear()
            if not series:
                lb = tk.Label(color_row, text="Colour controls aren't available for this graph.",
                              bg=PANEL, fg=TEXT, font=FONT)
                color_row.add(lb)
                return
            lb = tk.Label(color_row, text=f"Series colors ({len(series)} of max 10):",
                          bg=PANEL, fg=TEXT, font=FONT)
            color_row.add(lb)
            import textwrap as _tw
            for i, sr in enumerate(series):
                color = sr["color"] or "#3b82f6"
                ds = next((d for d in datasets if d.get("label") == sr["label"]), None)
                short = (f"{ds['group']} / {ds['cell']}" if ds and ds.get("group")
                         else _tw.shorten(str(sr["label"]), width=14, placeholder="\u2026"))
                sw = tk.Button(color_row, text=short, bg=color, fg=_text_color_for(color),
                               activebackground=color, relief="raised", bd=1,
                               font=("Segoe UI", 8, "bold"), width=11,
                               command=lambda idx=i: pick_color(idx))
                color_row.add(sw)
                ToolTip(sw, f"Change the color of: {sr['label']}")

        def pick_color(idx):
            chooser = tk.Toplevel(popup)
            chooser.title("Choose Color")
            chooser.configure(bg=PANEL)
            chooser.transient(popup)
            chooser.resizable(False, False)
            chooser.grab_set()
            ttk.Label(chooser, text="Pick one of the 10 optimized colors:",
                      style="Panel.TLabel").pack(padx=12, pady=(12, 6), anchor="w")
            grid = ttk.Frame(chooser, style="Panel.TFrame")
            grid.pack(padx=12, pady=(0, 8))

            def _choose(c):
                state["colors"][idx] = c
                chooser.destroy()
                draw_plot()

            for i, c in enumerate(OPTIMIZED_LINE_PALETTE):
                b = tk.Button(grid, bg=c, activebackground=c, relief="raised", bd=2,
                              width=4, height=2, command=lambda c=c: _choose(c))
                b.grid(row=i // 5, column=i % 5, padx=4, pady=4)
                ToolTip(b, c)
            btn_row = ttk.Frame(chooser, style="Panel.TFrame")
            btn_row.pack(fill="x", padx=12, pady=(0, 12))
            ttk.Button(btn_row, text="Cancel", command=chooser.destroy).pack(side="right")
            chooser.update_idletasks()
            px = popup.winfo_rootx() + (popup.winfo_width() - chooser.winfo_width()) // 2
            py = popup.winfo_rooty() + (popup.winfo_height() - chooser.winfo_height()) // 2
            chooser.geometry(f"+{max(0, px)}+{max(0, py)}")

        def draw_plot():
            ax.clear()
            ax.set_facecolor(PANEL_ALT)
            self._create_comparison_plot(ax, datasets, xname, yname, graph)
            series = self._get_colorable_series(ax)
            for i, sr in enumerate(series):
                override = state["colors"].get(i)
                if override:
                    sr["apply"](override)
                    sr["color"] = override
            legend_items = self._strip_legend_for_panel(ax)
            if not legend_var.get():
                legend_items = []

            fs = max(6, font_size_var.get())
            ff = font_family_var.get() or "Segoe UI"
            ax.title.set_color(TEXT)
            ax.title.set_fontsize(fs + 3)
            ax.title.set_fontweight("bold")
            ax.title.set_fontfamily(ff)
            for lab in (ax.xaxis.label, ax.yaxis.label):
                lab.set_color(TEXT)
                lab.set_fontsize(fs)
                lab.set_fontfamily(ff)
            ax.tick_params(colors=TEXT, labelsize=max(6, fs - 2))
            for t in ax.get_xticklabels() + ax.get_yticklabels():
                t.set_fontfamily(ff)
            for spine in ax.spines.values():
                spine.set_edgecolor(TEXT_MUTED)
            try:
                fig.tight_layout(pad=2.2)
            except Exception:
                pass
            canvas.draw_idle()

            build_color_row(series)
            if info_state["frame"] is not None:
                info_state["frame"].destroy()
                info_state["frame"] = None
            if legend_var.get():
                info_state["frame"] = self._build_compare_legend_frame(
                    info_holder, legend_items, datasets, meta_parts)
                info_state["frame"].pack(fill="x")

            if interaction["obj"] is not None:
                interaction["obj"].disconnect()
            interaction["obj"] = GraphInteraction(canvas, fig, ax, readout_cb=_update_readout)

        ttk.Label(controls, text="Font size:", style="Panel.TLabel").pack(side="left", padx=(0, 4))
        font_spin = ttk.Spinbox(controls, from_=6, to=28, width=4, textvariable=font_size_var,
                                command=draw_plot)
        font_spin.pack(side="left", padx=(0, 18))
        font_spin.bind("<Return>", lambda e: draw_plot())
        font_spin.bind("<FocusOut>", lambda e: draw_plot())
        ttk.Label(controls, text="Font:", style="Panel.TLabel").pack(side="left", padx=(0, 4))
        font_combo = ttk.Combobox(controls, textvariable=font_family_var, values=FONT_CHOICES,
                                  width=15, state="readonly")
        font_combo.pack(side="left", padx=(0, 18))
        font_combo.bind("<<ComboboxSelected>>", lambda e: draw_plot())
        ttk.Checkbutton(controls, text="Legend on/off", variable=legend_var,
                        command=draw_plot).pack(side="left", padx=(0, 18))
        ttk.Button(controls, text="Close", command=popup.destroy).pack(side="right")
        do_save = lambda: self._save_compare_figure(popup, fig, ax, datasets, friendly_legend=True)
        save_btn = ttk.Button(controls, text="\U0001F4BE Save graph", command=do_save)
        save_btn.pack(side="right", padx=(0, 8))
        ToolTip(save_btn, "Save as PNG, JPEG, PDF or MATLAB .fig")

        coord_label.pack(side="top", fill="x", padx=12, pady=(0, 4))
        canvas_frame.pack(side="top", fill="both", expand=True, padx=12, pady=(0, 4))
        toolbar_frame = ttk.Frame(canvas_frame, style="Panel.TFrame")
        toolbar_frame.pack(side="top", fill="x")
        nav = SimpleNavigationToolbar(canvas, toolbar_frame)
        nav.save_handler = do_save
        nav.update()
        canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

        draw_plot()
        register_theme_redraw(popup, lambda: (fig.patch.set_facecolor(PANEL), draw_plot()))
        popup.lift()
        popup.focus_force()

    def _create_comparison_plot(self, ax, datasets, xname, yname, graph):
        """Draw exactly the given datasets on ax - one colour each. Returns a
        warning string if a dataset had to be skipped, else None."""
        series, skipped = [], []
        for i, d in enumerate(datasets):
            df = d["df"]
            xk, yk = self._col_key(df, xname), self._col_key(df, yname)
            if xk is None or yk is None:
                skipped.append(d["label"])
                continue
            pair = pd.DataFrame({"x": pd.to_numeric(df[xk], errors="coerce"),
                                 "y": pd.to_numeric(df[yk], errors="coerce")}).dropna()
            if pair.empty:
                skipped.append(d["label"])
                continue
            series.append({"label": d["label"], "x": pair["x"], "y": pair["y"],
                           "color": self.COMPARE_COLORS[i % len(self.COMPARE_COLORS)],
                           "marker": self.COMPARE_MARKERS[i % len(self.COMPARE_MARKERS)]})

        name = {"Impedance Plot": "Impedance Analysis",
                "Efficiency Plot": "Efficiency Analysis"}.get(graph, graph)
        for s in series:
            if graph == "Scatter Plot":
                ax.scatter(s["x"], s["y"], color=s["color"], alpha=0.7, marker=s["marker"],
                           s=38, label=s["label"], zorder=3)
            else:
                ax.plot(s["x"], s["y"], color=s["color"], linewidth=LINE_WIDTH, marker=s["marker"],
                        markersize=4, markevery=max(1, len(s["x"]) // 40),
                        label=s["label"], zorder=3)
        if graph == "Efficiency Plot" and series:
            ax.axhline(y=100, color="#f2b134", linestyle="--", alpha=0.85, label="100% reference")
        ax.set_xlabel(xname)
        ax.set_ylabel(yname)
        ax.set_title(f"{name} comparison: {xname} vs {yname}")
        ax.grid(True, alpha=0.3)
        if series:
            self._add_legend(ax, label_width=44)
        if skipped:
            return "Skipped (no numeric data): " + ", ".join(skipped)
        return None

    def _apply_limits_to_axes(self, ax, is_3d):
        """Apply the resolved limits to a matplotlib axes object."""
        limits = self._resolve_axis_limits()
        if not limits:
            self._apply_scale(ax, is_3d)
            return limits is not None
        self._apply_scale(ax, is_3d)

        swap_xy = (len(self.selected_params) == 1
                   and self.selected_graph in self.VERTICAL_1VAR_GRAPHS)

        setters = {"x": ax.set_xlim, "y": ax.set_ylim}
        getters = {"x": ax.get_xlim, "y": ax.get_ylim}
        if swap_xy:
            setters = {"x": ax.set_ylim, "y": ax.set_xlim}
            getters = {"x": ax.get_ylim, "y": ax.get_xlim}
        if is_3d and hasattr(ax, "set_zlim"):
            setters["z"] = ax.set_zlim
            getters["z"] = ax.get_zlim

        axis_objs = {"x": ax.xaxis, "y": ax.yaxis}
        if swap_xy:
            axis_objs = {"x": ax.yaxis, "y": ax.xaxis}
        if is_3d and hasattr(ax, "zaxis"):
            axis_objs["z"] = ax.zaxis

        for key, (lo, hi) in limits.items():
            setter = setters.get(key)
            if setter is None:
                continue
            cur_lo, cur_hi = getters[key]()
            new_lo = cur_lo if lo is None else lo
            new_hi = cur_hi if hi is None else hi
            try:
                setter(new_lo, new_hi)
            except Exception:
                pass
            self._force_endpoint_ticks(axis_objs.get(key),
                                       new_lo if lo is not None else None,
                                       new_hi if hi is not None else None)
        if not is_3d:
            self._lock_view_to_limits(ax, limits, swap_xy)
        hint = self._crowding_hint(ax, is_3d)
        if hint:
            self._update_status(hint, "#f2b134")
        return True

    @staticmethod
    def _lock_view_to_limits(ax, limits, swap_xy=False):
        """Clamp the visible range of `ax` to the user's Min/Max so the graph
        only ever shows data inside those limits."""
        inf = float("inf")
        bounds = {}
        for key, (lo, hi) in limits.items():
            if key == "z":
                continue
            target = ("y" if key == "x" else "x") if swap_xy else key
            bounds[target] = (-inf if lo is None else lo, inf if hi is None else hi)
        guard = {"busy": False}

        def make(target):
            get = ax.get_xlim if target == "x" else ax.get_ylim
            put = ax.set_xlim if target == "x" else ax.set_ylim
            blo, bhi = bounds[target]

            def clamp(_ax):
                if guard["busy"]:
                    return
                a, b = get()
                rev = a > b
                lo, hi = (b, a) if rev else (a, b)
                nlo, nhi = max(lo, blo), min(hi, bhi)
                if nlo >= nhi or (nlo == lo and nhi == hi):
                    return
                guard["busy"] = True
                try:
                    put((nhi, nlo) if rev else (nlo, nhi), emit=False, auto=False)
                finally:
                    guard["busy"] = False
            return clamp

        for target in bounds:
            cb = make(target)
            (ax.callbacks.connect("xlim_changed" if target == "x" else "ylim_changed", cb))
            cb(ax)

    @staticmethod
    def _force_endpoint_ticks(axis, lo, hi):
        """Add explicit ticks at the manual Min/Max so the exact limit values
        are labelled, dropping any automatic tick that would crowd them."""
        if axis is None or (lo is None and hi is None):
            return
        try:
            if getattr(axis, "get_scale", lambda: "linear")() != "linear":
                return
            from matplotlib.ticker import FixedLocator
            view_lo, view_hi = axis.get_view_interval()
            span = abs(view_hi - view_lo)
            if span == 0:
                return
            forced = [v for v in (lo, hi) if v is not None]
            ticks = [t for t in axis.get_ticklocs()
                     if min(view_lo, view_hi) <= t <= max(view_lo, view_hi)
                     and all(abs(t - f) > span * 0.06 for f in forced)]
            axis.set_major_locator(FixedLocator(sorted(set(ticks + forced))))
        except Exception:
            pass

    def _apply_axis_limits(self):
        """'Apply Limits' button - redraw the current graph with the new
        ranges (or just validate them if nothing has been plotted yet)."""
        if self._resolve_axis_limits() is None:
            return
        if self.viz_canvas is not None:
            self._generate_visualization()
        else:
            self._update_status("Limits saved \u2014 press Generate to plot", ACCENT)

    def _reset_axis_limits_fields(self):
        """Clear the limit boxes without triggering a redraw."""
        for key in ("x", "y", "z"):
            if key in self.limit_auto_vars:
                self.limit_auto_vars[key].set(True)
                self.limit_min_vars[key].set("")
                self.limit_max_vars[key].set("")
                self._on_limit_auto_toggled(key)
        self._update_limit_info()

    def _reset_axis_limits(self):
        """Put every axis back on Auto and clear the Min/Max boxes."""
        for key in ("x", "y", "z"):
            if key in self.limit_auto_vars:
                self.limit_auto_vars[key].set(True)
                self.limit_min_vars[key].set("")
                self.limit_max_vars[key].set("")
                self._on_limit_auto_toggled(key)
        if self.viz_canvas is not None:
            self._generate_visualization()
        else:
            self._update_status("Axis limits reset to Auto", TEXT_MUTED)

    def _build_step_graph(self, parent):
        """Build step 6: Graph selection."""
        step_frame = ttk.LabelFrame(parent, text="Step 6: Select Graph Type", style="Step.TLabelframe")
        step_frame.pack(fill="x", pady=(0, 14), padx=(4, 8), ipady=3)
        
        ttk.Label(step_frame, text="Available graphs", style="PanelBold.TLabel").pack(anchor="w", padx=10, pady=(10, 5))
        
        self.graph_var = tk.StringVar()
        self.graph_combo = ttk.Combobox(step_frame, textvariable=self.graph_var,
                                       state="disabled", font=FONT)
        self.graph_combo.pack(fill="x", padx=10, pady=(0, 10))
        self.graph_combo.bind("<<ComboboxSelected>>", self._on_graph_selected)
        
        ToolTip(self.graph_combo, "Select the type of graph to generate (unlocks after parameter selection)")
        
        self.graph_info_label = ttk.Label(step_frame, text="Select parameters to unlock graph options",
                                         style="Muted.TLabel")
        self.graph_info_label.pack(anchor="w", padx=10, pady=(0, 10))
        
        refresh_btn = ttk.Button(step_frame, text="🔄 Refresh Graphs", 
                               command=self._manual_graph_refresh,
                               style="Ghost.TButton")
        refresh_btn.pack(anchor="e", padx=10, pady=(0, 10))
        ToolTip(refresh_btn, "Click to refresh available graph options")
        
    def _manual_graph_refresh(self):
        """Manually refresh graph options."""
        self._update_graph_options()
        self._update_status("Graph options refreshed", ACCENT)
        

    def _build_generate_button(self, parent):
        """Build the generate visualization button."""
        step_frame = ttk.LabelFrame(parent, text="Step 7: Generate", style="Step.TLabelframe")
        step_frame.pack(fill="x", pady=(0, 14), padx=(4, 8), ipady=3)
        
        self.generate_btn = ttk.Button(step_frame, text="🚀 Generate Visualization",
                                       command=self._generate_visualization,
                                       state="disabled", style="Accent.TButton")
        self.generate_btn.pack(fill="x", padx=10, pady=(12, 6), ipady=4)
        
        ToolTip(self.generate_btn, "Generate the selected visualization (unlocks after graph selection)")
        
        self.clear_btn = ttk.Button(step_frame, text="🔄 Clear Selection",
                                    command=self._clear_selection,
                                    style="Ghost.TButton")
        self.clear_btn.pack(fill="x", padx=10, pady=(0, 12))
        ToolTip(self.clear_btn, "Clear all selections and reset the visualization")
        
    def _clear_selection(self):
        """Clear all selections and reset the visualization."""
        self.selected_group = ""
        self.selected_cell = ""
        self.current_sheet = None
        self.selected_params = []
        self.selected_graph = None
        self.current_data = None
        self.compare_sets = []
        self.compare_cfg = {}
        self._refresh_compare_button()
        
        self._update_status("Ready", TEXT_MUTED)
        
        self.group_combo.set('')
        if self.group_combo['values']:
            self.group_combo.current(0)
        
        self.cell_combo['values'] = []
        self.cell_combo.set('')
        self.cell_combo.config(state="disabled")
        
        self.file_combo['values'] = []
        self.file_combo.set('')
        self.file_combo.config(state="disabled")
        
        self._reset_axis_selection()
        
        self.graph_combo['values'] = []
        self.graph_combo.set('')
        self.graph_combo.config(state="disabled")
        self.graph_info_label.config(text="Select parameters to unlock graph options")
        
        self.generate_btn.config(state="disabled")
        
        self._clear_rotation_view()
        self._rot_angle = 0
        self._rot_key = None
        self._last_viz_data = None
        if self.viz_canvas:
            self.viz_canvas.get_tk_widget().destroy()
            self.viz_canvas = None
        if self.viz_toolbar:
            self.viz_toolbar.destroy()
            self.viz_toolbar = None
        if getattr(self, "viz_toolbar_frame", None):
            self.viz_toolbar_frame.destroy()
            self.viz_toolbar_frame = None
        if getattr(self, "viz_coord_label", None):
            self.viz_coord_label.destroy()
            self.viz_coord_label = None
        if getattr(self, "viz_legend_frame", None):
            self.viz_legend_frame.destroy()
            self.viz_legend_frame = None
        
        if self.viz_placeholder:
            self.viz_placeholder.destroy()
        self._build_viz_placeholder()
        
    def _build_viz_placeholder(self):
        """Build the visualization placeholder area."""
        self._clear_stats_panel()
        placeholder = ttk.Frame(self.viz_panel, style="Panel.TFrame")
        placeholder.pack(fill="both", expand=True)
        
        content_frame = ttk.Frame(placeholder, style="Panel.TFrame")
        content_frame.pack(expand=True)
        
        ttk.Label(content_frame, text="📊", font=("Segoe UI", 64)).pack(pady=(40, 20))
        ttk.Label(content_frame, text="Ready to Visualize Your Data",
                 style="Title.TLabel").pack(pady=(0, 10))
        ttk.Label(content_frame, text="Follow these steps to create stunning visualizations:",
                 style="Panel.TLabel").pack(pady=(0, 15))
        
        steps_frame = ttk.Frame(content_frame, style="Panel.TFrame")
        steps_frame.pack(pady=(0, 20))
        
        steps = [
            "Select a Group from your data",
            "Choose a Cell within the group",
            "Select a File (curve data is used automatically)",
            "Pick X / Y / (optional) Z axes to visualize",
            "(Optional) Set X / Y / Z axis limits, or leave them on Auto",
            "Select a Graph type based on your parameters",
            "Click Generate to create your visualization",
        ]

        for i, step in enumerate(steps, start=1):
            row = ttk.Frame(steps_frame, style="Panel.TFrame")
            row.pack(anchor="w", fill="x", pady=2)
            ttk.Label(row, text=f"{i}.", style="Muted.TLabel",
                      width=3).pack(side="left")
            ttk.Label(row, text=step, style="Muted.TLabel").pack(side="left")
        
        
        self.viz_placeholder = placeholder
        self.viz_canvas = None
        self.viz_toolbar = None
        self.viz_toolbar_frame = None
        self.viz_legend_frame = None
        self._viz_is_3d = False
        self._update_rotate_buttons()
        
    def refresh_available_data(self):
        """Re-scan the database/disk for groups, cells, and files without
        needing to restart the app. Called manually via the 'Refresh Data'
        button, and automatically whenever this tab is shown, so newly
        imported data (e.g. from the 'DTA -> SQL' tab) shows up right away.
        Preserves the current group/cell/file selection when it is still
        valid, and only resets downstream selections that no longer exist.
        """
        if not self.engine_root:
            return
        
        prev_group = self.selected_group
        prev_cell = self.selected_cell
        prev_file = self.file_var.get() if hasattr(self, "file_var") else ""
        
        try:
            groups = list_groups_from_db(self.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not refresh groups: {exc}")
            return
        self.group_combo['values'] = groups
        
        if prev_group and prev_group in groups:
            self.group_combo.set(prev_group)
            self.selected_group = prev_group
        elif groups:
            self.group_combo.current(0)
            self.selected_group = self.group_var.get()
            prev_cell = ""
        else:
            self.group_combo.set('')
            self.selected_group = ""
        
        self.cell_combo['values'] = []
        self.cell_combo.set('')
        self.cell_combo.config(state="disabled")
        if self.selected_group:
            try:
                cells = list_cells(self.selected_group)
            except Exception as exc:
                messagebox.showerror("Error", f"Could not refresh cells: {exc}")
                cells = []
            if cells:
                self.cell_combo['values'] = cells
                self.cell_combo.config(state="readonly")
                if prev_cell and prev_cell in cells:
                    self.cell_combo.set(prev_cell)
                    self.selected_cell = prev_cell
                else:
                    self.cell_combo.current(0)
                    self.selected_cell = self.cell_var.get()
                    prev_file = ""
            else:
                self.selected_cell = ""
        else:
            self.selected_cell = ""
        
        self.file_combo['values'] = []
        self.file_combo.set('')
        self.file_combo.config(state="disabled")
        if self.selected_group and self.selected_cell:
            try:
                files = list_cell_files(self.selected_group, self.selected_cell,
                                       extensions=(".xlsx", ".xls", ".dta"))
            except Exception as exc:
                messagebox.showerror("Error", f"Could not refresh files: {exc}")
                files = []
            if files:
                self.file_combo['values'] = files
                self.file_combo.config(state="readonly")
                if prev_file and prev_file in files:
                    self.file_combo.set(prev_file)
                else:
                    self.file_combo.current(0)
        
        self._update_status("Data refreshed", ACCENT)
        
    def _load_groups(self):
        """Load available groups from the database."""
        if not self.engine_root:
            return
            
        try:
            groups = list_groups_from_db(self.engine_root)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not load groups: {exc}")
            return
            
        self.group_combo['values'] = groups
            
    def _on_group_selected(self, event=None):
        """Handle group selection."""
        self.selected_group = self.group_var.get()
        self.selected_cell = ""
        self.current_sheet = None
        self.selected_params = []
        self.selected_graph = None
        
        self._update_status("Group selected - Choose cell", ACCENT)
        
        self.cell_combo['values'] = []
        self.cell_combo.set('')
        self.cell_combo.config(state="disabled")
        
        self.file_combo['values'] = []
        self.file_combo.set('')
        self.file_combo.config(state="disabled")
        
        self._reset_axis_selection()
        
        self.graph_combo['values'] = []
        self.graph_combo.set('')
        self.graph_combo.config(state="disabled")
        self.graph_info_label.config(text="Select parameters to unlock graph options")
        
        self.generate_btn.config(state="disabled")
        
        if self.selected_group:
            self._load_cells()
            
    def _update_status(self, text, color):
        """Update the visualization status indicator."""
        if hasattr(self, 'viz_status_label'):
            self.viz_status_label.config(text=text)
        if hasattr(self, 'viz_status_dot'):
            self.viz_status_dot.config(fg=color)
            
    def _load_cells(self):
        """Load available cells for the selected group."""
        if not self.selected_group:
            return
            
        try:
            cells = list_cells(self.selected_group)
        except Exception as exc:
            messagebox.showerror("Error", f"Could not load cells: {exc}")
            return
            
        if cells:
            self.cell_combo['values'] = cells
            self.cell_combo.config(state="readonly")
        else:
            self.cell_combo['values'] = []
            self.cell_combo.config(state="disabled")
            
    def _on_cell_selected(self, event=None):
        """Handle cell selection."""
        self.selected_cell = self.cell_var.get()
        self.current_sheet = None
        self.selected_params = []
        self.selected_graph = None
        
        self._update_status("Cell selected - Choose file", ACCENT)
        
        self.file_combo['values'] = []
        self.file_combo.set('')
        self.file_combo.config(state="disabled")
        
        self._reset_axis_selection()
        
        self.graph_combo['values'] = []
        self.graph_combo.set('')
        self.graph_combo.config(state="disabled")
        self.graph_info_label.config(text="Select parameters to unlock graph options")
        
        self.generate_btn.config(state="disabled")
        
        if self.selected_cell:
            self._load_files()
            
    def _load_files(self):
        """Load available files for the selected cell."""
        if not self.selected_group or not self.selected_cell:
            return
            
        try:
            files = list_cell_files(self.selected_group, self.selected_cell,
                                   extensions=(".xlsx", ".xls", ".dta"))
            if files:
                self.file_combo['values'] = files
                self.file_combo.config(state="readonly")
            else:
                self.file_combo['values'] = []
                self.file_combo.config(state="disabled")
        except Exception as exc:
            messagebox.showerror("Error", f"Could not load files: {exc}")
            self.file_combo['values'] = []
            self.file_combo.config(state="disabled")
            
    def receive_selection(self, group, cell, filename):
        """Fill Step 1-3 (group, cell, file) from the Data Processing tab. Parameters
        and graph are left for the user to choose. Returns True on success."""
        if not self.engine_root:
            messagebox.showwarning("Not connected",
                                   "Connect the Visualization tab to the database first, then transfer again.")
            return False
        self._load_groups()
        self.group_var.set(group)
        self._on_group_selected()
        self.cell_var.set(cell)
        self._on_cell_selected()
        self.file_var.set(filename)
        self._on_file_selected()
        self._update_status(f"Transferred: {short_group(group)} / {short_cell(cell)} / {filename} "
                            "\u2013 now choose parameters and graph", ACCENT)
        return True

    def _load_parameters(self):
        """Curve columns are loaded together with the file (see _load_sheets)."""
        self._load_sheets()

    def _update_param_count(self):
        """Update the axis-selection summary label."""
        count = len(self.selected_params)
        if count == 0:
            self.param_count_label.config(text="No axes selected")
        elif count == 1:
            self.param_count_label.config(text=f"X: {self.selected_params[0]}")
        elif count == 2:
            self.param_count_label.config(
                text=f"X: {self.selected_params[0]}   \u2022   Y: {self.selected_params[1]}")
        else:
            self.param_count_label.config(
                text=f"X: {self.selected_params[0]}   \u2022   Y: {self.selected_params[1]}   "
                     f"\u2022   Z: {self.selected_params[2]}")
        
    def _update_graph_options(self):
        """Update graph options based on how many axes are selected."""
        count = len(self.selected_params)
        
        if count == 0:
            self.graph_combo['values'] = []
            self.graph_combo.set('')
            self.graph_combo.config(state="disabled")
            self.graph_info_label.config(text="Select axes to unlock graph options")
            self.generate_btn.config(state="disabled")
            self.selected_graph = None
        elif count == 1:
            self.graph_combo['values'] = self.GRAPHS_1_VAR
            self.graph_combo.config(state="readonly")
            if self.GRAPHS_1_VAR:
                self.graph_combo.current(0)
                self.graph_var.set(self.GRAPHS_1_VAR[0])
                self.selected_graph = self.GRAPHS_1_VAR[0]
                self.generate_btn.config(state="!disabled")
            self.graph_info_label.config(text="X-Axis selected - Univariate graphs available")
        elif count == 2:
            self.graph_combo['values'] = self.GRAPHS_2_VAR
            self.graph_combo.config(state="readonly")
            if self.GRAPHS_2_VAR:
                self.graph_combo.current(0)
                self.graph_var.set(self.GRAPHS_2_VAR[0])
                self.selected_graph = self.GRAPHS_2_VAR[0]
                self.generate_btn.config(state="!disabled")
            self.graph_info_label.config(text="X & Y-Axis selected - Bivariate graphs available")
        else:
            self.graph_combo['values'] = self.GRAPHS_3_VAR
            self.graph_combo.config(state="readonly")
            if self.GRAPHS_3_VAR:
                self.graph_combo.current(0)
                self.graph_var.set(self.GRAPHS_3_VAR[0])
                self.selected_graph = self.GRAPHS_3_VAR[0]
                self.generate_btn.config(state="!disabled")
            self.graph_info_label.config(text="X, Y & Z-Axis selected - 3D graphs available")
            
        if self.selected_graph:
            self._update_status(f"Ready to generate {self.selected_graph}", ACCENT)
            
    def _on_graph_selected(self, event=None):
        """Handle graph selection."""
        self.selected_graph = self.graph_var.get()
        self._update_limit_info()
        
        if self.selected_graph and self.selected_params:
            self.generate_btn.config(state="!disabled")
            self._update_status(f"Ready to generate {self.selected_graph}", ACCENT)
        else:
            self.generate_btn.config(state="disabled")
            self._update_status("Complete selection to generate", TEXT_MUTED)
            
    def _flip_x_axis(self):
        """Multiply all numerical X-axis values by -1 and regenerate the graph."""
        if len(self.selected_params) < 1:
            messagebox.showinfo("Info", "This graph doesn't have an X-axis variable to flip.")
            return
        
        if self.current_data is None or self.current_data.empty:
            messagebox.showerror("Error", "No data available for visualization")
            return
        
        self.x_multiplier *= -1
        self._update_limit_info()
        
        if self.viz_canvas is not None:
            self._generate_visualization()
        
    def _flip_y_axis(self):
        """Multiply all numerical Y-axis values by -1 and regenerate the graph."""
        if len(self.selected_params) < 2:
            messagebox.showinfo("Info", "This graph doesn't have a Y-axis variable to flip.")
            return
        
        if self.current_data is None or self.current_data.empty:
            messagebox.showerror("Error", "No data available for visualization")
            return
        
        self.y_multiplier *= -1
        self._update_limit_info()
        
        if self.viz_canvas is not None:
            self._generate_visualization()
        
    def _build_rotate_bar(self):
        self._rot_angle = 0
        self._rot_label = None
        self._rot_photo = None
        self._rot_key = None
        self._spin_after = None
        self._viz_is_3d = False
        self._viz_idle_text = "Move the mouse over the graph to see its coordinates"

        bar = ttk.Frame(self.viz_panel, style="Panel.TFrame")
        bar.pack(side="top", fill="x")
        self.viz_rotate_bar = bar
        ttk.Label(bar, text="Rotate:", style="Muted.TLabel").pack(side="left", padx=(0, 6), pady=(0, 8))

        self._rot_btns = []
        self._rot_btns_3d = []

        def add(text, cmd, tip, only3d=False):
            b = ttk.Button(bar, text=text, command=cmd, width=8)
            b.pack(side="left", padx=(0, 6), pady=(0, 8))
            ToolTip(b, tip)
            self._rot_btns.append(b)
            if only3d:
                self._rot_btns_3d.append(b)
            return b

        add("\u27F2 90\u00B0", lambda: self._rotate_by(-90), "Rotate the graph 90\u00B0 anticlockwise")
        add("90\u00B0 \u27F3", lambda: self._rotate_by(90), "Rotate the graph 90\u00B0 clockwise")
        self._update_rotate_buttons()

    def _update_rotate_buttons(self):
        have = getattr(self, "viz_canvas", None) is not None
        for b in getattr(self, "_rot_btns", []):
            ok = have and (not b in self._rot_btns_3d or self._viz_is_3d)
            try:
                b.config(state="normal" if ok else "disabled")
            except Exception:
                pass

    def _rotate_by(self, deg):
        """deg > 0 rotates clockwise, deg < 0 counter-clockwise."""
        if not self.viz_canvas:
            return
        if self._viz_is_3d:
            self._set_3d_view(d_azim=deg)
        else:
            self._rot_angle = (self._rot_angle - deg) % 360
            self._apply_rotation_view()

    def _tilt_by(self, deg):
        if self.viz_canvas and self._viz_is_3d:
            self._set_3d_view(d_elev=deg)

    def _set_3d_view(self, d_azim=0, d_elev=0):
        inter = getattr(self, "viz_interaction", None)
        if not inter:
            return
        ax = inter.ax
        elev = max(-90, min(90, ax.elev + d_elev))
        ax.view_init(elev=elev, azim=ax.azim + d_azim)
        inter._hide(redraw=False)
        self.viz_canvas.draw_idle()

    def _toggle_spin(self):
        if self._spin_after:
            self._stop_spin()
        elif self.viz_canvas and self._viz_is_3d:
            self._spin_btn.config(text="Stop")
            self._spin_step()

    def _spin_step(self):
        if not self.viz_canvas or not self._viz_is_3d:
            self._stop_spin()
            return
        self._set_3d_view(d_azim=2)
        self._spin_after = self.after(50, self._spin_step)

    def _stop_spin(self):
        if self._spin_after:
            try:
                self.after_cancel(self._spin_after)
            except Exception:
                pass
        self._spin_after = None
        try:
            self._spin_btn.config(text="Auto-spin")
        except Exception:
            pass

    def _reset_rotation(self):
        if not self.viz_canvas:
            return
        self._stop_spin()
        if self._viz_is_3d:
            inter = getattr(self, "viz_interaction", None)
            if inter:
                inter.ax.view_init(elev=22, azim=-60)
                inter._hide(redraw=False)
                self.viz_canvas.draw_idle()
        else:
            self._rot_angle = 0
            self._apply_rotation_view()

    def _clear_rotation_view(self):
        """Drop the rotated-image overlay and stop any spinning."""
        self._stop_spin()
        if self._rot_label is not None:
            try:
                self._rot_label.destroy()
            except Exception:
                pass
            self._rot_label = None
        self._rot_photo = None

    def _apply_rotation_view(self):
        """Show either the live interactive graph (angle 0 / 3D) or a rotated picture of it."""
        if not self.viz_canvas:
            return
        widget = self.viz_canvas.get_tk_widget()
        coord = getattr(self, "viz_coord_label", None)
        if self._viz_is_3d or self._rot_angle % 360 == 0:
            if self._rot_label is not None:
                self._rot_label.destroy()
                self._rot_label = None
                self._rot_photo = None
            if not widget.winfo_manager():
                widget.pack(side="top", fill="both", expand=True)
            if coord is not None:
                try:
                    coord.config(text=self._viz_idle_text, fg=TEXT_MUTED, bg=PANEL_ALT)
                except Exception:
                    pass
            self.viz_canvas.draw_idle()
            return

        import io
        import base64
        from PIL import Image
        fig = self.viz_canvas.figure
        inter = getattr(self, "viz_interaction", None)
        if inter:
            inter._hide(redraw=False)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, facecolor=fig.get_facecolor())
        buf.seek(0)
        img = Image.open(buf).convert("RGB")
        img = img.rotate(self._rot_angle, expand=True, resample=Image.BICUBIC, fillcolor=PANEL)

        self.viz_panel.update_idletasks()
        used = 0
        for wdg in (self.viz_button_bar, self.viz_rotate_bar,
                    getattr(self, "viz_toolbar_frame", None), coord):
            if wdg is not None:
                try:
                    used += wdg.winfo_height()
                except Exception:
                    pass
        aw = max(200, self.viz_panel.winfo_width() - 16)
        ah = max(200, self.viz_panel.winfo_height() - used - 16)
        scale = min(aw / img.width, ah / img.height)
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))),
                         Image.LANCZOS)
        out = io.BytesIO()
        img.save(out, format="PNG")
        self._rot_photo = tk.PhotoImage(data=base64.b64encode(out.getvalue()))

        if widget.winfo_manager():
            widget.pack_forget()
        if self._rot_label is None:
            self._rot_label = tk.Label(self.viz_panel, bg=PANEL, bd=0, highlightthickness=0)
            self._rot_label.pack(side="top", fill="both", expand=True)
        self._rot_label.config(image=self._rot_photo)
        if coord is not None:
            try:
                coord.config(text=f"\u27F3 Rotated view ({(-self._rot_angle) % 360}\u00B0 clockwise) - "
                                  f"hover readout is off. Press Reset to return to the interactive graph.",
                             fg=TEXT_MUTED, bg=PANEL_ALT)
            except Exception:
                pass

    def _get_available_figsize(self, is_3d=False):
        """Compute a figure size (inches) and dpi that fit the space
        actually available in the visualization panel right now, so graphs
        never get cut off or overflow the panel regardless of window size."""
        self.viz_panel.update_idletasks()
        w = self.viz_panel.winfo_width()
        h = self.viz_panel.winfo_height()
        dpi = 100
        if w < 200:
            w = 900
        if h < 200:
            h = 600
        fig_w = max(5.5, (w - 24) / dpi)
        fig_h = max(3.8, (h - 70) / dpi)
        if is_3d:
            fig_w = max(6.5, fig_w)
            fig_h = max(5.0, fig_h)
        return fig_w, fig_h, dpi

    def _on_viz_panel_resize(self, event=None):
        """Debounce panel resize events before rescaling the current figure."""
        if self._resize_after_id:
            self.after_cancel(self._resize_after_id)
        self._resize_after_id = self.after(200, self._apply_resize_to_figure)

    def _apply_resize_to_figure(self):
        """Rescale the currently-displayed figure (if any) to the panel's
        latest size and redraw, keeping the plot fully visible on resize."""
        self._resize_after_id = None
        if not self.viz_canvas:
            return
        try:
            fig = self.viz_canvas.figure
            is_3d = any(getattr(a, "name", "") == "3d" for a in fig.axes)
            fig_w, fig_h, dpi = self._get_available_figsize(is_3d=is_3d)
            fig.set_size_inches(fig_w, fig_h)
            fig.set_dpi(dpi)
            outside_legend = any(getattr(a, "_outside_legend_reserved", False) for a in fig.axes)
            if is_3d:
                has_cbar = len(fig.axes) > 1
                right_margin = 0.82 if has_cbar else 0.95
                fig.subplots_adjust(left=0.02, right=right_margin, top=0.92, bottom=0.08)
            elif outside_legend:
                fig.subplots_adjust(left=0.11, right=0.72, top=0.90, bottom=0.14)
            else:
                try:
                    fig.tight_layout(pad=2.0)
                except Exception:
                    pass
            self.viz_canvas.draw_idle()
            if not is_3d and self._rot_angle % 360:
                self._apply_rotation_view()
        except Exception:
            pass

    def redraw_for_theme(self):
        """Redraw the graph on screen in the new theme, keeping zoom / rotation."""
        if getattr(self, "viz_canvas", None) is None:
            return
        if not all([self.selected_group, self.selected_cell, self.current_sheet,
                    self.selected_params, self.selected_graph]):
            return
        if self.current_data is None or self.current_data.empty:
            return
        view = None
        try:
            old_ax = self.viz_canvas.figure.axes[0]
            view = {"x": old_ax.get_xlim(), "y": old_ax.get_ylim()}
            if getattr(self, "_viz_is_3d", False):
                view.update(z=old_ax.get_zlim(), elev=old_ax.elev, azim=old_ax.azim)
        except Exception:
            view = None
        self._generate_visualization()
        if view and getattr(self, "viz_canvas", None) is not None:
            try:
                new_ax = self.viz_canvas.figure.axes[0]
                new_ax.set_xlim(view["x"])
                new_ax.set_ylim(view["y"])
                if "z" in view:
                    new_ax.set_zlim(view["z"])
                    new_ax.view_init(elev=view["elev"], azim=view["azim"])
                self.viz_canvas.draw_idle()
            except Exception:
                pass

    def _generate_visualization(self):
        """Generate the selected visualization."""
        if not all([self.selected_group, self.selected_cell, self.current_sheet, self.selected_params, self.selected_graph]):
            messagebox.showwarning("Warning", "Please complete all selections")
            return
        
        if self.current_data is None or self.current_data.empty:
            messagebox.showerror("Error", "No data available for visualization")
            return
        
        try:
            if self.viz_placeholder:
                self.viz_placeholder.destroy()
                self.viz_placeholder = None
            
            self._clear_rotation_view()
            if self.viz_canvas:
                self.viz_canvas.get_tk_widget().destroy()
                self.viz_canvas = None
            if self.viz_toolbar:
                self.viz_toolbar.destroy()
                self.viz_toolbar = None
            if getattr(self, "viz_toolbar_frame", None):
                self.viz_toolbar_frame.destroy()
                self.viz_toolbar_frame = None
            if getattr(self, "viz_coord_label", None):
                self.viz_coord_label.destroy()
                self.viz_coord_label = None
            if getattr(self, "viz_legend_frame", None):
                self.viz_legend_frame.destroy()
                self.viz_legend_frame = None
            
            is_3d = len(self.selected_params) > 2
            fig_w, fig_h, dpi = self._get_available_figsize(is_3d=is_3d)
            fig = plt.figure(figsize=(fig_w, fig_h), dpi=dpi)
            fig.patch.set_facecolor(PANEL)
            if is_3d:
                ax = fig.add_subplot(111, projection="3d")
                ax.set_facecolor(PANEL_ALT)
                ax.xaxis.set_pane_color((0, 0, 0, 0))
                ax.yaxis.set_pane_color((0, 0, 0, 0))
                ax.zaxis.set_pane_color((0, 0, 0, 0))
                for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
                    axis._axinfo["grid"]["color"] = (1, 1, 1, 0.08)
                    axis._axinfo["grid"]["linewidth"] = 0.6
                ax.view_init(elev=22, azim=-60)
                ax.xaxis.labelpad = 12
                ax.yaxis.labelpad = 12
                ax.zaxis.labelpad = 6
            else:
                ax = fig.add_subplot(111)
                ax.set_facecolor(PANEL_ALT)
            
            x_data = self.current_data[self.selected_params[0]] if len(self.selected_params) > 0 else None
            y_data = self.current_data[self.selected_params[1]] if len(self.selected_params) > 1 else None
            z_data = self.current_data[self.selected_params[2]] if len(self.selected_params) > 2 else None
            
            if x_data is not None and self.x_multiplier == -1:
                x_data = x_data * -1
            if y_data is not None and self.y_multiplier == -1:
                y_data = y_data * -1
            
            self._create_plot(ax, self.selected_graph, x_data, y_data, z_data)

            if ax.get_legend() is None:
                self._add_legend(ax, legend_labels=[" vs ".join(map(str, self.selected_params))])
            legend_items = self._strip_legend_for_panel(ax)
            
            ax.title.set_color(TEXT)
            ax.title.set_fontsize(13)
            ax.title.set_fontweight("bold")
            ax.xaxis.label.set_color(TEXT)
            ax.yaxis.label.set_color(TEXT)
            ax.xaxis.label.set_fontsize(10.5)
            ax.yaxis.label.set_fontsize(10.5)
            ax.tick_params(colors=TEXT, labelsize=9)
            if is_3d:
                ax.zaxis.label.set_color(TEXT)
                ax.zaxis.label.set_fontsize(10.5)
                ax.tick_params(axis='z', colors=TEXT, labelsize=8, pad=1)
                ax.tick_params(axis='x', colors=TEXT, labelsize=8, pad=2)
                ax.tick_params(axis='y', colors=TEXT, labelsize=8, pad=2)
                ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
                ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
                ax.zaxis.set_major_locator(MaxNLocator(nbins=6))
                for lbl in ax.get_xticklabels():
                    lbl.set_ha("right")
                    lbl.set_rotation(15)
                for lbl in ax.get_yticklabels():
                    lbl.set_ha("left")
                    lbl.set_rotation(-15)
            else:
                for spine in ax.spines.values():
                    spine.set_edgecolor(TEXT_MUTED)
                if self.selected_graph == "Bar Chart":
                    for lbl in ax.get_xticklabels():
                        lbl.set_rotation(30)
                        lbl.set_ha("right")

            if is_3d:
                has_cbar = len(fig.axes) > 1
                right_margin = 0.82 if has_cbar else 0.95
                try:
                    fig.subplots_adjust(left=0.02, right=right_margin, top=0.92, bottom=0.08)
                except Exception:
                    pass
            elif not getattr(ax, "_outside_legend_reserved", False):
                try:
                    fig.tight_layout(pad=2.2)
                except Exception:
                    pass

            self._apply_limits_to_axes(ax, is_3d)
            self._crowd_hint = self._crowding_hint(ax, is_3d)


            self.viz_canvas = FigureCanvasTkAgg(fig, master=self.viz_panel)
            self.viz_canvas.draw()
            
            self.viz_toolbar_frame = ttk.Frame(self.viz_panel, style="Panel.TFrame")
            self.viz_toolbar_frame.pack(side="top", fill="x")

            big_win_btn = ttk.Button(
                self.viz_toolbar_frame, text="Big Window", width=12, style="Accent.TButton",
                command=lambda: (self._open_viz_popup(*self._last_viz_data)
                                  if getattr(self, "_last_viz_data", None) else None))
            big_win_btn.pack(side="right", padx=(4, 8), pady=2)
            ToolTip(big_win_btn, "Open this graph in a large window\nwith font size, live coordinates and line-color controls")

            toolbar_holder = ttk.Frame(self.viz_toolbar_frame, style="Panel.TFrame")
            toolbar_holder.pack(side="left", fill="x", expand=True)
            self.viz_toolbar = SimpleNavigationToolbar(self.viz_canvas, toolbar_holder)
            self.viz_toolbar.default_name = self._viz_default_save_name
            self.viz_toolbar.update()
            self.viz_toolbar.rotation_getter = lambda: 0 if self._viz_is_3d else self._rot_angle
            self.viz_toolbar.legend_provider = lambda: (self._viz_save_legend_items, self._viz_save_meta)


            if getattr(self, "viz_legend_frame", None):
                self.viz_legend_frame.destroy()
                self.viz_legend_frame = None
            meta_parts = self._single_legend_meta(x_data)
            if not legend_items:
                legend_items = [(legend_detail_label(self.selected_group, self.selected_cell,
                                                     self.file_var.get()), self._first_series_color(ax))]
            self._viz_save_legend_items = list(legend_items)
            self._viz_save_meta = list(meta_parts)
            self.viz_legend_frame = self._build_legend_info_frame(self.viz_panel, legend_items, meta_parts)
            self.viz_legend_frame.pack(side="bottom", fill="x")
            self.viz_canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

            if getattr(self, "viz_interaction", None):
                self.viz_interaction.disconnect()
            pts3d = None
            if is_3d:
                df_pts = pd.DataFrame({"x": x_data, "y": y_data, "z": z_data}).dropna()
                pts3d = df_pts.to_numpy(dtype=float)
            if getattr(self, "viz_coord_label", None):
                self.viz_coord_label.destroy()
            idle_text = "Move the mouse over the graph to see its coordinates"
            self.viz_coord_label = CoordBanner(self.viz_panel, text=idle_text)
            self.viz_coord_label.pack(side="top", fill="x", before=self.viz_canvas.get_tk_widget())

            def _update_readout(text, on_point, _lbl=self.viz_coord_label, _idle=idle_text):
                try:
                    if text is None:
                        _lbl.config(text=_idle, fg=TEXT_MUTED, bg=PANEL_ALT)
                    elif on_point:
                        _lbl.config(text="ON A DATA POINT   " + text, fg="#111827", bg="#fde047")
                    else:
                        _lbl.config(text="CURSOR   " + text, fg="white", bg="#0284c7")
                except Exception:
                    pass

            self.viz_interaction = GraphInteraction(
                self.viz_canvas, fig, ax, is_3d=is_3d, points_3d=pts3d,
                category_bars=(self.selected_graph == "Bar Chart"),
                heatmap=(self.selected_graph == "Heatmap"),
                readout_cb=_update_readout)

            self._viz_is_3d = is_3d
            self._viz_idle_text = idle_text
            rot_key = (self.selected_graph, tuple(self.selected_params))
            if is_3d or rot_key != self._rot_key:
                self._rot_angle = 0
            self._rot_key = rot_key
            self._update_rotate_buttons()
            self._apply_rotation_view()
            self._update_stats_panel()

            self._last_viz_data = (x_data, y_data, z_data, is_3d)

            if getattr(self, "_crowd_hint", None):
                self._update_status(self._crowd_hint, "#f2b134")
            else:
                self._update_status("Visualization generated successfully", ACCENT)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate visualization: {str(e)}")
            self._update_status("Visualization failed", DANGER)
            if self.viz_placeholder:
                self.viz_placeholder.destroy()
            self._build_viz_placeholder()
            
    def _get_colorable_series(self, ax):
        """Collect every distinct plotted series on ax (lines, scatter
        collections, and bar containers) as a uniform list of dicts:
        {"label", "color" (hex or None), "apply" (fn(color_hex))}. Capped
        at 10 entries - this is both what the colour-swatch picker offers
        and what the legend panel below the graph lists."""
        import matplotlib.colors as mcolors

        def _hexc(c):
            try:
                return mcolors.to_hex(c)
            except Exception:
                return None

        series = []
        seen_labels = set()

        for ln in ax.get_lines():
            if not ln.get_visible():
                continue
            lbl = ln.get_label()
            if not lbl or lbl.startswith("_") or lbl in seen_labels:
                continue
            seen_labels.add(lbl)
            series.append({"label": lbl, "color": _hexc(ln.get_color()),
                            "apply": (lambda artist: lambda c: artist.set_color(c))(ln)})

        for coll in getattr(ax, "collections", []):
            lbl = coll.get_label() if hasattr(coll, "get_label") else None
            if not lbl or lbl.startswith("_") or lbl in seen_labels:
                continue
            seen_labels.add(lbl)
            cur = None
            try:
                fc = coll.get_facecolor()
                cur = _hexc(fc[0]) if len(fc) else None
            except Exception:
                pass
            series.append({"label": lbl, "color": cur,
                            "apply": (lambda artist: lambda c: artist.set_color(c))(coll)})

        for cont in getattr(ax, "containers", []):
            lbl = cont.get_label() if hasattr(cont, "get_label") else None
            if not lbl or lbl.startswith("_") or lbl in seen_labels:
                continue
            seen_labels.add(lbl)
            patches = list(getattr(cont, "patches", []))
            cur = _hexc(patches[0].get_facecolor()) if patches else None

            def _apply(c, _patches=patches):
                for p in _patches:
                    p.set_facecolor(c)

            series.append({"label": lbl, "color": cur, "apply": _apply})

        return series[:10]

    def _strip_legend_for_panel(self, ax):
        """Pull whatever legend/series info exists off the axes (matplotlib
        legend removed, never drawn on the graph) and return it as a plain
        list of (label, color_hex_or_None) tuples for display in an info
        panel below the graph instead. Filters out axis labels."""
        series = self._get_colorable_series(ax)
        _params = [str(p) for p in (getattr(self, "selected_params", None) or [])]
        _axis_like = set(_params)
        for _n in (2, 3):
            if len(_params) >= _n:
                _axis_like.add(" vs ".join(_params[:_n]))
                _axis_like.add(" vs ".join(reversed(_params[:_n])))
        _axis_like.update({"X-Axis", "Y-Axis", "Z-Axis"})
        if series:
            legend_items = [(s["label"], s["color"]) for s in series
                            if str(s["label"]).strip() not in _axis_like]
        else:
            legend_items = []
            leg = ax.get_legend()
            if leg is not None:
                handles = getattr(leg, "legend_handles", None) or getattr(leg, "legendHandles", [])
                for handle, txt in zip(handles, leg.get_texts()):
                    label_text = txt.get_text()
                    if label_text and label_text.strip() not in _axis_like:
                        color = None
                        try:
                            import matplotlib.colors as mcolors
                            if hasattr(handle, "get_color"):
                                color = mcolors.to_hex(handle.get_color())
                            elif hasattr(handle, "get_facecolor"):
                                fc = handle.get_facecolor()
                                color = mcolors.to_hex(fc[0] if hasattr(fc[0], "__len__") else fc)
                        except Exception:
                            color = None
                        legend_items.append((label_text, color))
        leg = ax.get_legend()
        if leg is not None:
            try:
                leg.remove()
            except Exception:
                pass
        return legend_items

    def _build_legend_info_frame(self, parent, legend_items, meta_parts):
        """Build (but do not pack) a single, cohesive 'Legend' card shown
        BELOW a graph: a titled box that holds both the series swatches
        (colour + name) and the descriptive details (Group / Cell / Sheet /
        Parameters / Graph Type / Data Points), styled as one unit rather
        than two separate strips."""
        import textwrap as _tw
        bg = PANEL_ALT
        frame = tk.Frame(parent, bg=bg, bd=1, relief="solid",
                          highlightthickness=1, highlightbackground=TEXT_MUTED)

        tk.Label(frame, text="\U0001F4CB  Legend", bg=bg, fg=ACCENT,
                 font=("Segoe UI", 10, "bold"), anchor="w").pack(
            fill="x", padx=12, pady=(8, 2))
        tk.Frame(frame, bg=TEXT_MUTED, height=1).pack(fill="x", padx=12, pady=(0, 6))

        content = tk.Frame(frame, bg=bg)
        content.pack(fill="x", padx=12, pady=(0, 10))

        if legend_items:
            series_row = FlowFrame(content, bg=bg, hgap=18, vgap=4)
            series_row.pack(fill="x", anchor="w")
            for label, color in legend_items[:12]:
                item = tk.Frame(series_row, bg=bg)
                series_row.add(item)
                tk.Frame(item, bg=color or ACCENT, width=13, height=13,
                         highlightthickness=1, highlightbackground=TEXT_MUTED).pack(side="left", padx=(0, 6))
                tk.Label(item, text=_tw.shorten(str(label), width=110, placeholder="\u2026"),
                         bg=bg, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(side="left")

        if meta_parts:
            meta_row = FlowFrame(content, bg=bg, hgap=18, vgap=4)
            meta_row.pack(fill="x", anchor="w", pady=(6 if legend_items else 0, 0))
            for part in meta_parts:
                key, sep, val = part.partition(":")
                item = tk.Frame(meta_row, bg=bg)
                meta_row.add(item)
                tk.Label(item, text=f"{key.strip()}:" if sep else part, bg=bg, fg=TEXT_MUTED,
                         font=("Segoe UI", 9, "bold")).pack(side="left")
                if sep:
                    tk.Label(item, text=val.strip(), bg=bg, fg=TEXT,
                             font=("Segoe UI", 9)).pack(side="left", padx=(4, 0))
        elif not legend_items:
            tk.Label(content, text="No additional info available", bg=bg, fg=TEXT,
                     font=("Segoe UI", 9)).pack(anchor="w")

        return frame

    def _single_legend_meta(self, x_data=None, graph_type=None):
        """Legend details for a single-file graph: the 7 required fields,
        then graph type and point count."""
        parts = []
        for key, val in legend_detail_fields(self.selected_group, self.selected_cell,
                                             self.file_var.get() if hasattr(self, "file_var") else ""):
            parts.append(f"{key}: {val if val else 'not recorded'}")
        gt = graph_type or self.selected_graph
        if gt:
            parts.append(f"Graph Type: {gt}")
        return parts

    @staticmethod
    def _first_series_color(ax):
        import matplotlib.colors as _mc
        try:
            for ln in ax.get_lines():
                if ln.get_visible() and not str(ln.get_label()).startswith("_"):
                    return _mc.to_hex(ln.get_color())
            for coll in ax.collections:
                fc = coll.get_facecolor()
                if len(fc):
                    return _mc.to_hex(fc[0])
            for p in ax.patches:
                return _mc.to_hex(p.get_facecolor())
        except Exception:
            pass
        return None

    def _viz_default_save_name(self):
        """'g01c01 Line Plot' - selected group + cell, then the graph type."""
        gc = re.sub(r"[^A-Za-z0-9]+", "", f"{self.selected_group or ''}{self.selected_cell or ''}").lower()
        graph = re.sub(r'[\\/:*?"<>|]+', " ", str(self.selected_graph or "")).strip()
        return " ".join(p for p in (gc, graph) if p) or "graph"

    def _open_viz_popup(self, x_data, y_data, z_data, is_3d):
        """Open a large, dedicated window showing the last-generated graph,
        full size, with working controls: font size, legend on/off, live
        cursor coordinates, and a per-series colour picker (up to 10 series). Opened
        only when the user clicks the small "Big Window" button - never
        pops up on its own. The legend never sits on the graph: it, plus
        Group/Cell/Sheet/Parameters/Graph Type, is shown in an info panel
        BELOW the graph, matching the main view."""
        graph_type = self.selected_graph
        params = list(self.selected_params) if self.selected_params else []

        popup = tk.Toplevel(self)
        popup.title(f"Visualization \u2013 {graph_type}")
        popup.geometry(f"{min(1300, popup.winfo_screenwidth() - 60)}x{min(900, popup.winfo_screenheight() - 100)}+20+20")
        popup.minsize(820, 560)
        popup.configure(bg=PANEL)
        popup.transient(self.winfo_toplevel())

        font_size_var = tk.IntVar(value=12)
        font_family_var = tk.StringVar(value="Segoe UI")
        legend_var = tk.BooleanVar(value=True)
        state = {"colors": {}}
        save_legend = {"items": [], "meta": []}

        FONT_CHOICES = ["Segoe UI", "Arial", "Calibri", "Times New Roman",
                         "Georgia", "Verdana", "Consolas", "Comic Sans MS"]

        fig = plt.figure(figsize=(11.5, 7.0), dpi=100)
        fig.patch.set_facecolor(PANEL)
        ax = fig.add_subplot(111, projection="3d") if is_3d else fig.add_subplot(111)

        canvas_frame = ttk.Frame(popup, style="Panel.TFrame")
        canvas = FigureCanvasTkAgg(fig, master=canvas_frame)

        idle_text = "Move the mouse over the graph to see its coordinates"
        coord_label = CoordBanner(popup, text=idle_text)

        def _update_readout(text, on_point, _lbl=coord_label, _idle=idle_text):
            try:
                if text is None:
                    _lbl.config(text=_idle, fg=TEXT_MUTED, bg=PANEL_ALT)
                elif on_point:
                    _lbl.config(text="ON A DATA POINT   " + text, fg="#111827", bg="#fde047")
                else:
                    _lbl.config(text="CURSOR   " + text, fg="white", bg="#0284c7")
            except Exception:
                pass

        popup_interaction = {"obj": None}

        controls = ttk.Frame(popup, style="Panel.TFrame")
        controls.pack(side="top", fill="x", padx=12, pady=(10, 4))

        color_row = FlowFrame(popup, bg=PANEL, hgap=6, vgap=4)
        color_row.pack(side="top", fill="x", padx=12, pady=(0, 6))

        info_holder = ttk.Frame(popup, style="Panel.TFrame")
        info_holder.pack(side="bottom", fill="x", padx=12, pady=(4, 12))
        info_state = {"frame": None}

        def _text_color_for(bg_hex):
            try:
                bg_hex = (bg_hex or "#3b82f6").lstrip("#")
                r, g, b = (int(bg_hex[i:i + 2], 16) for i in (0, 2, 4))
                return "#000000" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff"
            except Exception:
                return "#ffffff"

        def build_color_row(series):
            color_row.clear()
            if not series:
                lb = tk.Label(color_row, text="Colour controls aren't available for this graph type.",
                              bg=PANEL, fg=TEXT, font=FONT)
                color_row.add(lb)
                return
            lb = tk.Label(color_row, text=f"Series colors ({len(series)} of max 10):",
                          bg=PANEL, fg=TEXT, font=FONT)
            color_row.add(lb)
            import textwrap as _tw
            for i, s in enumerate(series):
                color = s["color"] or "#3b82f6"
                short_label = _tw.shorten(str(s["label"]), width=14, placeholder="\u2026")
                swatch = tk.Button(color_row, text=short_label, bg=color, fg=_text_color_for(color),
                                    activebackground=color, relief="raised", bd=1,
                                    font=("Segoe UI", 8, "bold"), width=11,
                                    command=lambda idx=i: pick_color(idx))
                color_row.add(swatch)
                ToolTip(swatch, f"Change the color of: {s['label']}")

        def pick_color(idx):
            """Quick color picker limited to the 10 optimized palette
            colors - no unbounded native color dialog."""
            chooser = tk.Toplevel(popup)
            chooser.title("Choose Color")
            chooser.configure(bg=PANEL)
            chooser.transient(popup)
            chooser.resizable(False, False)
            chooser.grab_set()

            ttk.Label(chooser, text="Pick one of the 10 optimized colors:",
                      style="Panel.TLabel").pack(padx=12, pady=(12, 6), anchor="w")

            grid = ttk.Frame(chooser, style="Panel.TFrame")
            grid.pack(padx=12, pady=(0, 8))

            def _choose(c):
                state["colors"][idx] = c
                chooser.destroy()
                draw_plot()

            for i, c in enumerate(OPTIMIZED_LINE_PALETTE):
                b = tk.Button(grid, bg=c, activebackground=c, relief="raised", bd=2,
                               width=4, height=2, command=lambda c=c: _choose(c))
                b.grid(row=i // 5, column=i % 5, padx=4, pady=4)
                ToolTip(b, c)

            btn_row = ttk.Frame(chooser, style="Panel.TFrame")
            btn_row.pack(fill="x", padx=12, pady=(0, 12))
            ttk.Button(btn_row, text="Cancel", command=chooser.destroy).pack(side="right")

            chooser.update_idletasks()
            px = popup.winfo_rootx() + (popup.winfo_width() - chooser.winfo_width()) // 2
            py = popup.winfo_rooty() + (popup.winfo_height() - chooser.winfo_height()) // 2
            chooser.geometry(f"+{max(0, px)}+{max(0, py)}")

        def draw_plot():
            ax.clear()
            ax.set_facecolor(PANEL_ALT)
            if is_3d:
                ax.xaxis.set_pane_color((0, 0, 0, 0))
                ax.yaxis.set_pane_color((0, 0, 0, 0))
                ax.zaxis.set_pane_color((0, 0, 0, 0))
                ax.view_init(elev=22, azim=-60)

            self._create_plot(ax, graph_type, x_data, y_data, z_data)
            if ax.get_legend() is None:
                self._add_legend(ax, legend_labels=[" vs ".join(map(str, params))])

            series = self._get_colorable_series(ax)
            for i, s in enumerate(series):
                override = state["colors"].get(i)
                if override:
                    s["apply"](override)
                    s["color"] = override
            legend_items = self._strip_legend_for_panel(ax)
            if not legend_items:
                legend_items = [(legend_detail_label(self.selected_group, self.selected_cell,
                                                     self.file_var.get()), self._first_series_color(ax))]
            save_legend["items"] = list(legend_items)
            if not legend_var.get():
                legend_items = []

            fs = max(6, font_size_var.get())
            ff = font_family_var.get() or "Segoe UI"
            ax.title.set_color(TEXT)
            ax.title.set_fontsize(fs + 3)
            ax.title.set_fontweight("bold")
            ax.title.set_fontfamily(ff)
            ax.xaxis.label.set_color(TEXT)
            ax.xaxis.label.set_fontsize(fs)
            ax.xaxis.label.set_fontfamily(ff)
            ax.yaxis.label.set_color(TEXT)
            ax.yaxis.label.set_fontsize(fs)
            ax.yaxis.label.set_fontfamily(ff)
            ax.tick_params(colors=TEXT, labelsize=max(6, fs - 2))
            for tick_lbl in ax.get_xticklabels() + ax.get_yticklabels():
                tick_lbl.set_fontfamily(ff)
            if is_3d:
                ax.zaxis.label.set_color(TEXT)
                ax.zaxis.label.set_fontsize(fs)
                ax.zaxis.label.set_fontfamily(ff)
                ax.tick_params(axis="z", colors=TEXT, labelsize=max(6, fs - 3))
                for tick_lbl in ax.get_zticklabels():
                    tick_lbl.set_fontfamily(ff)
            else:
                for spine in ax.spines.values():
                    spine.set_edgecolor(TEXT_MUTED)

            try:
                fig.tight_layout(pad=2.2)
            except Exception:
                pass
            canvas.draw_idle()

            build_color_row(series)
            if info_state["frame"] is not None:
                info_state["frame"].destroy()
                info_state["frame"] = None
            if legend_var.get():
                info_state["frame"] = self._build_legend_info_frame(info_holder, legend_items, meta_parts)
                info_state["frame"].pack(fill="x")

            if popup_interaction["obj"] is not None:
                popup_interaction["obj"].disconnect()
            pts3d = None
            if is_3d:
                try:
                    df_pts = pd.DataFrame({"x": x_data, "y": y_data, "z": z_data}).dropna()
                    pts3d = df_pts.to_numpy(dtype=float)
                except Exception:
                    pts3d = None
            popup_interaction["obj"] = GraphInteraction(
                canvas, fig, ax, is_3d=is_3d, points_3d=pts3d,
                category_bars=(graph_type == "Bar Chart"),
                heatmap=(graph_type == "Heatmap"),
                readout_cb=_update_readout)

        meta_parts = self._single_legend_meta(x_data, graph_type)

        ttk.Label(controls, text="Font size:", style="Panel.TLabel").pack(side="left", padx=(0, 4))
        font_spin = ttk.Spinbox(controls, from_=6, to=28, width=4, textvariable=font_size_var,
                                 command=draw_plot)
        font_spin.pack(side="left", padx=(0, 18))
        font_spin.bind("<Return>", lambda e: draw_plot())
        font_spin.bind("<FocusOut>", lambda e: draw_plot())

        ttk.Label(controls, text="Font:", style="Panel.TLabel").pack(side="left", padx=(0, 4))
        font_combo = ttk.Combobox(controls, textvariable=font_family_var, values=FONT_CHOICES,
                                   width=15, state="readonly")
        font_combo.pack(side="left", padx=(0, 18))
        font_combo.bind("<<ComboboxSelected>>", lambda e: draw_plot())

        ttk.Checkbutton(controls, text="Legend on/off", variable=legend_var, command=draw_plot).pack(
            side="left", padx=(0, 18))

        ttk.Button(controls, text="Close", command=popup.destroy).pack(side="right")

        coord_label.pack(side="top", fill="x", padx=12, pady=(0, 4))
        canvas_frame.pack(side="top", fill="both", expand=True, padx=12, pady=(0, 4))
        toolbar_frame = ttk.Frame(canvas_frame, style="Panel.TFrame")
        toolbar_frame.pack(side="top", fill="x")
        toolbar = SimpleNavigationToolbar(canvas, toolbar_frame)
        toolbar.default_name = self._viz_default_save_name
        toolbar.legend_provider = lambda: (save_legend["items"], meta_parts)
        toolbar.update()
        canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

        draw_plot()
        register_theme_redraw(popup, lambda: (fig.patch.set_facecolor(PANEL), draw_plot()))
        popup.lift()
        popup.focus_force()

    def _add_legend(self, ax, legend_labels=None, loc="best", title=None, label_width=28):
        """Attach a neatly-styled legend to ax. If the axes already has
        labeled artists (via label=...), those are used automatically;
        otherwise legend_labels (a list of strings) is used to build one so
        that every generated graph - including single-series ones - ends up
        with a legend. Long labels are wrapped and legends that would sit
        outside the axes (e.g. next to a pie chart) get extra figure margin
        reserved so nothing gets clipped."""
        try:
            import textwrap
            handles, labels = ax.get_legend_handles_labels()
            if not handles and legend_labels:
                import matplotlib.patches as mpatches
                colors = get_categorical_colors(len(legend_labels))
                handles = [mpatches.Patch(color=c, label=str(l)) for c, l in zip(colors, legend_labels)]
                labels = [str(l) for l in legend_labels]
            if not handles:
                return

            labels = [textwrap.shorten(str(l), width=label_width, placeholder="\u2026") for l in labels]

            outside = loc in ("center left", "outside")
            legend_kwargs = dict(
                facecolor=PANEL_ALT, edgecolor=TEXT_MUTED, framealpha=0.92,
                fontsize=8.5, borderpad=0.6, labelspacing=0.4,
            )
            if len(labels) > 8:
                legend_kwargs["ncol"] = 2

            if outside:
                legend = ax.legend(handles, labels, title=title, loc="center left",
                                    bbox_to_anchor=(1.02, 0.5), **legend_kwargs)
                try:
                    ax.figure.subplots_adjust(left=0.11, right=0.72, top=0.90, bottom=0.14)
                    ax._outside_legend_reserved = True
                except Exception:
                    pass
            else:
                legend = ax.legend(handles, labels, title=title, loc=loc, **legend_kwargs)

            if legend:
                for txt in legend.get_texts():
                    txt.set_color(TEXT)
                if legend.get_title() is not None:
                    legend.get_title().set_color(TEXT)
                    legend.get_title().set_fontsize(9)
        except Exception:
            pass

    def _create_plot(self, ax, graph_type, x_data, y_data, z_data=None):
        """Create the specified plot type. Every branch ends by attaching a
        legend via self._add_legend(...) as requested."""
        ACCENT, LINE_COLOR = GRAPH_COLORS.get(graph_type, (globals()["ACCENT"], globals()["LINE_COLOR"]))
        
        if graph_type == "Histogram":
            ax.hist(x_data.dropna(), bins=30, color=ACCENT, alpha=0.7, edgecolor=TEXT,
                    label=self.selected_params[0])
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel("Frequency")
            ax.set_title(f"Histogram of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "KDE Plot":
            sns.kdeplot(data=x_data.dropna(), ax=ax, color=LINE_COLOR, fill=True, alpha=0.6,
                        label=self.selected_params[0])
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel("Density")
            ax.set_title(f"KDE Plot of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Box Plot" and y_data is None:
            sns.boxplot(y=x_data.dropna(), ax=ax, color=ACCENT)
            ax.set_ylabel(self.selected_params[0])
            ax.set_title(f"Box Plot of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax, legend_labels=[self.selected_params[0]])
            
        elif graph_type == "Violin Plot":
            sns.violinplot(y=x_data.dropna(), ax=ax, color=ACCENT)
            ax.set_ylabel(self.selected_params[0])
            ax.set_title(f"Violin Plot of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax, legend_labels=[self.selected_params[0]])
            
        elif graph_type == "ECDF Plot":
            sorted_data = np.sort(x_data.dropna())
            ecdf = np.arange(1, len(sorted_data) + 1) / len(sorted_data)
            ax.plot(sorted_data, ecdf, color=LINE_COLOR, linewidth=LINE_WIDTH, label=self.selected_params[0])
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel("ECDF")
            ax.set_title(f"ECDF Plot of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Density Plot":
            sns.kdeplot(data=x_data.dropna(), ax=ax, color=LINE_COLOR, fill=True, alpha=0.6,
                        label=self.selected_params[0])
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel("Density")
            ax.set_title(f"Density Plot of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Area Plot":
            ax.fill_between(range(len(x_data.dropna())), x_data.dropna(), color=LINE_COLOR, alpha=0.4)
            ax.plot(x_data.dropna(), color=LINE_COLOR, linewidth=LINE_WIDTH, label=self.selected_params[0])
            ax.set_xlabel("Index")
            ax.set_ylabel(self.selected_params[0])
            ax.set_title(f"Area Plot of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Bar Chart" and y_data is None:
            counts = x_data.dropna().value_counts().sort_index()
            ax.bar(counts.index.astype(str), counts.values, color=ACCENT, alpha=0.8, edgecolor=TEXT,
                   label=self.selected_params[0])
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel("Count")
            ax.set_title(f"Bar Chart of {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Scatter Plot":
            ax.scatter(x_data.dropna(), y_data.dropna(), color=ACCENT, alpha=0.6,
                       label=f"{self.selected_params[0]} vs {self.selected_params[1]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_title(f"Scatter Plot: {self.selected_params[0]} vs {self.selected_params[1]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Line Plot":
            ax.plot(x_data.dropna(), y_data.dropna(), color=LINE_COLOR, linewidth=LINE_WIDTH,
                    label=f"{self.selected_params[0]} vs {self.selected_params[1]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_title(f"Line Plot: {self.selected_params[0]} vs {self.selected_params[1]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Regression Plot":
            sns.regplot(x=x_data.dropna(), y=y_data.dropna(), ax=ax, color=ACCENT, scatter_kws={'alpha':0.6},
                        line_kws={'color': LINE_COLOR, 'linewidth': LINE_WIDTH},
                        label=f"{self.selected_params[0]} vs {self.selected_params[1]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_title(f"Regression Plot: {self.selected_params[0]} vs {self.selected_params[1]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Impedance Plot":
            ax.plot(x_data.dropna(), y_data.dropna(), color=LINE_COLOR, linewidth=LINE_WIDTH,
                    label=f"{self.selected_params[0]} vs {self.selected_params[1]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_title(f"Impedance Analysis: {self.selected_params[0]} vs {self.selected_params[1]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Efficiency Plot":
            ax.plot(x_data.dropna(), y_data.dropna(), color=LINE_COLOR, linewidth=LINE_WIDTH, marker='s',
                    label=f"{self.selected_params[1]} vs {self.selected_params[0]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_title(f"Efficiency Analysis: {self.selected_params[0]} vs {self.selected_params[1]}")
            ax.grid(True, alpha=0.3)
            ax.axhline(y=100, color='#f2b134', linestyle='--', alpha=0.85, label="100% reference")
            self._add_legend(ax)
            
        elif graph_type == "2D Histogram":
            h = ax.hist2d(x_data.dropna(), y_data.dropna(), bins=25, cmap='viridis')
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_title(f"2D Histogram: {self.selected_params[0]} vs {self.selected_params[1]}")
            plt.colorbar(h[3], ax=ax, label='Count')
            self._add_legend(ax, legend_labels=[f"{self.selected_params[0]} vs {self.selected_params[1]}"])
            
        elif graph_type == "Heatmap":
            df_pair = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data}).dropna()
            corr = df_pair.corr()
            sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax, cbar=True)
            ax.set_title(f"Heatmap: {self.selected_params[0]} vs {self.selected_params[1]}")
            self._add_legend(ax, legend_labels=[f"{self.selected_params[0]} vs {self.selected_params[1]}"])
            
        elif graph_type == "Box Plot" and y_data is not None:
            df_pair = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data}).dropna()
            sns.boxplot(data=df_pair, ax=ax, palette=get_categorical_colors(len(df_pair.columns)))
            ax.set_title(f"Box Plot: {self.selected_params[0]} vs {self.selected_params[1]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax, legend_labels=list(df_pair.columns))
            
        elif graph_type == "Bar Chart" and y_data is not None:
            grouped = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data}).dropna()
            agg = grouped.groupby(self.selected_params[0])[self.selected_params[1]].mean()
            ax.bar(agg.index.astype(str), agg.values, color=ACCENT, alpha=0.8, edgecolor=TEXT,
                   label=f"Mean {self.selected_params[1]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(f"Mean {self.selected_params[1]}")
            ax.set_title(f"Bar Chart: {self.selected_params[1]} by {self.selected_params[0]}")
            ax.grid(True, alpha=0.3)
            self._add_legend(ax)
            
        elif graph_type == "Temperature Analysis":
            sc = ax.scatter(x_data.dropna(), y_data.dropna(), c=range(len(x_data.dropna())), 
                      cmap='coolwarm', alpha=0.6, label=f"{self.selected_params[0]} vs {self.selected_params[1]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_title(f"Temperature Analysis: {self.selected_params[0]} vs {self.selected_params[1]}")
            ax.grid(True, alpha=0.3)
            plt.colorbar(sc, ax=ax, label='Sequence')
            self._add_legend(ax)

        elif graph_type == "3D Scatter Plot":
            ax.scatter(x_data.dropna(), y_data.dropna(), z_data.dropna(), color=ACCENT, alpha=0.7,
                       label=f"{self.selected_params[0]}, {self.selected_params[1]}, {self.selected_params[2]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_zlabel(self.selected_params[2])
            ax.set_title(f"3D Scatter: {self.selected_params[0]} vs {self.selected_params[1]} vs {self.selected_params[2]}")
            self._add_legend(ax)

        elif graph_type == "3D Line Plot":
            df3 = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data,
                                 self.selected_params[2]: z_data}).dropna()
            ax.plot(df3[self.selected_params[0]], df3[self.selected_params[1]], df3[self.selected_params[2]],
                    color=LINE_COLOR, linewidth=LINE_WIDTH,
                    label=f"{self.selected_params[0]}, {self.selected_params[1]}, {self.selected_params[2]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_zlabel(self.selected_params[2])
            ax.set_title(f"3D Line: {self.selected_params[0]} vs {self.selected_params[1]} vs {self.selected_params[2]}")
            self._add_legend(ax)

        elif graph_type in ("3D Surface Plot", "3D Wireframe Plot"):
            df3 = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data,
                                 self.selected_params[2]: z_data}).dropna()
            try:
                grid_x, grid_y = np.meshgrid(
                    np.linspace(df3[self.selected_params[0]].min(), df3[self.selected_params[0]].max(), 40),
                    np.linspace(df3[self.selected_params[1]].min(), df3[self.selected_params[1]].max(), 40))
                grid_z = griddata(
                    (df3[self.selected_params[0]], df3[self.selected_params[1]]),
                    df3[self.selected_params[2]], (grid_x, grid_y), method='linear')
                if graph_type == "3D Surface Plot":
                    surf = ax.plot_surface(grid_x, grid_y, grid_z, cmap='viridis', alpha=0.85,
                                            label=self.selected_params[2])
                    surf._facecolors2d = surf._facecolor3d if hasattr(surf, "_facecolor3d") else surf._facecolors3d
                    surf._edgecolors2d = surf._edgecolor3d if hasattr(surf, "_edgecolor3d") else surf._edgecolors3d
                    cbar = plt.colorbar(surf, ax=ax, shrink=0.6, pad=0.12, label=self.selected_params[2])
                    cbar.ax.yaxis.label.set_color(TEXT)
                    cbar.ax.tick_params(colors=TEXT, labelsize=8)
                else:
                    ax.plot_wireframe(grid_x, grid_y, grid_z, color=ACCENT,
                                       label=f"{self.selected_params[2]} surface")
                ax.set_xlabel(self.selected_params[0])
                ax.set_ylabel(self.selected_params[1])
                ax.set_zlabel(self.selected_params[2])
                ax.set_title(f"{graph_type}: {self.selected_params[0]}, {self.selected_params[1]} \u2192 {self.selected_params[2]}")
                self._add_legend(ax, legend_labels=[self.selected_params[2]])
            except Exception as exc:
                messagebox.showwarning(
                    "Surface interpolation failed",
                    f"Could not build a surface from this data (it may be too sparse or "
                    f"irregular): {exc}\nFalling back to a 3D scatter plot instead.")
                ax.scatter(df3[self.selected_params[0]], df3[self.selected_params[1]], df3[self.selected_params[2]],
                           color=ACCENT, alpha=0.7, label=self.selected_params[2])
                ax.set_xlabel(self.selected_params[0])
                ax.set_ylabel(self.selected_params[1])
                ax.set_zlabel(self.selected_params[2])
                ax.set_title(f"3D Scatter (fallback): {self.selected_params[0]}, {self.selected_params[1]}, {self.selected_params[2]}")
                self._add_legend(ax)

        elif graph_type == "3D Bubble Plot":
            df3 = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data,
                                 self.selected_params[2]: z_data}).dropna()
            zvals = df3[self.selected_params[2]]
            zr = zvals.max() - zvals.min()
            sizes = 40 + 260 * ((zvals - zvals.min()) / zr if zr != 0 else zvals * 0)
            sc = ax.scatter(df3[self.selected_params[0]], df3[self.selected_params[1]], zvals,
                             c=zvals, cmap='viridis', s=sizes, alpha=0.75,
                             edgecolor=TEXT_MUTED, linewidth=0.4,
                             label=f"{self.selected_params[0]}, {self.selected_params[1]}, {self.selected_params[2]}")
            ax.set_xlabel(self.selected_params[0])
            ax.set_ylabel(self.selected_params[1])
            ax.set_zlabel(self.selected_params[2])
            ax.set_title(f"3D Bubble: {self.selected_params[0]} vs {self.selected_params[1]} vs {self.selected_params[2]}")
            cbar = plt.colorbar(sc, ax=ax, shrink=0.6, pad=0.12, label=self.selected_params[2])
            cbar.ax.yaxis.label.set_color(TEXT)
            cbar.ax.tick_params(colors=TEXT, labelsize=8)
            self._add_legend(ax)

        elif graph_type == "3D Contour Plot":
            df3 = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data,
                                 self.selected_params[2]: z_data}).dropna()
            try:
                grid_x, grid_y = np.meshgrid(
                    np.linspace(df3[self.selected_params[0]].min(), df3[self.selected_params[0]].max(), 45),
                    np.linspace(df3[self.selected_params[1]].min(), df3[self.selected_params[1]].max(), 45))
                grid_z = griddata(
                    (df3[self.selected_params[0]], df3[self.selected_params[1]]),
                    df3[self.selected_params[2]], (grid_x, grid_y), method='linear')
                contour = ax.contourf(grid_x, grid_y, grid_z, zdir='z',
                                       offset=np.nanmin(grid_z), cmap='viridis', alpha=0.65, levels=18)
                ax.plot_wireframe(grid_x, grid_y, grid_z, color=ACCENT, linewidth=0.6, alpha=0.6,
                                   label=f"{self.selected_params[2]} surface")
                ax.set_xlabel(self.selected_params[0])
                ax.set_ylabel(self.selected_params[1])
                ax.set_zlabel(self.selected_params[2])
                ax.set_title(f"3D Contour: {self.selected_params[0]}, {self.selected_params[1]} \u2192 {self.selected_params[2]}")
                cbar = plt.colorbar(contour, ax=ax, shrink=0.6, pad=0.12, label=self.selected_params[2])
                cbar.ax.yaxis.label.set_color(TEXT)
                cbar.ax.tick_params(colors=TEXT, labelsize=8)
                self._add_legend(ax, legend_labels=[self.selected_params[2]])
            except Exception as exc:
                messagebox.showwarning(
                    "Contour interpolation failed",
                    f"Could not build a contour from this data (it may be too sparse or "
                    f"irregular): {exc}\nFalling back to a 3D scatter plot instead.")
                ax.scatter(df3[self.selected_params[0]], df3[self.selected_params[1]], df3[self.selected_params[2]],
                           color=ACCENT, alpha=0.7, label=self.selected_params[2])
                ax.set_xlabel(self.selected_params[0])
                ax.set_ylabel(self.selected_params[1])
                ax.set_zlabel(self.selected_params[2])
                ax.set_title(f"3D Scatter (fallback): {self.selected_params[0]}, {self.selected_params[1]}, {self.selected_params[2]}")
                self._add_legend(ax)

        elif graph_type == "3D Trisurf Plot":
            df3 = pd.DataFrame({self.selected_params[0]: x_data, self.selected_params[1]: y_data,
                                 self.selected_params[2]: z_data}).dropna()
            try:
                surf = ax.plot_trisurf(df3[self.selected_params[0]], df3[self.selected_params[1]],
                                        df3[self.selected_params[2]], cmap='viridis', alpha=0.85,
                                        edgecolor=PANEL_ALT, linewidth=0.15)
                surf._facecolors2d = surf._facecolor3d if hasattr(surf, "_facecolor3d") else surf._facecolors3d
                surf._edgecolors2d = surf._edgecolor3d if hasattr(surf, "_edgecolor3d") else surf._edgecolors3d
                ax.set_xlabel(self.selected_params[0])
                ax.set_ylabel(self.selected_params[1])
                ax.set_zlabel(self.selected_params[2])
                ax.set_title(f"3D Trisurf: {self.selected_params[0]}, {self.selected_params[1]} \u2192 {self.selected_params[2]}")
                cbar = plt.colorbar(surf, ax=ax, shrink=0.6, pad=0.12, label=self.selected_params[2])
                cbar.ax.yaxis.label.set_color(TEXT)
                cbar.ax.tick_params(colors=TEXT, labelsize=8)
                self._add_legend(ax, legend_labels=[self.selected_params[2]])
            except Exception as exc:
                messagebox.showwarning(
                    "Trisurf failed",
                    f"Could not build a triangulated surface from this data: {exc}\n"
                    f"Falling back to a 3D scatter plot instead.")
                ax.scatter(df3[self.selected_params[0]], df3[self.selected_params[1]], df3[self.selected_params[2]],
                           color=ACCENT, alpha=0.7, label=self.selected_params[2])
                ax.set_xlabel(self.selected_params[0])
                ax.set_ylabel(self.selected_params[1])
                ax.set_zlabel(self.selected_params[2])
                ax.set_title(f"3D Scatter (fallback): {self.selected_params[0]}, {self.selected_params[1]}, {self.selected_params[2]}")
                self._add_legend(ax)

        else:
            messagebox.showinfo("Info", f"Graph type '{graph_type}' is not yet implemented")
            


class SearchTab(tk.Frame):
    """Lets the user fill in simple criteria (Chemistry, Format, Dimension,
    Nominal Capacity, Number of Cycles, Purchase Date) instead of writing
    SQL by hand. Any blank/"None" field is ignored as a filter. It then
    scans every database (group) and cell on the connected MySQL server,
    finds the cells matching the criteria, and for a requested parameter
    (a column name) reports whether that column exists in each matching
    dataset - showing its data when it does, and just the dataset name
    when it doesn't.

    Note: this searches every database on the CURRENTLY CONNECTED server
    (all "groups"). To search a different server, connect to it here and
    press Search again.

    In addition to the local group_meta.json/cell_meta.json-based matching
    above, every search also falls back to parsing Chemistry / Format /
    Dimension / Nominal Capacity / Number of Cycles / Bought Date straight
    out of each table's own name (see naming_convention_table_matches())
    whenever that local metadata doesn't exist for a database or cell -
    e.g. tables created directly in MySQL/Workbench rather than through
    this app. The exact same filters are also available as a ready-to-run
    MySQL script (see generate_workbench_search_sql()), shown live in the
    "SQL for MySQL Workbench" box below the filters, for searching the
    server directly without connecting through this app at all.
    """

    def __init__(self, parent):
        super().__init__(parent, bg=BG)

        self.engine_root = None
        self.host = None
        self.port = None
        self.user = None
        self.password = None
        self.connection_name = ""

        self._build_header()
        self._build_ui()

        self.frames = {"ConnectionScreen": self.search_conn_screen}


    def _build_header(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(header, text="🔍 Parameter Search", bg=BG, fg=TEXT,
                 font=FONT_TITLE).pack(side="left")
        tk.Label(header, text="Find datasets by Chemistry / Format / Dimension / Capacity / "
                              "Cycles / Purchase Date - no SQL required",
                 bg=BG, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left", padx=(16, 0))
        self.search_status_dot = tk.Label(header, text="●", bg=BG, fg=DANGER, font=("Segoe UI", 14))
        self.search_status_dot.pack(side="right")
        self.search_status_label = tk.Label(header, text="Not connected", bg=BG, fg=TEXT_MUTED, font=FONT_SMALL)
        self.search_status_label.pack(side="right", padx=(0, 8))

        self.search_connect_btn = ttk.Button(header, text="Connect",
                                              command=self.show_connection_dialog,
                                              style="Accent.TButton")
        self.search_connect_btn.pack(side="right", padx=(8, 0))

    def _build_ui(self):
        self.search_conn_screen = ConnectionScreen(self, self)
        self.search_conn_screen.place(x=0, y=0, relwidth=1, relheight=1)

        self.search_main_frame = tk.Frame(self, bg=BG)

        main_container = ttk.Frame(self.search_main_frame, style="Panel.TFrame")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)

        form_outer = ttk.LabelFrame(main_container, text="Search Criteria", style="Step.TLabelframe")
        form_outer.pack(side="left", fill="y", padx=(0, 20))
        form_canvas = tk.Canvas(form_outer, bg=PANEL, highlightthickness=0, width=340)
        form_scroll = ttk.Scrollbar(form_outer, orient="vertical", command=form_canvas.yview)
        form_panel = tk.Frame(form_canvas, bg=PANEL)
        form_panel.bind("<Configure>", lambda e: form_canvas.configure(scrollregion=form_canvas.bbox("all")))
        _form_win = form_canvas.create_window((0, 0), window=form_panel, anchor="nw")
        form_canvas.bind("<Configure>", lambda e: form_canvas.itemconfig(_form_win, width=e.width))
        form_canvas.configure(yscrollcommand=form_scroll.set)
        form_canvas.pack(side="left", fill="both", expand=True)
        form_scroll.pack(side="right", fill="y")
        register_wheel_canvas(form_canvas)

        ttk.Label(form_panel, text="Leave a field as \"None\" / blank to ignore it.",
                  style="Muted.TLabel").pack(anchor="w", padx=10, pady=(10, 6))

        def labeled(parent, label_text):
            box = tk.Frame(parent, bg=PANEL)
            box.pack(fill="x", padx=10, pady=(0, 10))
            ttk.Label(box, text=label_text, style="Panel.TLabel").pack(anchor="w")
            return box

        box = labeled(form_panel, "Group")
        self.f_group = tk.StringVar(value="")
        ttk.Entry(box, textvariable=self.f_group, font=FONT).pack(fill="x", pady=(2, 0))
        ToolTip(box, "Type a group number or name, e.g. 1, 01, g01 or \"group 1\" all find G01. "
                     "Only the group name is highlighted in yellow.")

        box = labeled(form_panel, "Cell")
        self.f_cell = tk.StringVar(value="")
        ttk.Entry(box, textvariable=self.f_cell, font=FONT).pack(fill="x", pady=(2, 0))
        ToolTip(box, "Type a cell number or name, e.g. 1, 01, c01 or \"cell 1\" all find C01. "
                     "Only the cell name is highlighted in yellow.")

        box = labeled(form_panel, "Chemistry")
        self.f_chemistry = tk.StringVar(value="None")
        ttk.Combobox(box, textvariable=self.f_chemistry, state="normal", font=FONT,
                     values=["None", "NMC", "LFP", "NA"]).pack(fill="x", pady=(2, 0))

        box = labeled(form_panel, "Format")
        self.f_format = tk.StringVar(value="None")
        ttk.Combobox(box, textvariable=self.f_format, state="normal", font=FONT,
                     values=["None", "CYLINDRICAL", "POUCH", "PRISMATIC"]).pack(fill="x", pady=(2, 0))

        box = labeled(form_panel, "Dimension")
        self.f_dimension = tk.StringVar(value="None")
        ttk.Entry(box, textvariable=self.f_dimension, font=FONT).pack(fill="x", pady=(2, 0))

        box = labeled(form_panel, "Nominal Capacity (Ah)")
        self.f_capacity = tk.StringVar(value="None")
        ttk.Entry(box, textvariable=self.f_capacity, font=FONT).pack(fill="x", pady=(2, 0))

        box = labeled(form_panel, "Number of Cycles")
        self.f_cycles = tk.StringVar(value="None")
        ttk.Entry(box, textvariable=self.f_cycles, font=FONT).pack(fill="x", pady=(2, 0))

        box = labeled(form_panel, "Purchase Date (Day / Month / Year)")
        date_row = tk.Frame(box, bg=PANEL)
        date_row.pack(fill="x", pady=(2, 0))
        days = ["None"] + [f"{d:02d}" for d in range(1, 32)]
        months = ["None"] + [f"{m:02d}" for m in range(1, 13)]
        years = ["None"] + [str(y) for y in range(datetime.date.today().year - 30,
                                                    datetime.date.today().year + 1)]
        self.f_day = tk.StringVar(value="None")
        self.f_month = tk.StringVar(value="None")
        self.f_year = tk.StringVar(value="None")
        ttk.Combobox(date_row, textvariable=self.f_day, values=days, width=6,
                     state="readonly").pack(side="left", padx=(0, 4))
        ttk.Combobox(date_row, textvariable=self.f_month, values=months, width=6,
                     state="readonly").pack(side="left", padx=(0, 4))
        ttk.Combobox(date_row, textvariable=self.f_year, values=years, width=8,
                     state="readonly").pack(side="left")

        ttk.Separator(form_panel, orient="horizontal").pack(fill="x", padx=10, pady=(4, 10))

        box = labeled(form_panel, "Requested Parameter (e.g. Frequency)")
        self.f_param = tk.StringVar(value="")
        param_entry = ttk.Entry(box, textvariable=self.f_param, font=FONT)
        param_entry.pack(fill="x", pady=(2, 0))
        ToolTip(box, "Column name(s) to look for in every matching dataset. "
                     "Separate several parameters with commas. "
                     "Leave blank, then use 'View Data' on any result to explore it directly.")
        ttk.Label(box, text="You can enter multiple parameters separated by commas, "
                            "e.g. Frequency, Voltage, Current",
                  style="Muted.TLabel", wraplength=300, justify="left").pack(anchor="w", pady=(3, 0))

        ttk.Separator(form_panel, orient="horizontal").pack(fill="x", padx=10, pady=(4, 10))

        self.limit_box = tk.Frame(form_panel, bg=PANEL)
        self.limit_box.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Label(self.limit_box, text="\U0001F4CF Value Limits", style="Panel.TLabel",
                  font=FONT_BOLD).pack(anchor="w")
        self.limit_state_label = ttk.Label(
            self.limit_box, text="",
            style="Muted.TLabel", wraplength=300, justify="left")
        self.limit_state_label.pack(anchor="w", pady=(2, 6))

        row = tk.Frame(self.limit_box, bg=PANEL)
        row.pack(fill="x")
        self.f_limit_min = tk.StringVar(value="")
        self.f_limit_max = tk.StringVar(value="")
        ttk.Label(row, text="Min", style="Panel.TLabel").pack(side="left")
        self.limit_min_entry = ttk.Entry(row, textvariable=self.f_limit_min, width=11, font=FONT)
        self.limit_min_entry.pack(side="left", padx=(4, 12))
        ttk.Label(row, text="Max", style="Panel.TLabel").pack(side="left")
        self.limit_max_entry = ttk.Entry(row, textvariable=self.f_limit_max, width=11, font=FONT)
        self.limit_max_entry.pack(side="left", padx=(4, 0))

        self.limit_range_label = ttk.Label(self.limit_box, text="", style="Muted.TLabel",
                                           wraplength=300, justify="left")
        self.limit_range_label.pack(anchor="w", pady=(6, 4))

        lbtn = tk.Frame(self.limit_box, bg=PANEL)
        lbtn.pack(fill="x")
        self.limit_full_btn = ttk.Button(lbtn, text="\u2194 Use full range", style="Ghost.TButton",
                                         command=self._use_full_range)
        self.limit_full_btn.pack(side="left")
        self.limit_reset_btn = ttk.Button(lbtn, text="\u21BA Reset", style="Ghost.TButton",
                                          command=self._reset_limits)
        self.limit_reset_btn.pack(side="left", padx=(6, 0))
        ToolTip(self.limit_box, "Values of the Requested Parameter between Min and Max are highlighted "
                                "in yellow; the other values stay visible. When you export (PDF / Excel) "
                                "you choose: only the highlighted values, or the complete data "
                                "with the highlighted values in yellow. "
                                "The exact range found in the data is displayed below the boxes.")
        self._param_range = None
        self._limit_widgets = (self.limit_min_entry, self.limit_max_entry,
                               self.limit_full_btn, self.limit_reset_btn)
        self._update_limit_lock()

        for var in (self.f_group, self.f_cell, self.f_chemistry, self.f_format, self.f_dimension,
                    self.f_capacity, self.f_cycles, self.f_day, self.f_month,
                    self.f_year, self.f_param, self.f_limit_min, self.f_limit_max):
            var.trace_add("write", self._schedule_auto_search)
        self.f_param.trace_add("write", lambda *_: self._update_limit_lock())

        btn_row = tk.Frame(form_panel, bg=PANEL)
        btn_row.pack(fill="x", padx=10, pady=(6, 4))
        ttk.Label(btn_row, text="⚡ Results update live as you type/select",
                  style="Muted.TLabel").pack(side="left")
        ttk.Button(btn_row, text="✕ Clear", style="Ghost.TButton",
                   command=self._clear_filters).pack(side="right")

        self.search_progress = ttk.Progressbar(form_panel, mode="indeterminate")
        self.search_progress.pack_forget()
        ttk.Frame(form_panel, style="Panel.TFrame").pack(pady=2)

        results_outer = ttk.Frame(main_container, style="Panel.TFrame")
        results_outer.pack(side="right", fill="both", expand=True)

        summary_row = tk.Frame(results_outer, bg=BG)
        summary_row.pack(fill="x", pady=(0, 10))
        summary_text_col = tk.Frame(summary_row, bg=BG)
        summary_text_col.pack(side="left", fill="x", expand=True)
        self.search_summary_label = ttk.Label(summary_text_col, text="🔎 Enter your criteria to search.",
                                               style="Muted.TLabel", font=FONT_BOLD)
        self.search_summary_label.pack(anchor="w")
        self.search_summary_sub = ttk.Label(summary_text_col, text="", style="Muted.TLabel")
        self.search_summary_sub.pack(anchor="w")

        export_row = tk.Frame(summary_row, bg=BG)
        export_row.pack(side="right", anchor="n")
        self.export_pdf_btn = ttk.Button(export_row, text="\U0001F4C4 Export PDF", style="Ghost.TButton",
                                          command=self._export_results_pdf, state="disabled")
        self.export_pdf_btn.pack(side="left", padx=(0, 6))
        self.export_xlsx_btn = ttk.Button(export_row, text="\U0001F4CA Export Excel", style="Ghost.TButton",
                                           command=self._export_results_xlsx, state="disabled")
        self.export_xlsx_btn.pack(side="left")
        self._last_matches = []
        self._last_criteria = {}

        results_canvas = tk.Canvas(results_outer, bg=BG, highlightthickness=0)
        results_scrollbar = ttk.Scrollbar(results_outer, orient="vertical", command=results_canvas.yview)
        self.results_frame = ttk.Frame(results_canvas, style="Panel.TFrame")

        self.results_frame.bind("<Configure>", lambda e: results_canvas.configure(
            scrollregion=results_canvas.bbox("all")))
        results_canvas_window = results_canvas.create_window((0, 0), window=self.results_frame, anchor="nw")
        results_canvas.bind("<Configure>", lambda e: results_canvas.itemconfig(results_canvas_window, width=e.width))
        results_canvas.configure(yscrollcommand=results_scrollbar.set)

        results_canvas.pack(side="left", fill="both", expand=True)
        results_scrollbar.pack(side="right", fill="y")

        register_wheel_canvas(results_canvas)


    def show_connection_dialog(self):
        self.search_conn_screen.tkraise()

    def set_connected_status(self, connected: bool, detail: str = ""):
        if connected:
            self.search_status_dot.config(fg=ACCENT)
            self.search_status_label.config(text=detail or "Connected")
            self.search_connect_btn.config(text="Disconnect", command=self.disconnect)
            self.search_conn_screen.place_forget()
            self.search_main_frame.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.search_status_dot.config(fg=DANGER)
            self.search_status_label.config(text="Not connected")
            self.search_connect_btn.config(text="Connect", command=self.show_connection_dialog)
            self.search_main_frame.place_forget()
            self.search_conn_screen.place(x=0, y=0, relwidth=1, relheight=1)

    def disconnect(self):
        self.engine_root = None
        self.set_connected_status(False)

    def show_frame(self, name):
        if name == "ConnectionScreen":
            self.search_conn_screen.tkraise()
        else:
            self.search_main_frame.tkraise()


    @staticmethod
    def _norm(value):
        """Blank or the literal 'None' (any case) both mean 'not filtering
        on this field'."""
        v = (value or "").strip()
        if not v or v.lower() == "none":
            return None
        return v

    def _clear_filters(self):
        for var in (self.f_chemistry, self.f_format, self.f_dimension, self.f_capacity,
                    self.f_cycles, self.f_day, self.f_month, self.f_year):
            var.set("None")
        for _v in (self.f_group, self.f_cell):
            _v.set("")
        self.f_param.set("")
        self.f_limit_min.set("")
        self.f_limit_max.set("")
        self.search_summary_label.config(text="🔎 Enter your criteria to search.")
        self.search_summary_sub.config(text="")
        for child in self.results_frame.winfo_children():
            child.destroy()

    @staticmethod
    def _split_params(raw):
        """'Frequency, Voltage ,frequency' -> ['Frequency', 'Voltage'] (comma
        separated, blanks and case-insensitive duplicates dropped)."""
        out, seen = [], set()
        for part in (raw or "").split(","):
            p = part.strip()
            if not p or p.lower() == "none" or p.lower() in seen:
                continue
            seen.add(p.lower())
            out.append(p)
        return out

    def _collect_criteria(self):
        params = self._split_params(self.f_param.get())
        return {
            "params": params,
            "group": self._norm(self.f_group.get()),
            "cell": self._norm(self.f_cell.get()),
            "chemistry": self._norm(self.f_chemistry.get()),
            "format": self._norm(self.f_format.get()),
            "dimension": self._norm(self.f_dimension.get()),
            "capacity": self._norm(self.f_capacity.get()),
            "cycles": self._norm(self.f_cycles.get()),
            "day": self._norm(self.f_day.get()),
            "month": self._norm(self.f_month.get()),
            "year": self._norm(self.f_year.get()),
            "param": ", ".join(params) if params else None,
            "limit_min": self._parse_limits()[0],
            "limit_max": self._parse_limits()[1],
        }

    @staticmethod
    def _naming_criteria(criteria):
        """Map the UI's filter fields onto the {chemistry, format,
        dimension, nominal_capacity, no_of_cycles, bought_date, parameter}
        shape used by naming_convention_table_matches()/
        generate_workbench_search_sql(), combining Day/Month/Year into a
        single DD_MM_YYYY bought-date filter (any of the three left as
        None just widens that part of the match)."""
        return {
            "chemistry": criteria["chemistry"],
            "format": criteria["format"],
            "dimension": criteria["dimension"],
            "nominal_capacity": criteria["capacity"],
            "no_of_cycles": criteria["cycles"],
            "bought_date": bought_date_regex_fragment(criteria["day"], criteria["month"], criteria["year"]),
            "parameter": ", ".join(criteria.get("params", [])) or None,
        }

    def _residual_naming_criteria(self, criteria, group_meta, cell_meta):
        """Fields the table-naming-convention fallback still needs to check
        against each table name, because no local group_meta.json /
        cell_meta.json was found to already answer them - this keeps every
        existing metadata-file-based match completely untouched wherever
        that metadata exists, and only parses table names where it
        doesn't (e.g. databases populated directly in MySQL/Workbench)."""
        full = self._naming_criteria(criteria)
        residual = {}
        if not group_meta:
            for k in ("chemistry", "format", "dimension", "nominal_capacity"):
                residual[k] = full.get(k)
        if not cell_meta:
            for k in ("no_of_cycles", "bought_date"):
                residual[k] = full.get(k)
        return residual

    def _update_limit_lock(self):
        """The Min/Max boxes are always unlocked and always work, with or
        without a Requested Parameter."""
        for w in self._limit_widgets:
            try:
                w.config(state="normal")
            except Exception:
                pass
        has_param = bool((self.f_param.get() or "").strip())
        if has_param:
            self.limit_state_label.config(
                text=f"\U0001F4CF Values of '{self.f_param.get().strip()}' inside Min/Max are highlighted yellow")
            if self._param_range is None:
                self.limit_range_label.config(text="Exact range: searching\u2026", foreground=TEXT_MUTED)
        else:
            self._param_range = None
            self.limit_state_label.config(
                text="\U0001F4CF Type Min / Max any time - every number inside them is highlighted yellow "
                     "(in the Requested Parameter if you enter one, otherwise in all columns)")
            self.limit_range_label.config(text="", foreground=TEXT_MUTED)

    def _use_full_range(self):
        if not self._param_range:
            return
        lo, hi, _n = self._param_range
        self.f_limit_min.set(self._fmt_num(lo))
        self.f_limit_max.set(self._fmt_num(hi))

    def _reset_limits(self):
        self.f_limit_min.set("")
        self.f_limit_max.set("")

    @staticmethod
    def _fmt_num(v):
        try:
            return f"{float(v):.10g}"
        except Exception:
            return str(v)

    def _parse_limits(self):
        """Return (lo, hi, error). Empty box -> None (no limit on that side)."""
        vals = []
        for var, name in ((self.f_limit_min, "Min"), (self.f_limit_max, "Max")):
            raw = (var.get() or "").strip()
            if not raw:
                vals.append(None)
                continue
            try:
                vals.append(_robust_atof(raw))
            except Exception:
                return None, None, f"{name} '{raw}' is not a number"
        lo, hi = vals
        if lo is not None and hi is not None and lo > hi:
            return None, None, "Min is bigger than Max"
        return lo, hi, None

    def _active_limits(self):
        """(lo, hi) when a valid Min and/or Max is typed for a Requested
        Parameter, else None. None means 'no limit' -> exports behave
        normally and contain everything."""
        lo, hi, err = self._parse_limits()
        if err or (lo is None and hi is None):
            return None
        return lo, hi

    def _export_matches(self):
        """The result cards to export. With an active limit only the cards
        that actually contain values inside the limit (the highlighted ones)
        are exported; without a limit, everything is exported."""
        has_params = bool(self._last_criteria.get("params"))
        if not self._active_limits() and not has_params:
            return list(self._last_matches)
        return [m for m in self._last_matches if m.get("status") == "found"]

    def _ask_export_mode(self):
        """Ask what to save. Returns 'only' (just the highlighted values),
        'all' (the whole data, highlighted values marked yellow) or None if
        cancelled. Shown whenever a Requested Parameter and/or a Min/Max is
        set; with neither there is nothing highlighted, so 'all' is returned
        silently."""
        limits = self._active_limits()
        has_params = bool(self._last_criteria.get("params"))
        if not limits and not has_params:
            return "all"
        if limits:
            only_desc = "Saves just the values that fall between your Min and Max."
            all_desc = ("Saves the complete data and colors the values between your "
                        "Min and Max yellow.")
        else:
            only_desc = "Saves just the column of the parameter you searched for."
            all_desc = ("Saves the complete data and colors the parameter column "
                        "you searched for yellow.")
        result = {"mode": None}
        win = tk.Toplevel(self)
        win.title("What do you want to save?")
        win.configure(bg=PANEL)
        win.resizable(False, False)
        win.transient(self.winfo_toplevel())
        body = tk.Frame(win, bg=PANEL, padx=20, pady=18)
        body.pack(fill="both", expand=True)
        tk.Label(body, text="What do you want to save?", bg=PANEL, fg=TEXT,
                 font=FONT_BOLD).pack(anchor="w", pady=(0, 10))

        def choose(mode):
            result["mode"] = mode
            win.destroy()

        for mode, title, desc in (
                ("only", "Highlighted Values Only" if limits else "Searched Parameter Only",
                 only_desc),
                ("all", "Complete Data + Yellow Highlights", all_desc)):
            card = tk.Frame(body, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER)
            card.pack(fill="x", pady=5)
            ttk.Button(card, text=title, style="Accent.TButton",
                       command=lambda m=mode: choose(m)).pack(anchor="w", padx=10, pady=(10, 4))
            tk.Label(card, text=desc, bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL,
                     wraplength=380, justify="left").pack(anchor="w", padx=12, pady=(0, 10))
        ttk.Button(body, text="Cancel", style="Ghost.TButton",
                   command=win.destroy).pack(anchor="e", pady=(8, 0))
        win.bind("<Escape>", lambda e: win.destroy())
        win.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - win.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - win.winfo_height()) // 3
        win.geometry(f"+{max(0, x)}+{max(0, y)}")
        win.grab_set()
        win.wait_window()
        return result["mode"]

    @staticmethod
    def _readable_frame(df, mask):
        """Give the frame (and its highlight mask) readable column titles."""
        old = list(df.columns)
        new = pretty_columns(old)
        mapping = dict(zip(old, new))
        df = df.copy()
        df.columns = new
        if mask is not None:
            mask = mask.rename(columns=mapping)
        return df, mask

    @staticmethod
    def _export_title(m):
        """'Group 1 / Cell 2 / Charge Cycle 1 - Voltage' for a result card."""
        where = " / ".join(x for x in (pretty_group(m.get("db")), pretty_cell(m.get("cell")),
                                       pretty_dataset(m.get("table"))) if x)
        col = pretty_name(m.get("column")) if m.get("column") else "All number columns"
        return f"{where}  \u2014  {col}"

    @staticmethod
    def _export_details_text(m):
        """'Dimension: 786  |  Nominal Capacity: 3.5 Ah  |  ...' (or '')."""
        return "  |  ".join(f"{k}: {v}" for k, v in
                            dataset_details(m.get("db"), m.get("cell"), m.get("table")) if v)

    def _export_criteria_bits(self):
        """Friendly 'Label: value' pieces for the PDF criteria line."""
        crit = self._last_criteria
        labels = (("group", "Group"), ("cell", "Cell"), ("chemistry", "Chemistry"),
                  ("format", "Cell Format"), ("dimension", "Dimension"),
                  ("capacity", "Nominal Capacity"), ("cycles", "No. of Cycles"),
                  ("day", "Bought Day"), ("month", "Bought Month"), ("year", "Bought Year"),
                  ("param", "Requested Parameter"))
        bits = []
        for key, label in labels:
            v = crit.get(key)
            if v in (None, "", "None", []):
                continue
            if key == "group":
                v = pretty_group(v)
            elif key == "cell":
                v = pretty_cell(v)
            bits.append(f"{label}: {v}")
        return bits

    def _export_mode_note(self, mode, limits):
        """One-line description of what an export contains."""
        if limits:
            rng = (f"{self._fmt_num(limits[0]) if limits[0] is not None else 'any'} to "
                   f"{self._fmt_num(limits[1]) if limits[1] is not None else 'any'}")
            if mode == "only":
                return f"Only the values inside your range ({rng}) are saved."
            return f"All data is saved; values inside your range ({rng}) are yellow."
        if mode == "only":
            return "Only the searched parameter column is saved."
        return "All data is saved; the searched parameter column is yellow."

    @staticmethod
    def _preview_column_only(m):
        df, col = m.get("preview"), m.get("column")
        if df is not None and col in getattr(df, "columns", []):
            return df[[col]].copy()
        return None

    def _limited_frame(self, df, col, limits):
        """Keep only the rows of df whose `col` value is inside `limits`.
        Non-numeric columns can't be limited and are returned unchanged."""
        if not limits or df is None or col not in df.columns:
            return df
        numeric = pd.to_numeric(df[col], errors="coerce")
        if numeric.notna().sum() == 0:
            return df
        lo, hi = limits
        mask = numeric.notna()
        if lo is not None:
            mask &= numeric >= lo
        if hi is not None:
            mask &= numeric <= hi
        return df[mask].reset_index(drop=True)

    def _export_summary_rows(self, with_details=True):
        """One row per exported result card (only the highlighted ones when
        a value limit is active). with_details adds Dimension, Nominal
        Capacity, No. of Cycles, Bought Date and State of Charge columns."""
        rows = []
        for m in self._export_matches():
            st = m.get("stats") or {}
            details = ({k: v for k, v in dataset_details(m.get("db"), m.get("cell"),
                                                         m.get("table"))}
                       if with_details else {})
            rows.append({
                "Group": pretty_group(m.get("db", "")),
                "Cell": pretty_cell(m.get("cell", "")),
                "Dataset": pretty_dataset(m.get("table", "")),
                **details,
                "Status": self._STATUS_STYLE.get(m["status"], ("", m["status"], ""))[1],
                "Requested Parameter": m.get("param", self._last_criteria.get("param", "")),
                "Matched Column": pretty_name(m.get("column")) if m.get("column") else "All number columns",
                "Data Min": st.get("min"),
                "Data Max": st.get("max"),
                "Values Inside Limit": st.get("n_in_range"),
                "Total Rows": m.get("total_rows"),
            })
        return rows

    def _export_default_name(self, ext):
        param = (self._last_criteria.get("param") or "search_results").strip() or "search_results"
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{sanitize_name(param)}_{stamp}.{ext}"

    def _export_results_xlsx(self):
        if not self._last_matches:
            messagebox.showinfo("Nothing to export", "Run a search first.")
            return
        limits = self._active_limits()
        mode = self._ask_export_mode()
        if mode is None:
            return
        self._export_mode = mode
        export_matches = self._export_matches()
        if not export_matches:
            messagebox.showinfo("Nothing to export",
                                "No values fall inside your Min/Max limit, so there is nothing "
                                "highlighted to export.")
            return
        rows = self._export_summary_rows()
        path = filedialog.asksaveasfilename(
            title="Export search results to Excel",
            defaultextension=".xlsx",
            initialfile=self._export_default_name("xlsx"),
            filetypes=[("Excel workbook", "*.xlsx")])
        if not path:
            return
        try:
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter

            header_fill = PatternFill("solid", fgColor="C0552A")
            header_font = Font(bold=True, color="FFFFFF")
            in_limit_fill = PatternFill("solid", fgColor="F5E642")
            thin = Side(style="thin", color="D9D2C5")
            border = Border(left=thin, right=thin, top=thin, bottom=thin)

            def _style_header_row(ws, ncols, row=1):
                for c in range(1, ncols + 1):
                    cell = ws.cell(row=row, column=c)
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                ws.freeze_panes = ws.cell(row=row + 1, column=1).coordinate

            def _autofit(ws, min_width=10, max_width=45):
                for col_cells in ws.columns:
                    length = max((len(str(c.value)) if c.value is not None else 0) for c in col_cells)
                    letter = get_column_letter(col_cells[0].column)
                    ws.column_dimensions[letter].width = max(min_width, min(length + 3, max_width))

            def _border_all(ws, nrows, ncols):
                for r in range(1, nrows + 1):
                    for c in range(1, ncols + 1):
                        ws.cell(row=r, column=c).border = border

            summary_df = pd.DataFrame(rows)
            with pd.ExcelWriter(path, engine="openpyxl") as writer:
                summary_df.to_excel(writer, sheet_name="Summary", index=False)
                ws_sum = writer.sheets["Summary"]
                _style_header_row(ws_sum, len(summary_df.columns))
                _border_all(ws_sum, len(summary_df) + 1, len(summary_df.columns))
                _autofit(ws_sum)
                ws_sum.auto_filter.ref = ws_sum.dimensions

                lo, hi, err = self._parse_limits()
                used_sheets = set(writer.book.sheetnames)
                for i, m in enumerate(export_matches):
                    if m.get("preview") is None or m["preview"].empty:
                        continue
                    df, in_limit_mask = self._export_frame(m, limits, mode)
                    if df is None or df.empty:
                        continue
                    df, in_limit_mask = self._readable_frame(df, in_limit_mask)
                    label = pretty_name(m.get("column")) if m.get("column") else "All columns"
                    base = re.sub(r"[\[\]:*?/\\]", "", f"{pretty_group(m.get('db'))} - "
                                  f"{pretty_cell(m.get('cell'))} - {label}").strip()[:31] \
                        or f"Dataset {i+1}"
                    sheet, n = base, 1
                    while sheet.lower() in {u.lower() for u in used_sheets}:
                        n += 1
                        suffix = f" ({n})"
                        sheet = base[:31 - len(suffix)] + suffix
                    used_sheets.add(sheet)

                    df.to_excel(writer, sheet_name=sheet, index=False, startrow=3)
                    ws = writer.sheets[sheet]
                    ws["A1"] = self._export_title(m)
                    ws["A1"].font = Font(bold=True, size=12)
                    ws["A2"] = self._export_mode_note(mode, limits)
                    ws["A2"].font = Font(italic=True, color="6B6153")
                    ws["A3"] = self._export_details_text(m)
                    ws["A3"].font = Font(color="6B6153")

                    ncols = len(df.columns)
                    _style_header_row(ws, ncols, row=4)
                    _border_all(ws, len(df) + 4, ncols)
                    _autofit(ws)
                    if in_limit_mask is not None:
                        for mcol in in_limit_mask.columns:
                            col_idx = list(df.columns).index(mcol) + 1
                            for r, flag in enumerate(in_limit_mask[mcol], start=5):
                                if flag:
                                    ws.cell(row=r, column=col_idx).fill = in_limit_fill
        except Exception as exc:
            messagebox.showerror("Export failed", f"Could not write the Excel file:\n{exc}")
            return
        messagebox.showinfo("Exported", f"Search results exported to:\n{path}")

    def _export_results_pdf(self):
        if not self._last_matches:
            messagebox.showinfo("Nothing to export", "Run a search first.")
            return
        limits = self._active_limits()
        mode = self._ask_export_mode()
        if mode is None:
            return
        self._export_mode = mode
        export_matches = self._export_matches()
        if not export_matches:
            messagebox.showinfo("Nothing to export",
                                "No values fall inside your Min/Max limit, so there is nothing "
                                "highlighted to export.")
            return
        path = filedialog.asksaveasfilename(
            title="Export search results to PDF",
            defaultextension=".pdf",
            initialfile=self._export_default_name("pdf"),
            filetypes=[("PDF document", "*.pdf")])
        if not path:
            return
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.lib.units import mm
            from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                             Paragraph, Spacer, PageBreak)
            from reportlab.lib.styles import getSampleStyleSheet

            styles = getSampleStyleSheet()
            story = []
            crit = self._last_criteria
            story.append(Paragraph("Data Tools Suite \u2014 Search Results", styles["Title"]))
            crit_bits = self._export_criteria_bits()
            if limits:
                crit_bits.append(f"Value Limit: {self._fmt_num(limits[0]) if limits[0] is not None else 'any'}"
                                 f" to {self._fmt_num(limits[1]) if limits[1] is not None else 'any'}"
                                 )
            if crit_bits:
                story.append(Paragraph("Criteria \u2014 " + ", ".join(crit_bits), styles["Normal"]))
            story.append(Paragraph("Export \u2014 " + self._export_mode_note(mode, limits),
                                    styles["Normal"]))
            story.append(Spacer(1, 10))

            rows = self._export_summary_rows(with_details=False)
            headers = list(rows[0].keys()) if rows else []
            table_data = [headers] + [[("" if r[h] is None else str(r[h])) for h in headers] for r in rows]
            tbl = Table(table_data, repeatRows=1)
            tbl.setStyle(TableStyle([
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("LINEBELOW", (0, 0), (-1, 0), 1, colors.black),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3ede2")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            story.append(tbl)

            lo, hi, err = self._parse_limits()
            for m in export_matches:
                if m.get("preview") is None or m["preview"].empty:
                    continue
                df, in_limit_mask = self._export_frame(m, limits, mode)
                if df is None or df.empty:
                    continue
                df, in_limit_mask = self._readable_frame(df, in_limit_mask)
                story.append(PageBreak())
                story.append(Paragraph(self._export_title(m).replace("&", "&amp;").replace("<", "&lt;"), styles["Heading3"]))
                det = self._export_details_text(m)
                if det:
                    story.append(Paragraph(det.replace("&", "&amp;").replace("<", "&lt;"),
                                            styles["Normal"]))
                    story.append(Spacer(1, 4))
                from reportlab.pdfbase.pdfmetrics import stringWidth
                FS = 7
                def fmt(v):
                    if pd.isna(v):
                        return ""
                    if isinstance(v, float):
                        return f"{v:.6g}"
                    return str(v)
                names = [str(c) for c in df.columns]
                text_rows = [[fmt(v) for v in row] for row in df.itertuples(index=False)]
                widths = []
                for j, nm in enumerate(names):
                    longest = max([stringWidth(nm, "Helvetica-Bold", FS)] +
                                  [stringWidth(r[j][:24], "Helvetica", FS) for r in text_rows[:2000]])
                    widths.append(min(longest, 120) + 8)
                row_w = stringWidth(str(len(text_rows)), "Helvetica", FS) + 12
                avail = landscape(A4)[0] - 28 * mm
                blocks, cur, used = [], [], row_w
                for j, w in enumerate(widths):
                    if cur and used + w > avail:
                        blocks.append(cur)
                        cur, used = [], row_w
                    cur.append(j)
                    used += w
                if cur:
                    blocks.append(cur)
                for bi, block in enumerate(blocks):
                    if bi:
                        story.append(Spacer(1, 12))
                    if len(blocks) > 1:
                        story.append(Paragraph(f"Columns part {bi + 1} of {len(blocks)}", styles["Italic"]))
                    data = [["#"] + [names[j][:40] for j in block]]
                    for ri, r in enumerate(text_rows, start=1):
                        data.append([str(ri)] + [r[j][:24] for j in block])
                    dtbl = Table(data, colWidths=[row_w] + [widths[j] for j in block], repeatRows=1)
                    style_cmds = [
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                        ("FONTSIZE", (0, 0), (-1, -1), FS),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e7dcc8")),
                        ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#f3ede2")),
                        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                        ("LINEBELOW", (0, 0), (-1, 0), 1, colors.black),
                        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                        ("TOPPADDING", (0, 0), (-1, -1), 2),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                    ]
                    if in_limit_mask is not None:
                        for mcol in in_limit_mask.columns:
                            j = list(df.columns).index(mcol)
                            if j not in block:
                                continue
                            ci = block.index(j) + 1
                            for r, flag in enumerate(in_limit_mask[mcol], start=1):
                                if flag:
                                    style_cmds.append(("BACKGROUND", (ci, r), (ci, r),
                                                        colors.HexColor("#f5e642")))
                    dtbl.setStyle(TableStyle(style_cmds))
                    story.append(dtbl)

            doc = SimpleDocTemplate(path, pagesize=landscape(A4),
                                     leftMargin=14 * mm, rightMargin=14 * mm,
                                     topMargin=14 * mm, bottomMargin=14 * mm)
            doc.build(story)
        except Exception as exc:
            messagebox.showerror("Export failed", f"Could not write the PDF file:\n{exc}")
            return
        messagebox.showinfo("Exported", f"Search results exported to:\n{path}")

    @staticmethod
    def _text_matches(filter_val, actual_val) -> bool:
        if filter_val is None:
            return True
        return str(filter_val).strip().lower() == str(actual_val or "").strip().lower()

    @staticmethod
    def _number_matches(filter_val, actual_val) -> bool:
        if filter_val is None:
            return True
        try:
            return abs(float(filter_val) - float(actual_val)) < 1e-6
        except (TypeError, ValueError):
            return str(filter_val).strip().lower() == str(actual_val or "").strip().lower()

    def _group_matches(self, criteria, group_meta) -> bool:
        if not group_meta:
            return True
        return (self._text_matches(criteria["chemistry"], group_meta.get("chemistry"))
                and self._text_matches(criteria["format"], group_meta.get("format"))
                and self._text_matches(criteria["dimension"], group_meta.get("dimension"))
                and self._number_matches(criteria["capacity"], group_meta.get("nominal_capacity")))

    @staticmethod
    def _keyword_matches(keyword, *haystack_values) -> bool:
        """True if keyword is None, or appears as a substring (case-
        insensitive) in any of the given values."""
        """Quick-search matcher. Every space-separated word typed must match
        at least one of the values. A word matches a value when its letter
        groups and number groups appear in that value in the same order, so
        'sarmad918' finds 'sarmadsaleem91892' but 'sarmad918999' does not.
        Case and punctuation (_ - . spaces) are ignored."""
        if not keyword:
            return True
        norm = lambda t: re.sub(r"[^a-z0-9]", "", str(t or "").lower())
        values = [norm(v) for v in haystack_values]

        def word_matches(word):
            segs = re.findall(r"[a-z]+|[0-9]+", norm(word))
            if not segs:
                return True
            for val in values:
                pos = 0
                for seg in segs:
                    i = val.find(seg, pos)
                    if i < 0:
                        break
                    pos = i + len(seg)
                else:
                    return True
            return False

        return all(word_matches(w) for w in str(keyword).split())

    @staticmethod
    def _highlight_spans(keyword, text):
        """Return [(start, end), ...] character ranges of `text` that the Quick
        Search words matched (same rules as _keyword_matches)."""
        if not keyword or not text:
            return []
        text = str(text)
        chars, idx = [], []
        for i, ch in enumerate(text):
            c = ch.lower()
            if c.isalnum() and c.isascii():
                chars.append(c)
                idx.append(i)
        norm = "".join(chars)
        spans = []
        for word in str(keyword).split():
            segs = re.findall(r"[a-z]+|[0-9]+", re.sub(r"[^a-z0-9]", "", word.lower()))
            if not segs:
                continue
            pos, found = 0, []
            for seg in segs:
                i = norm.find(seg, pos)
                if i < 0:
                    found = None
                    break
                found.append((i, i + len(seg)))
                pos = i + len(seg)
            if found:
                for a, b in found:
                    spans.append((idx[a], idx[b - 1] + 1))
        return spans

    @staticmethod
    def _filter_spans(criteria, text):
        """Character ranges of `text` (a dataset/file name) matched by the Dimension,
        Capacity, Cycles and Purchase-date filters (same naming convention as the search)."""
        text = str(text or "")
        spans = []

        def add(pattern):
            try:
                for mt in re.finditer(pattern, text, re.IGNORECASE):
                    if mt.lastindex and mt.span(1)[0] >= 0:
                        spans.append(mt.span(1))
            except re.error:
                pass

        if criteria.get("dimension"):
            add(r"(?<![^_])(" + _regex_literal(criteria["dimension"]) + r")(?![^_])")
        if criteria.get("capacity"):
            add(r"nct_?(" + _regex_literal(criteria["capacity"]) + r")(?![0-9])")
        if criteria.get("cycles"):
            add(r"noc(" + _regex_literal(criteria["cycles"]) + r")(?![0-9])")
        frag = bought_date_regex_fragment(criteria.get("day"), criteria.get("month"), criteria.get("year"))
        if frag:
            add(r"bd_?(" + frag + r")")
        return spans

    _ID_WORDS = {"g": "group", "c": "cell"}
    _ID_QUERY_RE = r"([a-z]*)[\s_\-:#.]*(\d+)"

    @staticmethod
    def _id_letters_ok(typed, name_letters):
        """Does the typed prefix ('', 'g', 'gr', 'group', 'c', 'cell' ...) fit the
        letters of a real name ('G' / 'C')? Empty typed letters fit everything."""
        typed, name_letters = (typed or "").lower(), (name_letters or "").lower()
        if not typed or typed == name_letters:
            return True
        word = SearchTab._ID_WORDS.get(name_letters)
        return bool(word) and word.startswith(typed)

    @staticmethod
    def _id_matches(query, name):
        """Group / Cell name matcher. Accepts '1', '01', 'g1', 'g01', 'group 1',
        'group1', 'Group 01', 'cell 1', 'c01' ... A full number matches that exact
        number only - '1' finds C01 but not C10 or C21. A half-typed '0' / 'g0' /
        'group 0' still finds everything on its way to G01, G02 ... A lone word
        ('group', 'gro', 'cell') matches every name of that kind. Anything else is
        a plain, case-insensitive 'contains' match."""
        q = (query or "").strip().lower()
        if not q:
            return True
        name = str(name or "").lower()
        pairs = re.findall(r"([a-z]*)(\d+)", name)
        m = re.fullmatch(SearchTab._ID_QUERY_RE, q)
        if m:
            letters, digits = m.group(1), m.group(2)
            if any(SearchTab._id_letters_ok(letters, lt) and int(dg) == int(digits)
                   for lt, dg in pairs):
                return True
            return digits.startswith("0") and any(
                SearchTab._id_letters_ok(letters, lt) and dg.startswith(digits)
                for lt, dg in pairs)
        if re.fullmatch(r"[a-z]+", q) and any(
                SearchTab._id_letters_ok(q, lt) for lt, _dg in pairs):
            word_only = any(SearchTab._ID_WORDS.get(lt, "").startswith(q) for lt, _dg in pairs)
            if word_only:
                return True
        return q in name

    @staticmethod
    def _id_spans(query, name):
        """Yellow range(s) inside a group/cell name (the whole 'C01' for a number)."""
        q = (query or "").strip().lower()
        name = str(name or "")
        if not q or not name:
            return []
        tokens = list(re.finditer(r"([a-zA-Z]*)(\d+)", name))
        m = re.fullmatch(SearchTab._ID_QUERY_RE, q)
        if m:
            letters, digits = m.group(1), m.group(2)
            exact = [mt.span() for mt in tokens
                     if SearchTab._id_letters_ok(letters, mt.group(1))
                     and int(mt.group(2)) == int(digits)]
            if exact:
                return exact
            if digits.startswith("0"):
                return [(mt.start(), mt.start(2) + len(digits)) for mt in tokens
                        if SearchTab._id_letters_ok(letters, mt.group(1))
                        and mt.group(2).startswith(digits)]
            return []
        if re.fullmatch(r"[a-z]+", q):
            spans = [(mt.start(), mt.end(1)) for mt in tokens
                     if mt.group(1) and SearchTab._ID_WORDS.get(mt.group(1).lower(), "").startswith(q)]
            if spans:
                return spans
        return [mt.span() for mt in re.finditer(re.escape(q), name, re.IGNORECASE)]

    def _file_spans(self, criteria, text):
        """Yellow ranges for a dataset/file name from the Dimension / Capacity /
        Cycles / Date filters."""
        return self._filter_spans(criteria, text)

    def _cell_matches(self, criteria, cell_meta, db_name=None, cell_name=None, group_meta=None) -> bool:
        if criteria["cycles"] is not None and cell_meta:
            if not self._number_matches(criteria["cycles"], cell_meta.get("cycles")):
                return False
        if (criteria["day"] or criteria["month"] or criteria["year"]) and cell_meta:
            bought = cell_meta.get("bought_date", "")
            try:
                y, m, d = bought.split("-")
            except Exception:
                return False
            if criteria["year"] is not None and criteria["year"] != y:
                return False
            if criteria["month"] is not None and criteria["month"] != m:
                return False
            if criteria["day"] is not None and criteria["day"] != d:
                return False
        return True

    def _tables_for_cell(self, db_name, group_num, cell_num):
        pattern = re.compile(
            rf"^G0*{int(group_num)}_C0*{int(cell_num)}_", re.IGNORECASE)
        try:
            with self.engine_root.connect() as c:
                result = c.execute(text(f"SHOW TABLES FROM `{db_name}`"))
                return [row[0] for row in result
                        if pattern.match(row[0]) and "HEADER" not in row[0].upper()]
        except Exception:
            return []

    def _find_column(self, db_name, table, requested_param):
        """Return the actual column name matching requested_param (sanitized
        exact match first, else a case-insensitive substring match), or
        None if nothing matches."""
        target = sanitize_name(requested_param)
        try:
            with self.engine_root.connect() as c:
                result = c.execute(text(
                    "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                    "WHERE TABLE_SCHEMA = :db AND TABLE_NAME = :tbl"),
                    {"db": db_name, "tbl": table})
                columns = [row[0] for row in result]
        except Exception:
            return None
        if target in columns:
            return target
        for col in columns:
            if target in col or col in target:
                return col
        return None

    def _fetch_full_column(self, db_name, table, column):
        """Fetch every value of a single column, uncapped - used for exports,
        where the file should contain the whole dataset rather than the
        50-row on-screen preview."""
        try:
            with self.engine_root.connect() as c:
                rows = c.execute(text(f"SELECT `{column}` FROM `{db_name}`.`{table}`")).fetchall()
            return pd.DataFrame(rows, columns=[column])
        except Exception:
            return None

    def _fetch_column_preview(self, db_name, table, column, max_rows=100, lo=None, hi=None):
        """Preview a dataset with ALL its columns and report the EXACT min/max of
        the requested column plus how many values fall inside the optional
        [lo, hi] limit. When a limit is active, the rows inside the limit come
        first (they are highlighted), followed by the other rows - nothing is
        hidden. Returns (preview_df, total_rows, stats)."""
        stats = {"numeric": False, "min": None, "max": None, "n_in_range": None}
        try:
            with self.engine_root.connect() as c:
                total = c.execute(text(f"SELECT COUNT(*) FROM `{db_name}`.`{table}`")).scalar()
                try:
                    mn, mx = c.execute(text(
                        f"SELECT MIN(`{column}`), MAX(`{column}`) FROM `{db_name}`.`{table}`")).fetchone()
                    stats["min"], stats["max"] = float(mn), float(mx)
                    stats["numeric"] = True
                except (TypeError, ValueError):
                    pass

                conds, cparams = [], {}
                if stats["numeric"] and (lo is not None or hi is not None):
                    if lo is not None:
                        conds.append(f"`{column}` >= :lo")
                        cparams["lo"] = lo
                    if hi is not None:
                        conds.append(f"`{column}` <= :hi")
                        cparams["hi"] = hi
                    where = " WHERE " + " AND ".join(conds)
                    stats["n_in_range"] = c.execute(text(
                        f"SELECT COUNT(*) FROM `{db_name}`.`{table}`{where}"), cparams).scalar()
                    hit = pd.read_sql(text(
                        f"SELECT * FROM `{db_name}`.`{table}`{where} LIMIT :lim"),
                        c, params={**cparams, "lim": max_rows})
                    other = pd.read_sql(text(
                        f"SELECT * FROM `{db_name}`.`{table}` WHERE NOT ({' AND '.join(conds)}) "
                        f"OR `{column}` IS NULL LIMIT :lim"),
                        c, params={**cparams, "lim": max_rows})
                    df = pd.concat([hit, other], ignore_index=True)
                else:
                    df = pd.read_sql(text(f"SELECT * FROM `{db_name}`.`{table}` LIMIT :lim"),
                                     c, params={"lim": max_rows})
            return df, total, stats
        except Exception:
            return None, 0, stats

    @staticmethod
    def _range_mask(df, cols, lo, hi):
        """Boolean DataFrame (same rows as df, one column per name in `cols`)
        that is True where the number lies inside [lo, hi]."""
        out = {}
        for c in cols:
            num = pd.to_numeric(df[c], errors="coerce")
            ok = num.notna()
            if lo is not None:
                ok &= num >= lo
            if hi is not None:
                ok &= num <= hi
            out[c] = ok
        return pd.DataFrame(out, index=df.index)

    @staticmethod
    def _numeric_columns(df):
        return [c for c in df.columns
                if pd.to_numeric(df[c], errors="coerce").notna().sum() > 0]

    def _fetch_range_preview(self, db_name, table, lo, hi, max_rows=100):
        """No Requested Parameter: apply Min/Max to EVERY numeric column.
        Rows containing a value inside the range come first."""
        stats = {"numeric": False, "min": None, "max": None, "n_in_range": None}
        try:
            with self.engine_root.connect() as c:
                full = pd.read_sql(text(f"SELECT * FROM `{db_name}`.`{table}`"), c)
        except Exception:
            return None, 0, stats
        cols = self._numeric_columns(full)
        if not cols:
            return full.head(max_rows), len(full), stats
        mask = self._range_mask(full, cols, lo, hi)
        rows_any = mask.any(axis=1)
        stats["n_in_range"] = int(rows_any.sum())
        stats["cells_in_range"] = int(mask.values.sum())
        preview = pd.concat([full[rows_any].head(max_rows),
                             full[~rows_any].head(max_rows)], ignore_index=True)
        return preview, len(full), stats

    def _export_frame(self, m, limits, mode):
        """Data for one exported card -> (df, mask). `mask` marks the cells
        inside the range (None when no limit). With mode 'only', rows with
        no value inside the range are dropped."""
        col = m.get("column")
        if col and mode == "only":
            df = self._fetch_full_column(m["db"], m["table"], col)
            if df is None or df.empty:
                df = self._preview_column_only(m)
            cols = [col]
        else:
            try:
                with self.engine_root.connect() as c:
                    df = pd.read_sql(text(f"SELECT * FROM `{m['db']}`.`{m['table']}`"), c)
            except Exception:
                df = None
            if col:
                cols = [col]
            else:
                cols = self._numeric_columns(df) if df is not None and not df.empty else []
        if df is None or df.empty:
            return None, None
        df = df.reset_index(drop=True)
        if not limits and col and mode != "only" and col in df.columns:
            return df, pd.DataFrame({col: df[col].notna()}, index=df.index)
        if not limits or not cols:
            return df, None
        mask = self._range_mask(df, [c for c in cols if c in df.columns], limits[0], limits[1])
        if mode == "only":
            keep = mask.any(axis=1)
            df, mask = df[keep].reset_index(drop=True), mask[keep].reset_index(drop=True)
        return df, mask

    def _fetch_full_table_preview(self, db_name, table, max_rows=100):
        """Load every column of a dataset (capped at max_rows), for the
        inline 'View Data' explorer on each result card."""
        try:
            with self.engine_root.connect() as c:
                total = c.execute(text(f"SELECT COUNT(*) FROM `{db_name}`.`{table}`")).scalar()
                df = pd.read_sql(text(f"SELECT * FROM `{db_name}`.`{table}` LIMIT :lim"),
                                  c, params={"lim": max_rows})
            return df, total
        except Exception:
            return None, 0

    def _schedule_auto_search(self, *_args):
        """Debounced live search - fires ~500ms after the user stops
        typing/selecting, so every keystroke doesn't trigger a full scan."""
        if getattr(self, "_search_after_id", None):
            try:
                self.after_cancel(self._search_after_id)
            except Exception:
                pass
        self._search_after_id = self.after(500, self.run_search)

    def run_search(self):
        criteria = self._collect_criteria()
        details = ", ".join(f"{k}={v}" for k, v in criteria.items() if v) or "no criteria (all groups/cells)"
        ActionHistory.record("Search", "Ran parameter search", details)
        if not self.engine_root:
            self.search_summary_label.config(
                text="🔌 Connect to the database to search.")
            self.search_summary_sub.config(text="")
            return
        self.search_progress.pack(fill="x", padx=10, pady=(0, 10))
        self.search_progress.start(10)
        self.search_summary_label.config(text="⏳ Searching every database on the server\u2026")
        self.search_summary_sub.config(text="")
        for child in self.results_frame.winfo_children():
            child.destroy()

        thread = threading.Thread(target=self._run_search_thread, args=(criteria,), daemon=True)
        thread.start()

    def _run_search_thread(self, criteria):
        matches = []
        try:
            groups = list_groups_from_db(self.engine_root)
        except Exception as exc:
            _msg = str(exc)
            self.after(0, lambda: self._search_failed(_msg))
            return

        for db_name in groups:
            if criteria.get("group") and not self._id_matches(criteria["group"], db_name):
                continue
            group_meta = load_group_meta(db_name)
            if not self._group_matches(criteria, group_meta):
                continue
            group_num_match = re.fullmatch(r"G(\d+)", db_name, re.IGNORECASE)
            if not group_num_match:
                continue
            group_num = int(group_num_match.group(1))

            for cell in list_cells(db_name):
                if criteria.get("cell") and not self._id_matches(criteria["cell"], cell):
                    continue
                cell_meta = load_cell_meta(db_name, cell)
                if not self._cell_matches(criteria, cell_meta, db_name=db_name, cell_name=cell,
                                           group_meta=group_meta):
                    continue
                cell_num = parse_cell_number(cell)
                if cell_num is None:
                    continue

                tables = self._tables_for_cell(db_name, group_num, cell_num)

                if not tables:
                    matches.append({"db": db_name, "cell": cell, "table": None,
                                     "status": "no_data"})
                    continue

                residual = self._residual_naming_criteria(criteria, group_meta, cell_meta)
                tables = [t for t in tables if naming_convention_table_matches(t, residual)]
                if not tables:
                    continue

                for table in tables:
                    if not criteria["params"]:
                        if criteria.get("limit_min") is not None or criteria.get("limit_max") is not None:
                            df, total, stats = self._fetch_range_preview(
                                db_name, table, criteria.get("limit_min"), criteria.get("limit_max"))
                            status = "found" if stats.get("n_in_range") else "out_of_range"
                            if stats.get("n_in_range") is None:
                                status = "matched_no_param"
                            matches.append({"db": db_name, "cell": cell, "table": table,
                                             "status": status, "column": None, "param": "",
                                             "preview": df, "total_rows": total, "stats": stats})
                        else:
                            matches.append({"db": db_name, "cell": cell, "table": table,
                                             "status": "matched_no_param"})
                        continue
                    for param in criteria["params"]:
                        col = self._find_column(db_name, table, param)
                        if col:
                            df, total, stats = self._fetch_column_preview(
                                db_name, table, col,
                                lo=criteria.get("limit_min"), hi=criteria.get("limit_max"))
                            limited = criteria.get("limit_min") is not None or criteria.get("limit_max") is not None
                            status = "found"
                            if limited and stats["numeric"] and not stats["n_in_range"]:
                                status = "out_of_range"
                            matches.append({"db": db_name, "cell": cell, "table": table,
                                             "status": status, "column": col, "param": param,
                                             "preview": df, "total_rows": total, "stats": stats})
                        else:
                            matches.append({"db": db_name, "cell": cell, "table": table,
                                             "status": "not_found", "param": param})

        self.after(0, lambda: self._display_results(matches, criteria))

    def _search_failed(self, msg):
        self.search_progress.stop()
        self.search_progress.pack_forget()
        self.search_summary_label.config(text="⚠ Search failed.")
        self.search_summary_sub.config(text="")
        messagebox.showerror("Search failed", msg)

    _STATUS_STYLE = {
        "found":           ("✅", "Parameter found", ACCENT),
        "not_found":       ("⚠️", "Parameter not available", "#e0a83a"),
        "matched_no_param": ("✔", "Match", TEXT_MUTED),
        "no_data":         ("📭", "No data imported yet", TEXT_MUTED),
        "out_of_range":    ("↕️", "No values inside your limit", "#e0a83a"),
    }

    _STATUS_ORDER = {"found": 0, "out_of_range": 1, "not_found": 2, "matched_no_param": 3, "no_data": 4}

    def _update_range_label(self, matches, criteria):
        """Show the EXACT min/max of the requested parameter over all datasets found."""
        if not criteria.get("param"):
            return
        multi = len(criteria.get("params", [])) > 1
        stats = [m["stats"] for m in matches
                 if m.get("stats") and m["stats"]["numeric"] and m["stats"]["min"] is not None]
        if not stats:
            self._param_range = None
            any_found = any(m["status"] in ("found", "out_of_range") for m in matches)
            self.limit_range_label.config(
                text=("This parameter is not numeric \u2014 limits do not apply." if any_found
                      else f"'{criteria['param']}' was not found in any matching dataset."),
                foreground="#e0a83a")
            return
        lo = min(st["min"] for st in stats)
        hi = max(st["max"] for st in stats)
        self._param_range = (lo, hi, len(stats))
        if multi:
            per = []
            for prm in criteria["params"]:
                ps = [m["stats"] for m in matches if m.get("param") == prm and m.get("stats")
                      and m["stats"]["numeric"] and m["stats"]["min"] is not None]
                if ps:
                    per.append(f"{prm}: {self._fmt_num(min(x['min'] for x in ps))}  \u2192  "
                               f"{self._fmt_num(max(x['max'] for x in ps))}")
                else:
                    per.append(f"{prm}: not found / not numeric")
            text_ = "Exact range per parameter:\n" + "\n".join(per)
        else:
            text_ = (f"Exact range: {self._fmt_num(lo)}  \u2192  {self._fmt_num(hi)}"
                     f"   ({len(stats)} dataset{'s' if len(stats) != 1 else ''})")
        err = self._parse_limits()[2]
        color = ACCENT
        if err:
            text_ += f"\n\u26A0 {err} \u2014 limit ignored"
            color = DANGER
        self.limit_range_label.config(text=text_, foreground=color)

    def _make_highlight_text(self, parent, parts, sep, span_fn, font, fixed=False):
        """Read-only text line; characters matched by Quick Search get a yellow background."""
        full = sep.join(parts)
        t = tk.Text(parent, height=1, width=10, wrap="char", bg=PANEL_ALT, fg=TEXT, font=font,
                    bd=0, highlightthickness=0, relief="flat", cursor="arrow",
                    padx=0, pady=0, takefocus=0)
        t.tag_configure("hl", background="#fde047", foreground="#111827")
        t.insert("1.0", full)
        offset = 0
        for part in parts:
            for a, b in span_fn(part):
                t.tag_add("hl", f"1.0+{offset + a}c", f"1.0+{offset + b}c")
            offset += len(part) + len(sep)
        t.config(state="disabled")
        if fixed:
            t.config(width=len(full) + 1)
            return t

        def fit(_e=None):
            try:
                n = t.count("1.0", "end-1c", "displaylines")
                n = int(n[0]) if n else 1
                if n != int(t.cget("height")):
                    t.config(height=max(1, n))
            except Exception:
                pass
        t.bind("<Configure>", fit)
        return t

    def _display_results(self, matches, criteria):
        self.search_progress.stop()
        self.search_progress.pack_forget()
        self._update_range_label(matches, criteria)

        for child in self.results_frame.winfo_children():
            child.destroy()

        if not matches:
            self._last_matches, self._last_criteria = [], criteria
            self.export_pdf_btn.config(state="disabled")
            self.export_xlsx_btn.config(state="disabled")
            self.search_summary_label.config(text="😕 No matching datasets found.")
            self.search_summary_sub.config(text="Try loosening a filter or check the spelling.")
            empty = tk.Frame(self.results_frame, bg=PANEL)
            empty.pack(fill="x", padx=4, pady=20)
            ttk.Label(empty, text="No groups/cells matched the given criteria.",
                      style="Panel.TLabel").pack(pady=20)
            return

        matches = sorted(matches, key=lambda m: self._STATUS_ORDER.get(m["status"], 9))
        self._last_matches, self._last_criteria = matches, criteria
        self.export_pdf_btn.config(state="normal")
        self.export_xlsx_btn.config(state="normal")

        n_datasets = len({(m["db"], m["table"]) for m in matches if m["table"]})
        n_cells = len({(m["db"], m["cell"]) for m in matches})
        n_found = sum(1 for m in matches if m["status"] == "found")
        n_not_found = sum(1 for m in matches if m["status"] == "not_found")
        n_out = sum(1 for m in matches if m["status"] == "out_of_range")

        self.search_summary_label.config(
            text=f"✅ {n_cells} matching cell(s), {n_datasets} dataset(s) across the server")
        if criteria["param"]:
            self.search_summary_sub.config(
                text=f"'{criteria['param']}' \u2192 found in {n_found}, "
                     f"not available in {n_not_found}"
                     + (f", outside your limit in {n_out}" if n_out else "")
                     + (f"  ({len(criteria['params'])} parameters, one card each)"
                        if len(criteria["params"]) > 1 else ""))
        else:
            self.search_summary_sub.config(
                text="Tip: click 'View Data' on any result to explore it, "
                     "or enter a Requested Parameter to check for a specific column.")

        for m in matches:
            icon, status_text, color = self._STATUS_STYLE.get(m["status"], ("•", m["status"], TEXT_MUTED))

            outer = tk.Frame(self.results_frame, bg=PANEL_ALT, highlightbackground=color,
                              highlightthickness=1, bd=0)
            outer.pack(fill="x", padx=4, pady=6)

            head = tk.Frame(outer, bg=PANEL_ALT)
            head.pack(fill="x", padx=12, pady=(10, 4))

            span_fn = lambda t, c=criteria: self._file_spans(c, t)
            chip = tk.Label(head, text=f" {icon} {status_text} ", bg=color,
                             fg=ACCENT_TEXT if color == ACCENT else BG, font=FONT_SMALL)
            chip.pack(side="right", padx=(8, 0))
            tk.Label(head, text="Group", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left")
            self._make_highlight_text(head, [m['db']], "",
                                      lambda t, c=criteria: self._id_spans(c.get("group"), t),
                                      FONT_BOLD, fixed=True).pack(side="left", padx=(6, 22))
            tk.Label(head, text="Cell", bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left")
            self._make_highlight_text(head, [m['cell']], "",
                                      lambda t, c=criteria: self._id_spans(c.get("cell"), t),
                                      FONT_BOLD, fixed=True).pack(side="left", padx=(6, 0))

            gm = load_group_meta(m['db']) or {}
            typed = []
            if criteria.get("chemistry"):
                typed.append(("Chemistry", gm.get("chemistry") or criteria["chemistry"], criteria["chemistry"]))
            if criteria.get("format"):
                typed.append(("Format", gm.get("format") or criteria["format"], criteria["format"]))
            if typed:
                mrow = tk.Frame(outer, bg=PANEL_ALT)
                mrow.pack(fill="x", padx=12, pady=(0, 4))
                for label, value, want in typed:
                    tk.Label(mrow, text=f"{label}:", bg=PANEL_ALT, fg=TEXT_MUTED,
                             font=FONT_SMALL).pack(side="left")
                    lab = tk.Label(mrow, text=f" {value} ", bg="#fde047", fg="#111827", font=FONT_SMALL)
                    lab.pack(side="left", padx=(4, 14))

            if m['table']:
                drow = tk.Frame(outer, bg=PANEL_ALT)
                drow.pack(fill="x", padx=12, pady=(0, 4))
                tk.Label(drow, text="Dataset:", bg=PANEL_ALT, fg=TEXT_MUTED,
                         font=FONT_SMALL).pack(side="left")
                self._make_highlight_text(drow, [m['table']], "", span_fn, FONT_SMALL).pack(
                    side="left", fill="x", expand=True, padx=(6, 0))

            has_name_filter = bool(criteria.get("dimension") or criteria.get("capacity")
                                   or criteria.get("cycles") or criteria.get("day")
                                   or criteria.get("month") or criteria.get("year"))
            if has_name_filter:
                try:
                    files = sorted(os.listdir(cell_dir(m['db'], m['cell'])))
                except Exception:
                    files = []
                hit_files = [f for f in files if self._filter_spans(criteria, f)]
                if hit_files:
                    frow = tk.Frame(outer, bg=PANEL_ALT)
                    frow.pack(fill="x", padx=12, pady=(0, 4))
                    files_holder = tk.Frame(outer, bg=PANEL_ALT)
                    files_holder.pack(fill="x", padx=12)
                    n_files = len(hit_files)
                    label_closed = f"\U0001F4C4 {n_files} matching file{'s' if n_files != 1 else ''}  \u25B8 Show"
                    label_open = f"\U0001F4C4 {n_files} matching file{'s' if n_files != 1 else ''}  \u25BE Hide"
                    fbtn = ttk.Button(frow, text=label_closed, style="Ghost.TButton")
                    fbtn.pack(anchor="w")

                    def _toggle_files(holder=files_holder, btn=fbtn, names=hit_files,
                                      closed=label_closed, opened=label_open, fn=span_fn):
                        if holder.winfo_children():
                            for c in holder.winfo_children():
                                c.destroy()
                            holder.config(height=1)
                            btn.config(text=closed)
                            return
                        for name in names:
                            self._make_highlight_text(holder, [name], "", fn, FONT_SMALL).pack(
                                fill="x", pady=1)
                        btn.config(text=opened)

                    fbtn.config(command=_toggle_files)

            body = tk.Frame(outer, bg=PANEL_ALT)
            body.pack(fill="x", padx=12, pady=(0, 10))

            if m["status"] == "no_data":
                ttk.Label(body, text="Matches the criteria, but no data has been imported "
                                      "into SQL for this cell yet.",
                          style="Muted.TLabel").pack(anchor="w")
                continue

            if m["status"] == "not_found":
                ttk.Label(body, text=f"'{m.get('param') or criteria['param']}' is not available in this dataset.",
                          style="Muted.TLabel").pack(anchor="w", pady=(0, 6))
            elif m["status"] in ("found", "out_of_range"):
                df = m.get("preview")
                total = m.get("total_rows", 0)
                st = m.get("stats") or {}
                if st.get("numeric") and m.get("column"):
                    ttk.Label(body, text=f"Exact range of '{m['column']}':  "
                                          f"{self._fmt_num(st['min'])}  \u2192  {self._fmt_num(st['max'])}",
                              style="Panel.TLabel", font=FONT_BOLD).pack(anchor="w", pady=(0, 2))
                if st.get("n_in_range") is not None:
                    ttk.Label(body, text=(f"{st['n_in_range']} of {total} row(s) have a value inside your limit"
                                          if not m.get("column") else
                                          f"{st['n_in_range']} of {total} value(s) inside your limit"),
                              style="Muted.TLabel").pack(anchor="w", pady=(0, 4))
                if m["status"] == "out_of_range":
                    ttk.Label(body, text="Nothing in this dataset falls between your Min and Max "
                                          "\u2014 showing all values below with none highlighted.",
                              style="Muted.TLabel").pack(anchor="w", pady=(0, 6))
                if df is not None and not df.empty:
                    _shown_note = ("rows inside your limit first, then the other rows"
                                   if st.get("n_in_range") is not None else f"showing first {len(df)} rows")
                    ttk.Label(body, text=f"All parameters \u2014 {total} row(s) total, {_shown_note}. "
                                          + (f"Blue column = '{m['column']}' (requested)" if m.get("column")
                                             else "Limits are applied to every number column")
                                          + ("  \u2022  Yellow = inside your limit"
                                             if st.get("n_in_range") is not None else ""),
                              style="Panel.TLabel", wraplength=560, justify="left").pack(anchor="w", pady=(0, 4))
                    tree_frame = tk.Frame(body, bg=PANEL, height=220)
                    tree_frame.pack(fill="x")
                    tree_frame.pack_propagate(False)
                    hl_lo, hl_hi, hl_err = self._parse_limits()
                    _populate_highlight_table(
                        tree_frame, df, m.get("column"),
                        None if hl_err else hl_lo, None if hl_err else hl_hi)
                else:
                    ttk.Label(body, text=f"Column '{m.get('column') or 'data'}' exists but could not be read.",
                              style="Muted.TLabel").pack(anchor="w", pady=(0, 6))

            data_holder = tk.Frame(body, bg=PANEL_ALT)
            data_holder.pack(fill="x")

            view_btn = ttk.Button(body, text="👁 View Data", style="Ghost.TButton")
            view_btn.pack(anchor="w", pady=(6, 0))

            def _toggle(db_name=m["db"], table=m["table"], holder=data_holder, btn=view_btn):
                if holder.winfo_children():
                    for c in holder.winfo_children():
                        c.destroy()
                    holder.config(height=1)
                    btn.config(text="👁 View Data")
                    return
                df, total = self._fetch_full_table_preview(db_name, table)
                if df is None or df.empty:
                    ttk.Label(holder, text="Could not load data for this dataset.",
                              style="Muted.TLabel").pack(anchor="w", pady=(6, 0))
                else:
                    ttk.Label(holder, text=f"All columns \u2014 {total} row(s) total, "
                                            f"showing first {len(df)}:",
                              style="Panel.TLabel").pack(anchor="w", pady=(8, 4))
                    tree_frame = tk.Frame(holder, bg=PANEL, height=220)
                    tree_frame.pack(fill="x")
                    tree_frame.pack_propagate(False)
                    _populate_treeview_from_df(tree_frame, df, max_rows=100)
                btn.config(text="🔼 Hide Data")

            view_btn.config(command=_toggle)


class HistoryTab(tk.Frame):
    """Shows a live, chronological log of everything done across every tab:
    creating/deleting groups & cells, removing files, importing files,
    running searches, and generating visualizations. Subscribes to the
    process-wide ActionHistory singleton so entries appear immediately,
    even if they were logged while this tab wasn't visible."""

    def __init__(self, parent):
        super().__init__(parent, bg=BG)

        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(header, text="\U0001F4DC History", bg=BG, fg=TEXT,
                 font=FONT_TITLE).pack(side="left")
        tk.Label(header, text="A simple record of what you have done, newest first",
                 bg=BG, fg=TEXT_MUTED, font=FONT_SMALL).pack(side="left", padx=(16, 0))
        self.count_chip = tk.Label(header, text="", bg=ACCENT, fg=ACCENT_TEXT, font=FONT_SMALL,
                                   padx=10, pady=2)
        self.count_chip.pack(side="left", padx=(14, 0))

        clear_btn = ttk.Button(header, text="\U0001F5D1 Clear log", command=self._clear_log,
                                style="Ghost.TButton")
        clear_btn.pack(side="right")
        ToolTip(clear_btn, "Clear the history list shown here (does not undo any actions)")

        export_btn = ttk.Button(header, text="\U0001F4BE Export to file", command=self._export_log,
                                 style="Ghost.TButton")
        export_btn.pack(side="right", padx=(0, 8))
        ToolTip(export_btn, "Save the full history log as a PDF table")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        cols = ("date", "time", "tab", "action", "details")
        self.tree = ttk.Treeview(body, columns=cols, show="headings", style="History.Treeview")
        self.tree.heading("date", text="\U0001F4C5  Date", anchor="w")
        self.tree.heading("time", text="\U0001F552  Time", anchor="w")
        self.tree.heading("tab", text="\U0001F4C2  Section", anchor="w")
        self.tree.heading("action", text="\u26A1  What you did", anchor="w")
        self.tree.heading("details", text="\U0001F4DD  Details", anchor="w")
        self.tree.column("date", width=150, anchor="w", stretch=False)
        self.tree.column("time", width=120, anchor="w", stretch=False)
        self.tree.column("tab", width=170, anchor="w", stretch=False)
        self.tree.column("action", width=190, anchor="w", stretch=False)
        self.tree.column("details", width=520, anchor="w", stretch=True)
        self.tree.tag_configure("odd", background=PANEL)

        vsb = ttk.Scrollbar(body, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(body, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=1)

        self.empty_label = ttk.Label(body, text="Nothing recorded yet \u2014 actions you take in "
                                                  "other tabs (creating/deleting groups & cells, "
                                                  "importing files, searching, generating graphs) "
                                                  "will show up here.",
                                      style="Muted.TLabel", wraplength=600, justify="left")

        self._load_existing()
        ActionHistory.subscribe(self._on_new_entry)
        self.bind("<Destroy>", lambda e: ActionHistory.unsubscribe(self._on_new_entry))

    def _load_existing(self):
        for entry in reversed(ActionHistory.all()):
            self._insert_row(entry)
        self._restripe()
        self._update_empty_state()

    def _insert_row(self, entry):
        self.tree.insert("", "end", values=history_display(entry))

    def _restripe(self):
        for i, iid in enumerate(self.tree.get_children()):
            self.tree.item(iid, tags=(("odd",) if i % 2 else ()))

    def _on_new_entry(self, entry):
        def _add():
            self.tree.insert("", 0, values=history_display(entry))
            self._restripe()
            self.tree.yview_moveto(0.0)
            self._update_empty_state()
        try:
            self.after(0, _add)
        except Exception:
            pass

    def _update_empty_state(self):
        n = len(self.tree.get_children())
        self.count_chip.config(text=f"{n} entr{'y' if n == 1 else 'ies'}")
        if n:
            self.empty_label.grid_forget()
        else:
            self.empty_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def _clear_log(self):
        confirmed = messagebox.askyesno(
            "Clear history",
            "Clear the history list shown here? This only clears the display "
            "for this session \u2014 it does not undo anything you've done.")
        if not confirmed:
            return
        ActionHistory.clear()
        for row in self.tree.get_children():
            self.tree.delete(row)
        self._update_empty_state()

    def _export_log(self):
        entries = ActionHistory.all()
        if not entries:
            messagebox.showinfo("Nothing to export", "The history log is empty.")
            return
        path = filedialog.asksaveasfilename(
            title="Export history log", defaultextension=".pdf",
            initialfile=f"Data_Tools_History_{datetime.datetime.now():%Y-%m-%d_%H%M}.pdf",
            filetypes=[("PDF document", "*.pdf")])
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        try:
            export_history_pdf(entries, path)
            messagebox.showinfo("Exported", f"History log saved as a PDF table:\n{path}")
        except Exception as exc:
            messagebox.showerror("Error", f"Could not export history:\n{exc}")


def history_friendly(entry):
    """Turn a raw log entry into plain English:
    (date '23 July 2023', time '14:05', section, what you did, details sentence)."""
    raw_time = str(entry.get("time", ""))
    try:
        dt = datetime.datetime.strptime(raw_time, "%Y-%m-%d %H:%M:%S")
        date_s, time_s = f"{dt.day} {dt:%B %Y}", f"{dt:%H:%M}"
    except Exception:
        date_s, time_s = raw_time, ""
    section = str(entry.get("tab", "")).replace("DTA \u2192 SQL", "DTA Import")
    action, details = str(entry.get("action", "")), str(entry.get("details", ""))

    def place(text_):
        m = re.match(r"\s*(G\d+)\s*/\s*(C\d+)", text_, re.IGNORECASE)
        if m:
            return f"Group {int(m.group(1)[1:])}, Cell {int(m.group(2)[1:])}"
        m = re.match(r"\s*(G\d+)", text_, re.IGNORECASE)
        return f"Group {int(m.group(1)[1:])}" if m else text_.strip()

    def tables(text_):
        m = re.search(r"\((\d+) table\(s\)( dropped)?\)", text_)
        return int(m.group(1)) if m else None

    def plural(n, word):
        return f"{n} {word}{'' if n == 1 else 's'}"

    if action in ("Created/opened group", "Opened group"):
        return date_s, time_s, section, "Opened a group", f"Opened {place(details)}."
    if action == "Created/opened cell" or action == "Opened cell":
        return date_s, time_s, section, "Opened a cell", f"Opened {place(details)}."
    if action == "Deleted group":
        return date_s, time_s, section, "Deleted a group", f"Deleted {place(details)} and everything inside it."
    if action == "Deleted cell":
        return date_s, time_s, section, "Deleted a cell", f"Deleted {place(details)} and its data."
    if action == "Imported file":
        rest = details.split(":", 1)[1] if ":" in details else details
        fname = parse_data_filename(re.sub(r"\s*\(\d+ table.*$", "", rest).strip())["name"]
        n = tables(rest)
        extra = f" ({plural(n, 'table')} saved)" if n is not None else ""
        return date_s, time_s, section, "Added a file", f"Added \u201c{fname}\u201d to {place(details)}{extra}."
    if action == "Removed file(s)":
        rest = details.split(":", 1)[1] if ":" in details else details
        names = [parse_data_filename(n.strip())["name"]
                 for n in re.sub(r"\s*\(\d+ table.*$", "", rest).split(",") if n.strip()]
        shown = ", ".join(f"\u201c{n}\u201d" for n in names[:3]) + (" and more" if len(names) > 3 else "")
        return date_s, time_s, section, "Removed files", f"Removed {shown} from {place(details)}."
    if action == "Ran parameter search":
        txt = re.sub(r"params=\[[^\]]*\],?\s*", "", details)
        labels = {"param": "Parameter", "group": "Group", "cell": "Cell", "chemistry": "Chemistry",
                  "format": "Format", "dimension": "Dimension", "capacity": "Capacity",
                  "cycles": "Cycles", "day": "Day", "month": "Month", "year": "Year",
                  "limit_min": "Min value", "limit_max": "Max value"}
        bits = []
        for part in txt.split(", "):
            k, _, v = part.partition("=")
            if k.strip() in labels and v.strip():
                bits.append(f"{labels[k.strip()]} {v.strip()}")
        what = "Searched for " + ", ".join(bits) + "." if bits else "Searched all data."
        return date_s, time_s, section, "Searched", what
    return date_s, time_s, section, action, details


_HISTORY_SECTION_ICONS = {
    "Import to SQL": "\U0001F7E6",
    "Excel to SQL": "\U0001F7E6",
    "DTA Import": "\U0001F7EA",
    "Data Processing": "\U0001F7E7",
    "Visualization": "\U0001F7E9",
    "Search": "\U0001F7E5",
}

_HISTORY_ACTION_ICONS = {
    "Opened a group": "\U0001F4C1",
    "Opened a cell": "\U0001F50B",
    "Deleted a group": "\U0001F5D1",
    "Deleted a cell": "\U0001F5D1",
    "Added a file": "\U0001F4E5",
    "Removed files": "\U0001F4E4",
    "Searched": "\U0001F50D",
}


def history_display(entry):
    """history_friendly() values dressed up with a colour marker for the
    section and an icon for the action, for the History tab list."""
    date_s, time_s, section, action, details = history_friendly(entry)
    sec_icon = _HISTORY_SECTION_ICONS.get(section, "\u2B1C")
    act_icon = _HISTORY_ACTION_ICONS.get(action, "\u2022")
    return (f"  {date_s}", time_s, f"{sec_icon}  {section}", f"{act_icon}  {action}", f"  {details}")


def export_history_pdf(entries, path):
    """Write the history log to `path` as a paginated PDF with a table
    (No. | Date & time | Tab | Action | Details). Uses matplotlib only, so no
    extra package is needed. The header row repeats on every page."""
    import textwrap
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure

    PW, PH = 842.0, 595.0
    M = 30.0
    FS = 8.0
    LINE = 11.5
    PAD = 4.0
    CHAR = FS * 0.60
    col_w = [30.0, 84.0, 38.0, 90.0, 110.0]
    col_w.append(PW - 2 * M - sum(col_w))
    heads = ["No.", "Date", "Time", "Section", "What you did", "Details"]
    x_edges = [M]
    for w in col_w:
        x_edges.append(x_edges[-1] + w)

    def wrap(text_value, width_pt):
        n = max(int((width_pt - 2 * PAD) / CHAR), 4)
        lines = []
        for para in str(text_value if text_value is not None else "").splitlines() or [""]:
            lines += textwrap.wrap(para, n, break_long_words=True,
                                   break_on_hyphens=False) or [""]
        return lines

    rows = []
    for i, e in enumerate(entries, 1):
        d_, t_, sec_, act_, det_ = history_friendly(e)
        cells = [str(i), d_, t_, sec_, act_, det_]
        wrapped = [wrap(c, w) for c, w in zip(cells, col_w)]
        rows.append((wrapped, max(len(c) for c in wrapped) * LINE + 2 * PAD))

    title_h = 46.0
    head_h = LINE + 2 * PAD
    footer_h = 22.0
    pages, cur, used = [], [], 0.0
    for r in rows:
        first = not pages
        avail = PH - 2 * M - head_h - footer_h - (title_h if first and not cur and not pages else 0)
        if cur and used + r[1] > avail:
            pages.append(cur)
            cur, used = [], 0.0
            avail = PH - 2 * M - head_h - footer_h
        cur.append(r)
        used += r[1]
    pages.append(cur)

    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    old_type = matplotlib.rcParams.get("pdf.fonttype")
    matplotlib.rcParams["pdf.fonttype"] = 42
    try:
        with PdfPages(path) as pdf:
            for pno, page_rows in enumerate(pages, 1):
                fig = Figure(figsize=(PW / 72, PH / 72), facecolor="white")
                ax = fig.add_axes([0, 0, 1, 1])
                ax.set_xlim(0, PW)
                ax.set_ylim(PH, 0)
                ax.set_facecolor("white")
                ax.axis("off")

                y = M
                if pno == 1:
                    ax.text(M, y + 14, "Data Tools Suite \u2013 History log", fontsize=15,
                            fontweight="bold", color="#0f1720", va="center")
                    ax.text(M, y + 34, f"Exported {stamp}  \u2022  {len(entries)} entries",
                            fontsize=8.5, color="#55606b", va="center")
                    y += title_h

                ax.add_patch(matplotlib.patches.Rectangle(
                    (M, y), PW - 2 * M, head_h, facecolor="#1e2b38", edgecolor="#1e2b38"))
                for j, h in enumerate(heads):
                    ax.text(x_edges[j] + PAD, y + head_h / 2, h, fontsize=FS + 0.5,
                            fontweight="bold", color="white", va="center")
                y += head_h

                for k, (wrapped, h) in enumerate(page_rows):
                    if k % 2 == 1:
                        ax.add_patch(matplotlib.patches.Rectangle(
                            (M, y), PW - 2 * M, h, facecolor="#f1f5f9", edgecolor="none"))
                    for j, lines in enumerate(wrapped):
                        for n, line in enumerate(lines):
                            ax.text(x_edges[j] + PAD, y + PAD + LINE * n + LINE / 2, line,
                                    fontsize=FS, color="#111827", va="center")
                    y += h
                    ax.plot([M, PW - M], [y, y], color="#cbd5e1", lw=0.5)
                top = y - sum(r[1] for r in page_rows) - head_h
                for xe in x_edges:
                    ax.plot([xe, xe], [top, y], color="#cbd5e1", lw=0.5)
                ax.plot([M, PW - M], [top, top], color="#1e2b38", lw=0.8)

                ax.text(PW - M, PH - M + 8, f"Page {pno} of {len(pages)}", fontsize=8,
                        color="#55606b", ha="right", va="center")
                pdf.savefig(fig, facecolor="white")
    finally:
        if old_type is not None:
            matplotlib.rcParams["pdf.fonttype"] = old_type


HELP_TABS = {
    "import": ("Excel to SQL", "\U0001F50B",
               "Load your cell-test Excel files into the database.",
               "Sends your Excel test files to the SQL database and files them under a "
               "Group and a Cell, so everything stays organised.",
               ["Enter your password and press Connect.",
                "Pick or create a Group, then a Cell.",
                "Choose your Excel file(s) and press the big import button."]),
    "dta": ("DTA \u2192 SQL", "\U0001F501",
            "Convert instrument .dta files and load them into the database.",
            "Reads .dta files from your instrument, converts them into tables and stores "
            "them in the SQL database.",
            ["Enter your password and press Connect.",
             "Pick the Group and Cell the data belongs to.",
             "Choose the .dta file(s) and start the import."]),
    "process": ("Data Processing", "\U0001F9EE",
                "Browse and read the data already stored.",
                "A viewer for stored data: open any Group and Cell, then look at "
                "everything or only the files you tick.",
                ["Pick a Group, then a Cell.",
                 "Choose 'complete' or 'selected files'.",
                 "Read the tables. Use Back / Forward to move around."]),
    "viz": ("Visualization", "\U0001F4CA",
            "Turn a dataset into a graph.",
            "Draws graphs (lines, scatter, bars, 3D...) from your data. Hover a point to "
            "read its values, zoom with the wheel, rotate with the Rotate buttons.",
            ["Pick Group, Cell, File and Sheet.",
             "Choose the X / Y (and optional Z) columns and a graph type.",
             "Press Generate. Save the picture from the toolbar."]),
    "search": ("Search", "\U0001F50D",
               "Find datasets without writing SQL.",
               "Finds datasets across all groups by Group, Cell, Chemistry, Format, "
               "Dimension, Capacity, Cycles, purchase date or column name. Results update "
               "as you type and matches are highlighted in yellow.",
               ["Type or select any filters (blank = ignore).",
                "Read the result cards; yellow shows what matched.",
                "Press View Data on a card to open the table."]),
    "history": ("History", "\U0001F4DC",
                "A saved log of everything you have done.",
                "Lists imports, deletions, searches and other actions with the time they "
                "happened. It is kept between sessions and can be exported as a PDF table.",
                ["Watch entries appear as you work in other tabs.",
                 "Export to file to keep a record.",
                 "Clear log erases the list only \u2013 it never undoes your work."]),
}
HELP_ORDER = ["import", "dta", "process", "viz", "search", "history"]


def _draw_help_diagram(canvas, current):
    """Workflow figure: files -> SQL database -> explore, with the current tab highlighted."""
    W = 720
    canvas.delete("all")
    canvas.create_text(10, 8, anchor="nw", fill=TEXT_MUTED, font=FONT_SMALL,
                       text="How the tabs fit together")

    def box(key, x0, y0, x1, y1, subtitle):
        num = HELP_ORDER.index(key) + 1
        title, icon = HELP_TABS[key][0], HELP_TABS[key][1]
        on = key == current
        canvas.create_rectangle(x0, y0, x1, y1, fill=ACCENT if on else PANEL_ALT,
                                outline=ACCENT if on else TEXT_MUTED, width=3 if on else 1)
        fg = ACCENT_TEXT if on else TEXT
        canvas.create_text((x0 + x1) / 2, y0 + 17, text=f"{num}  {title}", fill=fg,
                           font=FONT_BOLD)
        canvas.create_text((x0 + x1) / 2, y0 + 37, text=subtitle,
                           fill=ACCENT_TEXT if on else TEXT_MUTED, font=FONT_SMALL)
        if on:
            canvas.create_text(x1 - 6, y0 - 8, text="YOU ARE HERE", anchor="e",
                               fill=ACCENT, font=(FONT_SMALL[0], 8, "bold"))
        return (x0, y0, x1, y1)

    imp = box("import", 15, 34, 190, 84, "Excel files \u2192 database")
    dta = box("dta", 15, 108, 190, 158, ".dta files \u2192 database")
    cx0, cx1, cy0, cy1 = 275, 365, 62, 132
    canvas.create_rectangle(cx0, cy0 + 10, cx1, cy1, fill=PANEL_ALT, outline=TEXT_MUTED)
    canvas.create_oval(cx0, cy1 - 10, cx1, cy1 + 10, fill=PANEL_ALT, outline=TEXT_MUTED)
    canvas.create_oval(cx0, cy0, cx1, cy0 + 20, fill="#2a3b4d", outline=TEXT_MUTED)
    canvas.create_text((cx0 + cx1) / 2, (cy0 + cy1) / 2 + 6, text="SQL\ndatabase", fill=TEXT,
                       font=FONT_BOLD, justify="center")
    proc = box("process", 470, 12, 705, 62, "browse stored data")
    viz = box("viz", 470, 76, 705, 126, "draw graphs")
    srch = box("search", 470, 140, 705, 190, "find datasets")
    arrow = dict(fill=TEXT_MUTED, width=2, arrow="last", arrowshape=(10, 12, 4))
    canvas.create_line(190, 59, 275, 92, **arrow)
    canvas.create_line(190, 133, 275, 104, **arrow)
    canvas.create_line(365, 92, 470, 37, **arrow)
    canvas.create_line(365, 97, 470, 101, **arrow)
    canvas.create_line(365, 102, 470, 165, **arrow)
    hist_on = current == "history"
    canvas.create_rectangle(15, 208, 705, 246, fill=ACCENT if hist_on else PANEL_ALT,
                            outline=ACCENT if hist_on else TEXT_MUTED, width=3 if hist_on else 1)
    canvas.create_text(360, 227, fill=ACCENT_TEXT if hist_on else TEXT, font=FONT_BOLD,
                       text="6  History  \u2014  records every action from all the tabs above")
    if hist_on:
        canvas.create_text(705, 200, text="YOU ARE HERE", anchor="e", fill=ACCENT,
                           font=(FONT_SMALL[0], 8, "bold"))
    canvas.create_line(360, 190, 360, 208, fill=TEXT_MUTED, width=1, dash=(3, 3))


_help_window = None


def show_help_dialog(parent, current):
    """Open (or refresh) the help window for tab key `current`."""
    global _help_window
    if _help_window is not None and _widget_alive(_help_window):
        _help_window.destroy()
    title, icon, _purpose, summary, steps = HELP_TABS[current]

    win = tk.Toplevel(parent)
    _help_window = win
    win.title(f"Help \u2013 {title}")
    win.configure(bg=PANEL)
    win.transient(parent.winfo_toplevel())
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    w, h = 780, min(760, sh - 90)
    win.geometry(f"{w}x{h}+{(sw - w) // 2}+{max(10, (sh - h) // 2 - 20)}")
    win.minsize(600, 420)
    win.bind("<Escape>", lambda e: win.destroy())

    outer = tk.Frame(win, bg=PANEL)
    outer.pack(fill="both", expand=True)
    cv = tk.Canvas(outer, bg=PANEL, highlightthickness=0)
    sb = ttk.Scrollbar(outer, orient="vertical", command=cv.yview)
    body = tk.Frame(cv, bg=PANEL)
    body.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
    win_id = cv.create_window((0, 0), window=body, anchor="nw")
    cv.bind("<Configure>", lambda e: cv.itemconfig(win_id, width=e.width))
    cv.configure(yscrollcommand=sb.set)
    cv.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    register_wheel_canvas(cv)

    pad = dict(padx=24)
    tk.Label(body, text=f"{icon}  {title}", bg=PANEL, fg=TEXT, font=FONT_TITLE,
             anchor="w").pack(fill="x", pady=(20, 4), **pad)
    tk.Label(body, text="What this tab does", bg=PANEL, fg=ACCENT, font=FONT_BOLD,
             anchor="w").pack(fill="x", pady=(8, 2), **pad)
    tk.Label(body, text=summary, bg=PANEL, fg=TEXT, font=FONT, anchor="w", justify="left",
             wraplength=700).pack(fill="x", **pad)
    tk.Label(body, text="Quick steps", bg=PANEL, fg=ACCENT, font=FONT_BOLD,
             anchor="w").pack(fill="x", pady=(12, 2), **pad)
    for i, st in enumerate(steps, 1):
        row = tk.Frame(body, bg=PANEL)
        row.pack(fill="x", pady=1, **pad)
        tk.Label(row, text=str(i), bg=ACCENT, fg=ACCENT_TEXT, font=FONT_BOLD, width=2).pack(side="left")
        tk.Label(row, text=st, bg=PANEL, fg=TEXT, font=FONT, anchor="w", justify="left",
                 wraplength=650).pack(side="left", padx=(8, 0))

    ttk.Separator(body, orient="horizontal").pack(fill="x", pady=(16, 8), **pad)
    diagram = tk.Canvas(body, width=720, height=256, bg=PANEL, highlightthickness=0)
    diagram.pack(pady=(0, 4), **pad)
    _draw_help_diagram(diagram, current)

    tk.Label(body, text="Each tab in one line", bg=PANEL, fg=ACCENT, font=FONT_BOLD,
             anchor="w").pack(fill="x", pady=(12, 2), **pad)
    for i, key in enumerate(HELP_ORDER, 1):
        t, ic, purpose = HELP_TABS[key][0], HELP_TABS[key][1], HELP_TABS[key][2]
        on = key == current
        row = tk.Frame(body, bg=PANEL_ALT if on else PANEL)
        row.pack(fill="x", pady=1, **pad)
        tk.Label(row, text=f"{i}. {ic} {t}", bg=row["bg"], fg=ACCENT if on else TEXT,
                 font=FONT_BOLD, width=22, anchor="w").pack(side="left", padx=(6, 0))
        tk.Label(row, text=purpose, bg=row["bg"], fg=TEXT if on else TEXT_MUTED, font=FONT,
                 anchor="w", justify="left", wraplength=470).pack(side="left", padx=(4, 6))

    ttk.Button(body, text="Got it", style="Accent.TButton", command=win.destroy).pack(
        anchor="e", pady=(16, 20), **pad)
    win.focus_set()


FAQ_ITEMS = [
    ('Is History kept after I close the app?',
     'Yes. It is saved on disk and reloaded next time. Export to file saves it as a PDF table, '
     'and Clear log erases the list (it never undoes your work).'),

    ('What kinds of graphs can I make?',
     'The graph list depends on how many axes you pick in Step 4.\n\n'
     '1D graphs (X-Axis only):\n'
     '\u2022 Histogram\n\u2022 KDE Plot\n\u2022 Box Plot\n\u2022 Violin Plot\n\u2022 ECDF Plot\n'
     '\u2022 Density Plot\n\u2022 Area Plot\n\u2022 Bar Chart\n\n'
     '2D graphs (X and Y axes):\n'
     '\u2022 Scatter Plot\n\u2022 Line Plot\n\u2022 Regression Plot\n\u2022 Impedance Plot\n'
     '\u2022 Efficiency Plot\n\u2022 Temperature Analysis\n\u2022 2D Histogram\n\u2022 Heatmap\n'
     '\u2022 Box Plot\n\u2022 Bar Chart\n\n'
     '3D graphs (X, Y and Z axes):\n'
     '\u2022 3D Scatter Plot\n\u2022 3D Bubble Plot\n\u2022 3D Line Plot\n\u2022 3D Surface Plot\n'
     '\u2022 3D Wireframe Plot\n\u2022 3D Contour Plot\n\u2022 3D Trisurf Plot'),

    ('Can we delete a group or a cell?',
     'Yes, but you need your MySQL password. After you confirm the warning, the app asks you '
     'to type the password of the connection you are using. A wrong password cancels the '
     'deletion. The same applies when you remove a file from a cell.'),

    ('What exactly is removed when I delete a group?',
     'Everything in it: the database on the server, all its cell folders, the saved group '
     'details and every file inside. This cannot be undone.'),

    ('What is removed when I delete a cell?',
     "The cell's folder with all its files, and every table already imported from that cell in "
     "the group's database. The rest of the group is untouched. The MySQL password is required."),

    ('Which files can I import?',
     '\u2022 Excel files (.xlsx and .xls) through the Excel to SQL tab.\n'
     '\u2022 Instrument .DTA files through the DTA \u2192 SQL tab.\n\n'
     'Every file is imported into a Cell, so choose or create a Group and a Cell first.'),

    ('Can I export my generated graphs and which format?',
     'Yes. Use the Save button (floppy-disk icon) in the toolbar under the graph. You can save '
     'the graph as:\n'
     '\u2022 PNG (.png)\n\u2022 JPEG (.jpg / .jpeg)\n\u2022 PDF (.pdf)\n\n'
     'If you type a name without an extension, PNG is used.'),

    ('What is a Group or a Cell?',
     'A Group is one project or test series. It is stored as one database on the MySQL server '
     'and is named G01, G02, G03 and so on. Its Chemistry, Format, Dimension and Nominal '
     'Capacity are set once and apply to every cell inside it.\n\n'
     'A Cell is one physical battery cell inside a group. It is named C01, C02, C03 and so on, '
     'and has its own Bought date and Number of cycles. Your files are imported into a cell.'),

    ('How is the data structured?',
     'Group \u2192 Cell \u2192 Files \u2192 Sheets / tables.\n\n'
     '\u2022 On the server, each Group is a MySQL database and every imported sheet becomes a '
     'table inside it.\n'
     '\u2022 On your computer, the app keeps a copy of each imported file in a folder for its '
     'Group and Cell.\n\n'
     'Popup when creating a Group (a new Group asks for its characteristics):\n'
     '\u2022 Chemistry: NMC, LFP or NA\n'
     '\u2022 Format: Cylindrical, Pouch or Prismatic\n'
     '\u2022 Dimension / size, for example 18650 (required)\n'
     '\u2022 Nominal Capacity in Ah (required, must be a number)\n'
     'Buttons: Cancel and Create group. These values apply to the entire group.\n\n'
     'Popup when creating a Cell (a new Cell asks for its characteristics):\n'
     '\u2022 Bought date (date picker)\n'
     '\u2022 Number of cycles (whole number, 0 by default)\n'
     'Buttons: Cancel and Create cell. These values apply only to that cell.\n\n'
     'Pressing Cancel in either popup creates nothing.'),

    ('What features are available in Visualization?',
     '\u2022 Steps 1\u20133: pick the Group, Cell, and File & Sheet to plot.\n'
     '\u2022 Step 4, Axes: choose X, and optionally Y and Z (Z unlocks 3D graphs). Clear Axes '
     'resets them.\n'
     '\u2022 Step 5, Axis Limits: the Min / Max boxes are pre-filled with the column\'s real data '
     'range so you can see it at a glance \u2014 untick Auto and edit either value to zoom in. '
     'Apply Limits applies them and Reset to Auto clears them.\n'
     '\u2022 Step 6, Graph Type: the list changes with the axes you chose. Refresh Graphs '
     'reloads it.\n'
     '\u2022 Step 7: Generate Visualization draws the graph and Clear Selection starts over.\n'
     '\u2022 Statistics: to the right of Compare, a separate section shows the mean, median, '
     'standard deviation, min, max and total number of values of every axis column of the '
     'graph.\n'
     '\u2022 Hover: point over a graph to see the exact values of the nearest point, with a live '
     'X / Y readout.\n'
     '\u2022 Zoom: mouse wheel, or the Zoom button to draw a rectangle.\n'
     '\u2022 Pan: the Pan button, then hold the left mouse button and drag.\n'
     '\u2022 Home, Back, Forward: return to the original view or step through your views. '
     'Double-click a graph to reset it.\n'
     '\u2022 Rotate: \u27f2 90\u00b0 and 90\u00b0 \u27f3 turn a 2D graph, or turn the view of a 3D graph '
     '(you can also drag 3D graphs).\n'
     '\u2022 Choosing among many files: the Group, Cell and File boxes open a searchable list. '
     'Press Browse, type part of a name or value (e.g. 50 for SOC 50), click a row and press Choose. '
     'Click a column heading to sort; the arrows step to the previous / next item.\n'
     '\u2022 Compare: opens its own window. Choose each dataset (group, cell, file, sheet), the X and Y '
     'axes and one of Scatter, Line, Impedance or Efficiency, add up to 6 datasets, then press '
     'Generate Comparison. The graph shows exactly the datasets in the list; nothing is added '
     'for you and the normal Generate button is not used.\n'
     '\u2022 Save: export the graph as PNG, JPEG or PDF.'),

    ('How can I filter the results in the Search tab?',
     'Results update live as you type or select, so there is no Search button. Leave a field '
     'blank or on None to ignore it. You can combine as many filters as you like:\n'
     '\u2022 Group and Cell: type a number or a name, for example 1 finds G01 or C01.\n'
     '\u2022 Chemistry: NMC, LFP or NA.\n'
     '\u2022 Format: Cylindrical, Pouch or Prismatic.\n'
     '\u2022 Dimension, Nominal Capacity (Ah) and Number of Cycles.\n'
     '\u2022 Purchase Date: Day, Month and Year, each one optional.\n'
     '\u2022 Requested Parameter: a column name such as Frequency, to find datasets that '
     'contain it.\n'
     '\u2022 Value Limits: unlocks once a Requested Parameter is entered. Type a Min and/or Max '
     'to keep only values in that range (an empty box means no limit). The real range in the '
     'data is shown below the boxes. Use full range fills it in and Reset clears it.\n'
     '\u2022 Clear: resets every filter.\n\n'
     'Each result card highlights in yellow the part that matched, and View Data opens the '
     'table right there.\n\n'
     'Export PDF / Export Excel (top-right of the results) ask what to save: only the highlighted values '
     '(or the searched parameter), or the complete data with the highlighted values in yellow. '
     'Then you pick the file name.'),
]

_faq_window = None


def show_faq_dialog(parent, current):
    """Open the FAQ. Click a question to open or close its answer."""
    global _faq_window
    if _faq_window is not None and _widget_alive(_faq_window):
        _faq_window.destroy()
    win = tk.Toplevel(parent)
    _faq_window = win
    win.title("FAQ \u2013 Frequently asked questions")
    win.configure(bg=PANEL)
    win.transient(parent.winfo_toplevel())
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    w, h = 800, min(800, sh - 90)
    win.geometry(f"{w}x{h}+{(sw - w) // 2}+{max(10, (sh - h) // 2 - 20)}")
    win.minsize(500, 420)
    win.bind("<Escape>", lambda e: win.destroy())

    top = tk.Frame(win, bg=PANEL)
    top.pack(fill="x", padx=24, pady=(18, 6))
    tk.Label(top, text="\U0001F4AC  FAQ", bg=PANEL, fg=TEXT,
             font=FONT_TITLE, anchor="w").pack(anchor="w")
    tk.Label(top, text="Click a question to see the answer.", bg=PANEL,
             fg=TEXT_MUTED, font=FONT_SMALL).pack(anchor="w", pady=(2, 0))

    outer = tk.Frame(win, bg=PANEL)
    outer.pack(fill="both", expand=True, pady=(8, 0))
    cv = tk.Canvas(outer, bg=PANEL, highlightthickness=0)
    sb = ttk.Scrollbar(outer, orient="vertical", command=cv.yview)
    body = tk.Frame(cv, bg=PANEL)
    body.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
    win_id = cv.create_window((0, 0), window=body, anchor="nw")
    cv.configure(yscrollcommand=sb.set)
    cv.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    register_wheel_canvas(cv)

    opened = set()
    state = {"w": 0}

    def render():
        avail = max(cv.winfo_width(), 300)
        q_wrap = max(avail - 48 - 24 - 24, 200)
        a_wrap = max(avail - 48 - 34 - 12 - 8, 200)
        for child in body.winfo_children():
            child.destroy()
        for i, (q, a) in enumerate(FAQ_ITEMS):
            is_open = i in opened
            card = tk.Frame(body, bg=PANEL_ALT)
            card.pack(fill="x", padx=24, pady=3)
            qlab = tk.Label(card, text=("\u25BE  " if is_open else "\u25B8  ") + q, bg=PANEL_ALT,
                            fg=TEXT, font=FONT_BOLD, anchor="w", justify="left",
                            wraplength=q_wrap, cursor="hand2")
            qlab.pack(fill="x", padx=12, pady=8)
            if is_open:
                tk.Label(card, text=a, bg=PANEL_ALT, fg=TEXT_MUTED, font=FONT, anchor="w",
                         justify="left", wraplength=a_wrap).pack(
                             fill="x", padx=(34, 12), pady=(0, 10))

            def toggle(_e, idx=i):
                if idx in opened:
                    opened.discard(idx)
                else:
                    opened.add(idx)
                y = cv.yview()[0]
                render()
                cv.update_idletasks()
                cv.yview_moveto(y)
            qlab.bind("<Button-1>", toggle)
        ttk.Button(body, text="Close", style="Accent.TButton", command=win.destroy).pack(
            anchor="e", padx=24, pady=(14, 20))

    def on_canvas_resize(e):
        cv.itemconfig(win_id, width=e.width)
        if abs(e.width - state["w"]) > 4:
            state["w"] = e.width
            y = cv.yview()[0]
            render()
            cv.update_idletasks()
            cv.yview_moveto(y)
    cv.bind("<Configure>", on_canvas_resize)
    render()


# =====================================================================
#  USER MANUAL  -  a 6-page, PDF-style guide drawn entirely inside the
#  program (no external file, viewer or internet connection needed).
# =====================================================================
import tkinter.font as _tkfont

_MAN_PW, _MAN_PH = 900, 1420          # tall page: airy layout
_MAN_TOP, _MAN_BOTTOM = 100, 54        # header band / footer space (page units)
_MAN_SIDE = 40                        # left / right margin

# Block types: ("lead", t) ("h", t) ("p", t) ("bul", [t..]) ("steps", [t..])
#              ("note", label, t) ("kv", [(term, text)..])    **bold** is supported.
_MANUAL_PAGES = [
    # ------------------------------------------------------------ PAGE 1
    {"icon": "\U0001F680", "title": "Getting Started & Excel to SQL",
     "sub": "Tab 1  •  Excel files → database",
     "color": "#0f766e", "tint": "#f0fdfa",
     "blocks": [
        ("lead", "**Excel to SQL** copies Excel test files into the database: connect, choose a group and a cell, pick the files "
                 "and confirm the SOC. Then use **Data Processing**, **Visualization**, **Search** and **History**; "
                 "raw instrument files go through **DTA → SQL**."),
        ("h", "1. Quick start"),
        ("steps", ["**Connect** with your password.",
                   "Choose or create a **group** and a **cell**.",
                   "Import the files and confirm the **SOC**.",
                   "Read them in **Data Processing**, draw them in **Visualization**.",
                   "Find them later with **Search**; see what you did in **History**."]),
        ("h", "2. Top-right buttons"),
        ("kv", [("☀ / 🌙 Mode", "Switches light / dark colours; nothing is reset."),
                ("📖 User Manual", "This guide. Use the search box, or click a word or tab name."),
                ("💬 FAQ", "Click a question to open its answer."),
                ("? Help", "Summary and quick steps for the current tab.")]),
        ("h", "3. Key words"),
        ("kv", [("Group", "One project or test series (G01, G02…) with its Chemistry, Format, Dimension and Nominal Capacity."),
                ("Cell", "One battery in a group (C01, C02…) with its Bought date and Number of cycles."),
                ("File", "An Excel or .DTA file imported into a cell; each sheet becomes a table."),
                ("SOC", "State of Charge, 0–100 %. Only impedance files have one; **time-domain files never do**.")]),
        ("h", "4. Connect"),
        ("steps", ["Enter your **password** and press **Connect**; the top-right dot turns green. Every tab then connects automatically.",
                   "**▸ Advanced settings** (Host, Port, Username): change only if told to."]),
        ("h", "5. Import Excel files"),
        ("steps", ["**Group:** choose from the list (**Browse** searches; arrows step through) or **+ New group** "
                   "(Chemistry, Format, Dimension, Nominal Capacity in Ah).",
                   "**Cell:** unlocks after a group. **+ New cell** asks for the Bought date and Number of cycles.",
                   "Press **Choose Excel file(s) & import** and select one or more .xlsx / .xls files.",
                   "Confirm the SOC (below). A similar file already in the cell asks whether to overwrite; "
                   "“Import finished” reports the tables created."]),
        ("h", "6. State of Charge window"),
        ("bul", ["**Impedance files** (name has _SOC_20, EIS or IMPEDANCE): the SOC box is filled from the name – check it (0–100).",
                 "**Time-domain files:** no SOC – the row says “no SOC”.",
                 "**Use same SOC for everyone** fills all boxes; **Continue ▶** starts, **Cancel** stops."]),
        ("h", "Important terms"),
        ("kv", [("File / Kind", "File name; **Impedance** or **Time-domain**."),
                ("SOC", "State of charge in %; a dash for time-domain files."),
                ("Dimension / Capacity", "Copied from the group (e.g. 18650, Ah)."),
                ("Cycles / Bought", "Taken from the cell."),
                ("Date Created", "File date and time.")]),
        ("note", "Warning", "**Delete** next to a group or cell removes its database, folders and files. "
                 "It asks for your database password and **cannot be undone**."),
     ]},
    # ------------------------------------------------------------ PAGE 2
    {"icon": "\U0001F501", "title": "DTA → SQL",
     "sub": "Tab 2  •  raw instrument .dta files → database",
     "color": "#4f46e5", "tint": "#eef2ff",
     "blocks": [
        ("lead", "For files straight from the instrument (**.dta**) – no Excel file needed. "
                 "The screen works exactly like **Excel to SQL**; every step is repeated here so this page stands alone."),
        ("h", "1. Step by step"),
        ("steps", ["**Connect:** enter the password, press Connect; the status dot must be green (not asked again if you already connected in another tab).",
                   "**Choose a group:** pick from the list (Browse searches; arrows step previous / next) or **+ New group** "
                   "(Chemistry, Format, Dimension, Nominal Capacity in Ah). A hint under the box shows what the group recorded.",
                   "**Choose a cell:** pick one or **+ New cell** (Bought date, Number of cycles).",
                   "**Add files:** press **Choose .DTA file(s) & import** and select one or many .dta files.",
                   "**State of Charge window:** impedance files get a SOC box filled from the name (check 0–100); "
                   "**time-domain files have no SOC**. **Use same SOC for everyone** fills all; **Continue ▶** starts.",
                   "Wait for the progress bar. “Import finished” means the data is ready for the other tabs."]),
        ("h", "2. Deleting a group or a cell"),
        ("p", "The red **Delete** buttons ask for confirmation, then your **MySQL password**; a wrong one cancels. A group delete "
              "removes the whole database and all cell folders; a cell delete removes its folder and every table imported from it."),
        ("h", "3. What next?"),
        ("p", "**Data Processing** reads the tables, **Visualization** draws them, **Search** finds them later. "
              "Every import appears in **History**."),
        ("h", "Important terms"),
        ("kv", [("File / Kind", "File name; Impedance or Time-domain."),
                ("SOC", "State of charge in %, or a dash – **time-domain files have no SOC**."),
                ("Dimension / Capacity", "Copied from the group (e.g. 18650, Ah)."),
                ("Cycles / Bought", "Taken from the cell."),
                ("Date Created", "File date and time (dd.mm.yyyy hh:mm).")]),
     ]},
    # ------------------------------------------------------------ PAGE 3
    {"icon": "\U0001F9EE", "title": "Data Processing",
     "sub": "Tab 3  •  browse and read stored data",
     "color": "#b45309", "tint": "#fffbeb",
     "blocks": [
        ("lead", "**Data Processing** is where you **read** what is stored. Open any file, show only the columns you need, "
                 "estimate a value that was never measured, or send a file on to **Visualization**. "
                 "Nothing here changes or deletes your data."),
        ("h", "1. Open a file"),
        ("steps", ["Press **🗂 Data Explorer**. It lists every Group › Cell › File in one tree. "
                   "(Or pick a **Group**, then a **Cell**, to see just its files.)",
                   "Click a file to select it. Ctrl / Shift selects several; picking a cell or group selects everything inside. "
                   "Double-click a file to open it at once.",
                   "Press **View Complete Data** (everything), **View Selected Columns** (you choose the columns) "
                   "or **📊 Transfer to Data Visualization** (exactly one file)."]),
        ("h", "2. Tools in the file list"),
        ("kv", [("🔍 Filter", "Type a few letters – only matching names stay visible."),
                ("▾ / ▸ / ↻", "Expand all, Collapse all, Refresh the list."),
                ("Columns", "Dimension, Nominal Capacity, No. of Cycles, Bought Date, SOC and Date Created. Time-domain files have no SOC."),
                ("Yellow rows", "Files you already opened; the list remembers your place.")]),
        ("h", "3. 🔮 Predict a Point"),
        ("p", "Estimates a value that was not measured. Example: 300 points were measured and you want point 700."),
        ("steps", ["Choose **Group**, **Cell**, **File** and **Parameter** – each choice fills the next. Only curve data is offered.",
                   "The left list shows the real data (**Point # | Value**), so you see the numbers behind the estimate.",
                   "Type the **target point number** and press **Calculate Estimate**. "
                   "Inside your data it interpolates in a straight line; beyond it, it extrapolates."]),
        ("note", "Warning", "A predicted value is an **estimate**, not a measurement; far outside the measured range it is less reliable."),
        ("h", "4. Moving around"),
        ("p", "**🏠 Home**, **◀ Back**, **Forward ▶** and the path at the top (Group › Cell › Files › Complete Data) show where you are "
              "and take you back. Everything you open is logged in **History**."),
     ]},
    # ------------------------------------------------------------ PAGE 4
    {"icon": "\U0001F4CA", "title": "Visualization",
     "sub": "Tab 4  •  turn a dataset into a graph",
     "color": "#7c3aed", "tint": "#f5f3ff",
     "blocks": [
        ("lead", "Draws graphs from one file, or overlays several with **Compare**. Seven numbered steps on the left, the graph on the right – "
                 "work top to bottom. **🔄 Refresh Data** (top) reloads groups, cells and files after new imports."),
        ("h", "1. Steps 1–3: choose the data"),
        ("steps", ["**Group** – choose the group.",
                   "**Cell** – unlocks after a group.",
                   "**File** – unlocks after a cell; **🔄** refreshes after new imports."]),
        ("h", "2. Step 4: axes"),
        ("kv", [("X-Axis", "The first axis – choose it first. With X alone you get 1-axis graphs."),
                ("Y-Axis", "Optional. Adds a second axis (2-axis graphs)."),
                ("Z-Axis", "Optional. Choose it **only after X and Y** – it unlocks the 3D graphs.")]),
        ("p", "**🔄 Clear Axes** empties all three; a counter shows how many are set."),
        ("h", "3. Step 5: axis limits (optional)"),
        ("p", "Each axis has **Auto** plus Min / Max boxes pre-filled with the real range (min, max, mean, count shown). To zoom: untick "
              "Auto, edit, press **✓ Apply Limits** (redraws the graph). **↺ Reset to Auto** restores the full range; bad limits show in red."),
        ("h", "4. Step 6: graph type"),
        ("p", "The list depends on the axes chosen; **🔄 Refresh Graphs** reloads it."),
        ("kv", [("1 axis (X)", "Histogram, KDE, Box, Violin, ECDF, Density, Area, Bar Chart."),
                ("2 axes (X, Y)", "Scatter, Line, Regression, Impedance, Efficiency, Temperature Analysis, 2D Histogram, Heatmap, Box, Bar Chart."),
                ("3 axes (X, Y, Z)", "3D Scatter, Bubble, Line, Surface, Wireframe, Contour, Trisurf.")]),
        ("h", "5. Step 7: generate"),
        ("p", "**🚀 Generate Visualization** draws the graph (after a type is chosen). **🔄 Clear Selection** resets everything."),
        ("h", "6. Working with the graph"),
        ("kv", [("Hover", "Nearest point highlights with its exact X / Y (/ Z) and a live readout."),
                ("Zoom / Move", "Mouse wheel or toolbar Zoom (draw a rectangle); toolbar Pan, then drag with the left button."),
                ("Home / Back / Forward", "Original view or earlier views; double-click resets."),
                ("Rotate", "⟲ 90° / 90° ⟳ turn a 2D graph; 3D graphs also rotate by dragging."),
                ("Multiply by −1", "**Multiply X-Axis by -1** / **Y-Axis** flip the values."),
                ("Statistics", "Box beside the buttons: mean, median, standard deviation, min, max, count per plotted column."),
                ("Legend", "Shows group, cell, SOC, dimension and other file details (time-domain files have no SOC)."),
                ("Save", "Floppy icon: PNG, JPEG, PDF or MATLAB figure (.fig); no extension = PNG.")]),
        ("h", "7. Compare – see several files in one graph"),
        ("p", "Want to see how two or more files differ? Press **Compare** (above the graph) and pick the way that fits you:"),
        ("kv", [("Using files", "You already know which 2–6 files you want to compare."),
                ("Using parameters", "You know the measurement (e.g. Frequency) and want every file that has it.")]),
        ("p", "**A. Using files**"),
        ("steps", ["Choose how many files to compare (**2–6**). One column appears for each file.",
                   "Start with **File 1** only: choose its Group, Cell and File.",
                   "Choose the **X** and **Y** parameters (**Z** only for a 3D graph) and the graph type, then press **🔒 Lock parameters**.",
                   "**File 2, File 3… stay locked until you have chosen and locked the parameters of File 1.** After that they unlock, "
                   "and each offers only files that contain your parameters. **⇄ Same group** / **⇄ Same cell** copy File 1’s choice.",
                   "Choose **Overlay in one graph** or **Side by side**, then press **🚀 Generate Visualization**.",
                   "Want other parameters? Press **🔓 Change parameters** and start again."]),
        ("p", "**B. Using parameters**"),
        ("steps", ["Wait a moment while the parameter list fills (**↻ Refresh** rescans, **🔍 Filter** finds a name).",
                   "Click a parameter, then press **← Use selected** for **X-Axis**, **Y-Axis** (and **Z-Axis** for 3D). "
                   "Min / Max limits are optional.",
                   "The right-hand list now shows only files that contain your parameters. Tick the ones to compare (**Select all** helps).",
                   "Choose the graph type and press **Generate Comparison**. Up to 20 files are drawn."]),
        ("note", "Tip", "Every file gets its own colour and the legend names it. Hover shows exact values, the toolbar zooms, "
                 "and the floppy icon saves the picture with its legend. Light / dark mode redraws it."),
        ("h", "Important terms in Compare"),
        ("kv", [("Compare", "Draws several files or parameters together in one graph."),
                ("Using files", "Compare 2–6 files that you pick yourself."),
                ("Using parameters", "Compare every file that contains a measurement you choose."),
                ("File 1", "The first file; its columns decide the parameters for all others."),
                ("File 2, 3…", "The other files; unlocked only after File 1’s parameters are locked."),
                ("Parameter", "A measured column in a file, such as Time, Voltage or Frequency."),
                ("X / Y / Z-Axis", "The parameters shown across, up and (for 3D) in depth."),
                ("Lock parameters", "Fixes X / Y / Z so the other files can be chosen."),
                ("Change parameters", "Unlocks them again so you can pick different ones."),
                ("Same group / cell", "Copies File 1’s group or cell into another column."),
                ("Overlay", "All files drawn on top of each other in one graph."),
                ("Side by side", "Each file drawn in its own small graph."),
                ("Use selected", "Sends the highlighted parameter to the chosen axis."),
                ("Min / Max / Auto", "Optional limits of an axis; Auto shows the full range."),
                ("Legend", "The key that names each colour and file."),
                ("Multiply by −1", "Flips the sign of the X or Y values.")]),
     ], "ph": 2250},
    # ------------------------------------------------------------ PAGE 5
    {"icon": "\U0001F50D", "title": "Search",
     "sub": "Tab 5  •  find datasets without writing SQL",
     "color": "#0369a1", "tint": "#f0f9ff",
     "blocks": [
        ("lead", "Searches **all groups** at once. No Search button – results update **live** as you type or select. Blank / None = ignored; "
                 "combine as many filters as you like."),
        ("h", "1. The filters"),
        ("kv", [("Group / Cell", "Type a number or name – “1”, “01”, “g01” or “group 1” all find G01."),
                ("Chemistry / Format", "NMC, LFP, NA / Cylindrical, Pouch, Prismatic."),
                ("Dimension", "Cell size, e.g. 18650."),
                ("Nominal Capacity (Ah)", "Capacity of the group."),
                ("Number of Cycles", "Cycles of the cell."),
                ("Purchase Date", "Day, Month, Year – each optional."),
                ("Requested Parameter", "A column name such as Frequency; finds every dataset containing it. Several names allowed, separated by commas.")]),
        ("h", "2. Value limits"),
        ("p", "After entering a **Requested Parameter**, **Min** / **Max** unlock: keep only values in that range (empty = no limit). The real "
              "range is shown below. **↔ Use full range** fills both; **↺ Reset** empties them."),
        ("h", "3. Reading results"),
        ("bul", ["What matched is **highlighted yellow**; a counter shows how many were found."]),
        ("h", "4. View Data"),
        ("p", "**👁 View Data** opens the table inside the card (press again to close). With a Requested Parameter its column is tinted "
              "blue and values inside Min / Max are yellow; all other values stay visible."),
        ("h", "5. Exporting"),
        ("steps", ["Press **📄 Export PDF** or **📊 Export Excel** (top right of the results).",
                   "Choose **only the highlighted values** (or the searched parameter) or the **complete data** with highlights in yellow.",
                   "Type a file name and confirm."]),
        ("h", "6. Clear"),
        ("p", "**✕ Clear** resets every filter so all datasets are listed again."),
     ]},
    # ------------------------------------------------------------ PAGE 6
    {"icon": "\U0001F4DC", "title": "History",
     "sub": "Tab 6  •  your saved activity log",
     "color": "#be185d", "tint": "#fdf2f8",
     "blocks": [
        ("lead", "A record of what you did, **newest first**."),
        ("h", "1. The table"),
        ("kv", [("Date / Time", "When it happened."),
                ("Section", "The tab (Excel to SQL, Visualization, Search…)."),
                ("What you did", "Plain-language action: imported a file, deleted a cell, ran a search…"),
                ("Details", "Group, cell and file names involved.")]),
        ("h", "2. Buttons"),
        ("kv", [("💾 Export to file", "Saves the log as a PDF table."),
                ("🗑 Clear log", "Erases the **list only**, after confirmation – never undoes imports, deletions or data.")]),
        ("h", "3. Glossary"),
        ("kv", [("SOC", "State of Charge, 0–100 %."),
                ("Nominal Capacity", "Rated capacity in ampere-hours (Ah)."),
                ("Dimension", "Cell size, e.g. 18650."),
                ("Impedance file", "Measured at one SOC; SOC is in its name."),
                ("Time-domain file", "Continuous cycling data; **no SOC**.")]),
     ]},
]


_MAN_FS = {"r": 12.6, "b": 12.6, "h": 16.0, "bs": 10.5, "hn": 12.5, "fl": 11.5, "cap": 9.5}
_MAN_CHIPS = ["#ccfbf1", "#e0e7ff", "#fde68a", "#ddd6fe", "#bae6fd", "#fbcfe8"]
for _p, _c in zip(_MANUAL_PAGES, _MAN_CHIPS):
    _p["chip"] = _c

# Words in bold that act as clickable links to a manual page.
_MAN_LINKS = {"excel to sql": 0, "dta \u2192 sql": 1, "data processing": 2,
              "visualization": 3, "search": 4, "history": 5}


def _man_plain(text):
    return " ".join(text.replace("**", "").split())


def _man_page_text(page):
    """All visible text of a manual page, one string per line/entry (for the search box)."""
    out = [page["title"], page["sub"]]
    for blk in page["blocks"]:
        k = blk[0]
        if k in ("lead", "h", "p"):
            out.append(_man_plain(blk[1]))
        elif k in ("bul", "steps"):
            out.extend(_man_plain(t) for t in blk[1])
        elif k == "note":
            out.append(_man_plain(blk[1] + ": " + blk[2]))
        elif k == "kv":
            out.extend(_man_plain(t + " \u2013 " + d) for t, d in blk[1])
    return out


def _man_wrap(text, x0, width, fr, fb, pad=None):
    """Split marked-up text into lines of (x, text, kind, width); kind r=plain, b=bold, c=chip.
    With `pad` set, **bold** phrases become single button-style chips."""
    sp_r, sp_b = fr.measure(" "), fb.measure(" ")
    lines, cur, x = [], [], x0
    space = False

    def put(tok, f, kind, w, sp):
        nonlocal cur, x, space
        gap = sp if (space and cur) else 0
        if cur and x + gap + w > x0 + width:
            lines.append(cur); cur, x, gap = [], x0, 0
        cur.append((x + gap, tok, kind, w))
        x += gap + w
        space = False

    for i, part in enumerate(text.split("**")):
        bold = i % 2 == 1
        if bold and pad is not None:
            phrase = " ".join(part.split())
            if not phrase:
                space = space or part != ""
                continue
            if part[:1].isspace():
                space = True
            w = fb.measure(phrase) + 2 * pad
            if w <= width:
                put(phrase, fb, "c", w, sp_r)
                space = part[-1:].isspace()
                continue
        f = fb if bold else fr
        sp = sp_b if bold else sp_r
        for m in re.finditer(r"\n|\s+|\S+", part):
            tok = m.group(0)
            if tok == "\n":
                lines.append(cur); cur, x, space = [], x0, False
            elif tok.isspace():
                space = True
            else:
                put(tok, f, "b" if bold else "r", f.measure(tok), sp)
    if cur:
        lines.append(cur)
    return lines


def _man_layout(blocks, k, zoom, acc="#0f766e", tint="#f0fdfa", chip="#ccfbf1"):
    """Lay blocks out at scale k on a page `zoom` times its base size -> (commands, bottom_y)."""
    px = lambda v: max(5, int(round(v * k)))
    fr = _tkfont.Font(family="Segoe UI", size=-px(_MAN_FS["r"]))
    fb = _tkfont.Font(family="Segoe UI", size=-px(_MAN_FS["b"]), weight="bold")
    fh = _tkfont.Font(family="Segoe UI", size=-px(_MAN_FS["h"]), weight="bold")
    lh = int(fr.metrics("linespace") * 1.28)
    S = lambda v: v * k
    PAD = S(4)
    cmds = []
    X0 = _MAN_SIDE * zoom
    W = (_MAN_PW - 2 * _MAN_SIDE) * zoom
    y = _MAN_TOP * zoom + S(4)
    INK, MUTED = "#1f2937", "#374151"
    card = {"idx": None, "top": 0}
    ix, iw = X0, W

    def emit_lines(lines, ytop, color=INK, boldcolor=None):
        yy = ytop
        for ln in lines:
            for (lx, s_, kind, w) in ln:
                if kind == "c":
                    cmds.append(("r", lx, yy + S(1), lx + w, yy + lh - S(2), chip, chip))
                    cmds.append(("t", lx + PAD, yy, s_, "b", acc))
                    tgt = _MAN_LINKS.get(s_.strip().rstrip(":").strip().lower())
                    if tgt is not None:
                        cmds.append(("link", lx, yy + S(1), lx + w, yy + lh - S(2), tgt))
                else:
                    cmds.append(("t", lx, yy, s_, "b" if kind == "b" else "r", boldcolor if (kind == "b" and boldcolor) else color))
            yy += lh
        return yy

    def close_card():
        nonlocal y
        if card["idx"] is not None:
            y += S(6)
            cmds.insert(card["idx"], ("r", X0, card["top"], X0 + W, y, "#ffffff", "#d1d5db"))
            y += S(10)
            card["idx"] = None

    for blk in blocks:
        kind = blk[0]
        if kind == "lead":
            lines = _man_wrap(blk[1], X0 + S(18), W - S(30), fr, fb, PAD)
            h = len(lines) * lh + S(14)
            cmds.append(("r", X0, y, X0 + W, y + h, tint, tint))
            cmds.append(("r", X0, y, X0 + S(6), y + h, acc, acc))
            emit_lines(lines, y + S(7), MUTED)
            y += h + S(10)
        elif kind == "h":
            close_card()
            card["idx"] = len(cmds)
            card["top"] = y
            m = re.match(r"^(\d+)\.\s+(.*)$", blk[1])
            hb = fh.metrics("linespace") + S(12)
            cmds.append(("r", X0, y, X0 + W, y + hb, acc, acc))
            tx = X0 + S(14)
            if m:
                r = (hb - S(10)) / 2
                cmds.append(("o", tx, y + S(5), tx + 2 * r, y + S(5) + 2 * r, "#ffffff"))
                cmds.append(("tc", tx + r, y + hb / 2, m.group(1), "hn", acc))
                cmds.append(("t", tx + 2 * r + S(10), y + S(6), m.group(2), "h", "#ffffff"))
            else:
                cmds.append(("t", tx, y + S(6), blk[1], "h", "#ffffff"))
            y += hb + S(9)
            ix, iw = X0 + S(14), W - S(28)
        elif kind == "p":
            y = emit_lines(_man_wrap(blk[1], ix, iw, fr, fb, PAD), y) + S(4)
        elif kind == "bul":
            for item in blk[1]:
                lines = _man_wrap(item, ix + S(18), iw - S(18), fr, fb, PAD)
                cmds.append(("o", ix + S(4), y + S(7), ix + S(10), y + S(13), acc))
                y = emit_lines(lines, y) + S(2)
            y += S(3)
        elif kind == "steps":
            for n_, item in enumerate(blk[1], 1):
                lines = _man_wrap(item, ix + S(32), iw - S(32), fr, fb, PAD)
                r = S(10)
                cmds.append(("o", ix + S(2), y + S(2), ix + S(2) + 2 * r, y + S(2) + 2 * r, acc))
                cmds.append(("tc", ix + S(2) + r, y + S(2) + r, str(n_), "bs", "#ffffff"))
                y = max(emit_lines(lines, y), y + 2 * r + S(4)) + S(3)
            y += S(2)
        elif kind == "note":
            label, body = blk[1], blk[2]
            icon, bg, bar = {"Warning": ("\u26A0", "#fffbeb", "#f59e0b"),
                             "Tip": ("\U0001F4A1", "#ecfdf5", "#10b981")}.get(
                label, ("\u2139", "#eff6ff", "#3b82f6"))
            lines = _man_wrap(f"{icon}  **{label}:** {body}", ix + S(16), iw - S(24), fr, fb)
            h = len(lines) * lh + S(12)
            cmds.append(("r", ix, y, ix + iw, y + h, bg, bg))
            cmds.append(("r", ix, y, ix + S(5), y + h, bar, bar))
            emit_lines(lines, y + S(6))
            y += h + S(6)
        elif kind == "kv":
            tw = S(150)
            for j, (term, desc) in enumerate(blk[1]):
                dl = _man_wrap(desc, ix + tw + S(12), iw - tw - S(16), fr, fb, PAD)
                tl = _man_wrap(f"**{term}**", ix + S(10), tw - S(14), fr, fb)
                h = max(len(dl), len(tl)) * lh + S(7)
                cmds.append(("r", ix, y, ix + tw, y + h, chip, chip))
                cmds.append(("l", ix, y + h, ix + iw, y + h, "#e5e7eb"))
                emit_lines(tl, y + S(3.5), acc, acc)
                emit_lines(dl, y + S(3.5))
                y += h
            y += S(5)
    close_card()
    return cmds, y


def _man_darker(c):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * 0.78), int(g * 0.78), int(b * 0.78))


def _man_fit(page, zoom, cache):
    """Largest scale (<=1) at which the page content fits above the footer -> (cmds, k)."""
    key = (id(page), round(zoom, 3))
    if key in cache:
        return cache[key]
    limit = (page.get("ph", _MAN_PH) - _MAN_BOTTOM) * zoom
    s = 1.0
    while True:
        cmds, bottom = _man_layout(page["blocks"], s * zoom, zoom, page["color"], page["tint"], page["chip"])
        if bottom <= limit or s <= 0.55:
            break
        s -= 0.02
    cache[key] = (cmds, s * zoom)
    return cache[key]


_manual_window = None


def show_user_manual(parent, page=0):
    """Open the built-in 6-page User Manual in its own window (PDF-style viewer)."""
    global _manual_window
    if _manual_window is not None and _widget_alive(_manual_window):
        try:
            _manual_window.lift(); _manual_window.focus_force()
            _manual_window._goto(page)
            return
        except Exception:
            pass
    win = tk.Toplevel(parent)
    _manual_window = win
    win.title("User Manual")
    win.configure(bg=PANEL)
    win.transient(parent.winfo_toplevel())
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    w, h = min(960, sw - 40), min(960, sh - 80)
    win.geometry(f"{w}x{h}+{(sw - w) // 2}+{max(0, (sh - h) // 2 - 20)}")
    win.minsize(640, 460)

    state = {"page": 0, "zoom": None, "cache": {}, "hits": [], "query": ""}
    n_pages = len(_MANUAL_PAGES)

    top = tk.Frame(win, bg=PANEL)
    top.pack(fill="x", padx=12, pady=(10, 4))
    tk.Label(top, text="\U0001F4D6  User Manual", bg=PANEL, fg=TEXT, font=FONT_BOLD).pack(side="left")
    nav = tk.Frame(top, bg=PANEL)
    nav.pack(side="right")
    prev_b = ttk.Button(nav, text="\u25C0 Previous", style="Ghost.TButton", command=lambda: go(state["page"] - 1))
    next_b = ttk.Button(nav, text="Next \u25B6", style="Accent.TButton", command=lambda: go(state["page"] + 1))
    zoom_l = tk.Label(nav, text="100 %", bg=PANEL, fg=TEXT, font=FONT, width=6)
    ttk.Button(nav, text="\u2212", style="Ghost.TButton", width=3, command=lambda: zoom_by(-0.1)).pack(side="left")
    zoom_l.pack(side="left")
    ttk.Button(nav, text="+", style="Ghost.TButton", width=3, command=lambda: zoom_by(0.1)).pack(side="left", padx=(0, 14))
    prev_b.pack(side="left", padx=(0, 6))
    next_b.pack(side="left")

    chips = tk.Frame(win, bg=PANEL)
    chips.pack(fill="x", padx=12, pady=(0, 8))
    chip_labels = []
    short = ["Getting started", "DTA \u2192 SQL", "Data Processing", "Visualization", "Search", "History"]
    for i in range(n_pages):
        c = tk.Label(chips, text=f" {i + 1}  {short[i]} ", bg=PANEL_ALT, fg=TEXT, font=FONT_SMALL,
                     cursor="hand2", padx=6, pady=4)
        c.pack(side="left", padx=(0, 6))
        c.bind("<Button-1>", lambda e, i=i: go(i))
        chip_labels.append(c)

    # ---- search box: matches are highlighted in yellow on every page (no pop-up)
    sbar = tk.Frame(win, bg=PANEL)
    sbar.pack(fill="x", padx=12, pady=(0, 8))
    tk.Label(sbar, text="\U0001F50D Search:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
    q_var = tk.StringVar()
    q_entry = ttk.Entry(sbar, textvariable=q_var, width=30)
    q_entry.pack(side="left", padx=(8, 6))
    ttk.Button(sbar, text="\u25C0", style="Ghost.TButton", width=3,
               command=lambda: jump(-1)).pack(side="left", padx=(0, 4))
    ttk.Button(sbar, text="\u25B6", style="Ghost.TButton", width=3,
               command=lambda: jump(1)).pack(side="left", padx=(0, 6))
    ttk.Button(sbar, text="\u2715 Clear", style="Ghost.TButton",
               command=lambda: q_var.set("")).pack(side="left")
    res_lbl = tk.Label(sbar, text="", bg=PANEL, fg=TEXT_MUTED, font=FONT_SMALL)
    res_lbl.pack(side="left", padx=10)
    counts = [0] * n_pages

    def update_chips():
        for i, c in enumerate(chip_labels):
            c.config(text=f" {i + 1}  {short[i]}" + (f"  ({counts[i]}) " if counts[i] else " "))

    def run_search(*_a):
        q = q_var.get().strip()
        state["query"] = q
        ns = state.pop("no_scroll", False)
        words = " ".join(q.lower().split())
        for i, pg in enumerate(_MANUAL_PAGES):
            counts[i] = (sum(1 for ln in _man_page_text(pg)[2:] if words in " ".join(ln.lower().split()))
                         if words else 0)
        update_chips()
        total, pages = sum(counts), sum(1 for c in counts if c)
        if not words:
            res_lbl.config(text="")
        elif total:
            res_lbl.config(text=f"{total} match{'es' if total != 1 else ''} on {pages} page{'s' if pages != 1 else ''}")
        else:
            res_lbl.config(text="No match")
        if total and counts[state["page"]] == 0:
            state["scroll_to_hit"] = True
            go(next(i for i, c in enumerate(counts) if c), keep_scroll=True)
        else:
            state["scroll_to_hit"] = bool(total) and not ns
            draw()

    def jump(step):
        if not sum(counts):
            return
        i = state["page"]
        for _ in range(n_pages):
            i = (i + step) % n_pages
            if counts[i]:
                state["scroll_to_hit"] = True
                go(i, keep_scroll=True)
                return

    q_var.trace_add("write", run_search)
    q_entry.bind("<Return>", lambda e: jump(1))

    body = tk.Frame(win, bg="#4b5563")
    body.pack(fill="both", expand=True)
    cv = tk.Canvas(body, bg="#4b5563", highlightthickness=0)
    vsb = ttk.Scrollbar(body, orient="vertical", command=cv.yview)
    hsb = ttk.Scrollbar(body, orient="horizontal", command=cv.xview)
    cv.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    hsb.pack(side="bottom", fill="x")
    vsb.pack(side="right", fill="y")
    cv.pack(side="left", fill="both", expand=True)
    register_wheel_canvas(cv)

    def draw():
        page = _MANUAL_PAGES[state["page"]]
        cw = max(cv.winfo_width(), 200)
        if state["zoom"] is None:
            if cv.winfo_width() > 300:
                state["zoom"] = max(0.7, min(1.6, round((cw - vsb.winfo_width() - 40) / _MAN_PW, 2)))
                zoom_l.config(text=f"{int(round(state['zoom'] * 100))} %")
            else:
                return
        z = state["zoom"]
        col = page["color"]
        cv.delete("all")
        pw, ph = _MAN_PW * z, page.get("ph", _MAN_PH) * z
        ox = max(18, (cw - pw) / 2)
        oy = 18
        cmds, k = _man_fit(page, z, state["cache"])
        F = lambda size, wt="normal": ("Segoe UI", -max(5, int(round(size * z))), wt)
        cv.create_rectangle(ox + 5, oy + 5, ox + pw + 5, oy + ph + 5, fill="#374151", outline="")
        cv.create_rectangle(ox, oy, ox + pw, oy + ph, fill="#ffffff", outline="#9ca3af")
        # header band with icon badge, title and page pill
        cv.create_rectangle(ox, oy, ox + pw, oy + 76 * z, fill=col, outline="")
        cv.create_rectangle(ox, oy + 76 * z, ox + pw, oy + 81 * z, fill=page["tint"], outline="")
        cv.create_oval(ox + 40 * z, oy + 14 * z, ox + 94 * z, oy + 68 * z, fill="#ffffff", outline="")
        cv.create_text(ox + 67 * z, oy + 41 * z, text=page["icon"], fill=col, font=F(26))
        cv.create_text(ox + 108 * z, oy + 28 * z, anchor="w", fill="#ffffff", text=page["title"], font=F(23, "bold"))
        cv.create_text(ox + 108 * z, oy + 54 * z, anchor="w", fill="#ffffff", text=page["sub"], font=F(12.5))
        pill = f"Page {state['page'] + 1} / {n_pages}"
        cv.create_rectangle(ox + pw - 124 * z, oy + 22 * z, ox + pw - 40 * z, oy + 48 * z, fill="#ffffff", outline="")
        cv.create_text(ox + pw - 82 * z, oy + 35 * z, text=pill, fill=col, font=F(11.5, "bold"))
        # footer: manual name, progress dots
        cv.create_line(ox + 44 * z, oy + ph - 38 * z, ox + pw - 44 * z, oy + ph - 38 * z, fill=col)
        cv.create_text(ox + 40 * z, oy + ph - 22 * z, anchor="w", fill="#6b7280", text="User Manual", font=F(10.5))
        for i in range(n_pages):
            cx = ox + pw - (44 + 14 * (n_pages - 1 - i)) * z
            cy = oy + ph - 22 * z
            on = i == state["page"]
            r = (5 if on else 3.5) * z
            cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill=(col if on else "#d1d5db"), outline="")
        hits = state["hits"] = []
        state["wordhits"] = []
        qn = " ".join(state.get("query", "").lower().split())
        ranges = {}                    # cmd index -> [(start, end), ...] characters to highlight
        if qn:
            flat, owner = [], []
            for ci, cm in enumerate(cmds):
                if cm[0] == "t":
                    if flat:
                        flat.append(" "); owner.append(None)
                    for off, ch in enumerate(cm[3]):
                        lo = ch.lower()
                        flat.append(lo if len(lo) == 1 else ch); owner.append((ci, off))
            flat = "".join(flat)
            pos = flat.find(qn)
            while pos != -1:
                per = {}
                for j in range(pos, pos + len(qn)):
                    if owner[j]:
                        ci_, off_ = owner[j]
                        r_ = per.setdefault(ci_, [off_, off_])
                        r_[0] = min(r_[0], off_); r_[1] = max(r_[1], off_)
                for ci_, r_ in per.items():
                    ranges.setdefault(ci_, []).append((r_[0], r_[1]))
                pos = flat.find(qn, pos + 1)
        fcache = {}
        first_hit = None
        for ci, cmd in enumerate(cmds):
            t = cmd[0]
            if t == "link":
                _, x1, y1, x2, y2, tgt = cmd
                if tgt != state["page"]:
                    hits.append((ox + x1, oy + y1, ox + x2, oy + y2, tgt))
                    cv.create_line(ox + x1 + 3 * z, oy + y2 - 1, ox + x2 - 3 * z, oy + y2 - 1, fill=col)
                continue
            if t in ("t", "tc"):
                _, x, y, txt, f, c = cmd
                size = _MAN_FS[f] * k
                if ci in ranges and c == "#ffffff":
                    c = "#1f2937"
                tid = cv.create_text(ox + x, oy + y, anchor=("center" if t == "tc" else "nw"), text=txt, fill=c,
                                     font=("Segoe UI", -max(5, int(round(size))), "normal" if f == "r" else "bold"))
                if t == "t":
                    bb = cv.bbox(tid)
                    if bb:
                        state["wordhits"].append((bb[0], bb[1], bb[2], bb[3], txt))
                        if ci in ranges:
                            fk = (max(5, int(round(size))), f == "r")
                            if fk not in fcache:
                                fcache[fk] = _tkfont.Font(family="Segoe UI", size=-fk[0], weight="normal" if fk[1] else "bold")
                            fnt = fcache[fk]
                            for (e0, e1) in ranges[ci]:
                                hx1 = ox + x + fnt.measure(txt[:e0])
                                hx2 = ox + x + fnt.measure(txt[:e1 + 1])
                                rid = cv.create_rectangle(hx1 - 1, bb[1], hx2 + 1, bb[3], fill="#fde047", outline="")
                                cv.tag_lower(rid, tid)
                            if first_hit is None:
                                first_hit = bb[1]
            elif t == "r":
                _, x1, y1, x2, y2, fill, outline = cmd
                cv.create_rectangle(ox + x1, oy + y1, ox + x2, oy + y2, fill=fill, outline=outline)
            elif t == "l":
                _, x1, y1, x2, y2, c = cmd
                cv.create_line(ox + x1, oy + y1, ox + x2, oy + y2, fill=c)
            elif t == "p":
                _, pts, c = cmd
                cv.create_polygon([(ox if i % 2 == 0 else oy) + v for i, v in enumerate(pts)], fill=c, outline="#ffffff")
            elif t == "o":
                _, x1, y1, x2, y2, c = cmd
                cv.create_oval(ox + x1, oy + y1, ox + x2, oy + y2, fill=c, outline=c)
        cv.configure(scrollregion=(0, 0, max(cw, pw + 2 * ox), ph + 2 * oy))
        state["first_hit"] = first_hit
        if state.pop("scroll_to_hit", False):
            tot = ph + 2 * oy
            cv.yview_moveto(max(0.0, (first_hit - 120) / tot) if first_hit is not None else 0)

    def go(i, keep_scroll=False):
        i = max(0, min(n_pages - 1, i))
        state["page"] = i
        for j, c in enumerate(chip_labels):
            c.config(bg=_MANUAL_PAGES[j]["color"] if j == i else PANEL_ALT, fg="#ffffff" if j == i else TEXT)
        prev_b.state(["!disabled" if i > 0 else "disabled"])
        next_b.state(["!disabled" if i < n_pages - 1 else "disabled"])
        draw()
        if not keep_scroll:
            cv.yview_moveto(0)

    def hit_at(e):
        x, y = cv.canvasx(e.x), cv.canvasy(e.y)
        for (x1, y1, x2, y2, tgt) in state["hits"]:
            if x1 <= x <= x2 and y1 <= y <= y2:
                return tgt
        return None

    def word_at(e):
        x, y = cv.canvasx(e.x), cv.canvasy(e.y)
        for (x1, y1, x2, y2, txt) in state.get("wordhits", []):
            if x1 <= x <= x2 and y1 <= y <= y2:
                clean = re.sub(r"^\W+|\W+$", "", txt)
                return clean if re.search(r"\w", clean) else None
        return None

    def on_click(e):
        tgt = hit_at(e)
        if tgt is not None:
            go(tgt)
            return
        w = word_at(e)
        if w:
            state["no_scroll"] = True
            same = q_var.get().strip().lower() == w.lower()
            q_var.set("" if same else w)
            if same:
                state.pop("no_scroll", None)

    def on_move(e):
        cv.config(cursor="hand2" if (hit_at(e) is not None or word_at(e)) else "")

    cv.bind("<Button-1>", on_click)
    cv.bind("<Motion>", on_move)

    def zoom_by(d):
        state["zoom"] = max(0.6, min(2.0, round((state["zoom"] or 1.0) + d, 2)))
        zoom_l.config(text=f"{int(round(state['zoom'] * 100))} %")
        draw()

    win._goto = go
    cv.bind("<Configure>", lambda e: draw())
    win.bind("<Left>", lambda e: None if e.widget is q_entry else go(state["page"] - 1))
    win.bind("<Right>", lambda e: None if e.widget is q_entry else go(state["page"] + 1))
    win.bind("<Up>", lambda e: cv.yview_scroll(-3, "units"))
    win.bind("<Down>", lambda e: cv.yview_scroll(3, "units"))
    win.bind("<Prior>", lambda e: cv.yview_scroll(-1, "pages"))
    win.bind("<Next>", lambda e: cv.yview_scroll(1, "pages"))
    win.bind("<Control-plus>", lambda e: zoom_by(0.1))
    win.bind("<Control-equal>", lambda e: zoom_by(0.1))
    win.bind("<Control-minus>", lambda e: zoom_by(-0.1))
    win.bind("<Control-MouseWheel>", lambda e: (zoom_by(0.1 if e.delta > 0 else -0.1), "break")[1])
    win.bind("<Escape>", lambda e: win.destroy())
    win.after(30, lambda: go(page))
    win.focus_set()



def install_help_button(notebook, tabs_by_key):
    """Top-right of the tab strip: [FAQ] [? Help].
    tabs_by_key: {help_key: tab_widget}."""
    holder = tk.Frame(notebook, bg=BG)
    holder.place(relx=1.0, x=-8, y=5, anchor="ne")

    def make_btn(text, bg, fg, hover, tip_text):
        b = tk.Label(holder, text=text, bg=bg, fg=fg, font=FONT_BOLD, cursor="hand2",
                     padx=4, pady=3)
        tip = ToolTip(b, tip_text)
        b.bind("<Enter>", lambda e: b.config(bg=hover), add="+")
        b.bind("<Leave>", lambda e: b.config(bg=bg), add="+")
        return b, tip

    man_btn, man_tip = make_btn(" \U0001F4D6 User Manual ", "#5b3d8f", "white", "#7352ad",
                                "User Manual \u2013 a searchable 6-page guide to every tab")
    man_btn.pack(side="left", padx=(0, 8))
    faq_btn, faq_tip = make_btn(" \U0001F4AC FAQ ", "#2b4a6b", "white", "#3b6390", "FAQ")
    faq_btn.pack(side="left", padx=(0, 8))
    help_btn, help_tip = make_btn(" ? Help ", ACCENT, ACCENT_TEXT, "#5eead4", "Help")
    help_btn.pack(side="left")

    def current_key():
        try:
            cur = notebook.nametowidget(notebook.select())
        except Exception:
            return HELP_ORDER[0]
        for k, w in tabs_by_key.items():
            if w is cur:
                return k
        return HELP_ORDER[0]

    def refresh_tips(_e=None):
        name = HELP_TABS[current_key()][0]
        faq_tip.text = "FAQ \u2013 quick answers to common questions"
        help_tip.text = f"Help for \u201c{name}\u201d \u2013 what it does and how the tabs fit together"

    notebook.bind("<<NotebookTabChanged>>", refresh_tips, add="+")
    refresh_tips()
    man_btn.bind("<Button-1>", lambda e: show_user_manual(notebook), add="+")
    faq_btn.bind("<Button-1>", lambda e: show_faq_dialog(notebook, current_key()), add="+")
    help_btn.bind("<Button-1>", lambda e: show_help_dialog(notebook, current_key()), add="+")
    holder.lift()
    return holder


_COLOR_OPTIONS = (
    "bg", "background", "fg", "foreground",
    "highlightbackground", "highlightcolor",
    "insertbackground", "selectbackground", "selectforeground",
    "troughcolor", "activebackground", "activeforeground",
    "disabledforeground", "disabledbackground", "readonlybackground", "buttonbackground",
)


def _theme_color_map(old_mode, new_mode):
    """Map every hex color value used by `old_mode` to the matching value
    in `new_mode`, keyed on the shared THEMES dict entries (BG, PANEL,
    ACCENT, ...). Non-color entries (e.g. LINE_WIDTH) are skipped."""
    old_t, new_t = THEMES[old_mode], THEMES[new_mode]
    mapping = {}
    for key, old_val in old_t.items():
        if isinstance(old_val, str) and old_val.startswith("#"):
            mapping[old_val.lower()] = new_t[key]
    return mapping


def _retheme_widget_tree(widget, color_map):
    """Walk every descendant of `widget` and swap old-theme colors for the new
    theme's equivalents: plain Tk colour options, Treeview row tags, Text tags
    and the drop-down list of every Combobox. ttk widgets otherwise restyle
    themselves when build_shared_style() runs. Nothing is destroyed or
    recreated, so the state of every tab is preserved."""
    for opt in _COLOR_OPTIONS:
        try:
            cur = widget.cget(opt)
        except Exception:
            continue
        if cur is None:
            continue
        new_val = color_map.get(str(cur).lower())
        if new_val is not None:
            try:
                widget.configure(**{opt: new_val})
            except Exception:
                pass

    if isinstance(widget, ttk.Treeview):
        for tag in ("group", "cell", "file", "odd", "opened", "in_range", "empty"):
            for opt in ("foreground", "background"):
                try:
                    cur = str(widget.tag_configure(tag, opt)).lower()
                except Exception:
                    continue
                new_val = color_map.get(cur)
                if new_val is not None:
                    try:
                        widget.tag_configure(tag, **{opt: new_val})
                    except Exception:
                        pass
    elif isinstance(widget, tk.Text):
        try:
            tags = widget.tag_names()
        except Exception:
            tags = ()
        for tag in tags:
            for opt in ("foreground", "background"):
                try:
                    cur = str(widget.tag_cget(tag, opt)).lower()
                except Exception:
                    continue
                new_val = color_map.get(cur)
                if new_val is not None:
                    try:
                        widget.tag_configure(tag, **{opt: new_val})
                    except Exception:
                        pass
    elif isinstance(widget, ttk.Combobox):
        try:
            pd_ = widget.tk.call("ttk::combobox::PopdownWindow", str(widget))
            widget.tk.call(f"{pd_}.f.l", "configure",
                           "-background", PANEL_ALT, "-foreground", TEXT,
                           "-selectbackground", ACCENT_DARK, "-selectforeground", ACCENT_TEXT)
        except Exception:
            pass

    try:
        children = widget.winfo_children()
    except Exception:
        children = []
    for child in children:
        _retheme_widget_tree(child, color_map)


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("📊 Data Tools Suite - Advanced Data Analysis & Visualization")
        self.geometry("1200x900")
        self.configure(bg=BG)
        self.minsize(1100, 700)

        sw_, sh_ = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{int(sw_ * 0.94)}x{int(sh_ * 0.90)}")
        self.center_window()
        self._build_ui()
        try:
            self.state("zoomed")            # open maximised (Windows)
        except tk.TclError:
            try:
                self.attributes("-zoomed", True)   # Linux
            except tk.TclError:
                pass

        self.theme_btn = tk.Label(self._help_holder, text="☀️ Light mode", bg=PANEL, fg=TEXT,
                                  font=FONT_BOLD, cursor="hand2", padx=6, pady=3,
                                  relief="flat", bd=0, highlightthickness=1,
                                  highlightbackground=BORDER)
        self.theme_btn.pack(side="left", padx=(0, 8), before=self._help_holder.winfo_children()[0])
        self.theme_btn.bind("<Button-1>", lambda e: self.toggle_theme())
        ToolTip(self.theme_btn, "Switch theme \u2014 nothing you're doing gets reset")

    def center_window(self):
        """Center the window on the screen."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def _build_ui(self):
        """Build the notebook and its tabs once, at startup."""
        build_shared_style(self)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        self.notebook = notebook

        sql_tab = BatteryImportTab(notebook)
        dta_sql_tab = DtaToSqlTab(notebook)
        data_processing_tab = DataProcessingTab(notebook)
        visualization_tab = VisualizationTab(notebook)
        search_tab = SearchTab(notebook)
        history_tab = HistoryTab(notebook)

        notebook.add(sql_tab, text=" Excel to SQL ")
        notebook.add(dta_sql_tab, text=" DTA \u2192 SQL ")
        notebook.add(data_processing_tab, text=" Data Processing ")
        notebook.add(visualization_tab, text=" 📊 Visualization ")
        notebook.add(search_tab, text=" 🔍 Search ")
        notebook.add(history_tab, text=" \U0001F4DC History ")

        data_processing_tab.viz_tab = visualization_tab
        data_processing_tab.main_notebook = notebook

        self._help_holder = install_help_button(notebook, {
            "import": sql_tab, "dta": dta_sql_tab, "process": data_processing_tab,
            "viz": visualization_tab, "search": search_tab, "history": history_tab})

        def _on_tab_changed(event):
            current = notebook.nametowidget(notebook.select())
            if current is visualization_tab:
                visualization_tab.refresh_available_data()
        notebook.bind("<<NotebookTabChanged>>", _on_tab_changed, add="+")

    def toggle_theme(self):
        """Flip between the light and dark themes IN PLACE: nothing is
        destroyed or rebuilt, so whatever you were doing in any tab (loaded
        data, selections, filters, open dialogs) is left exactly as it was.
        ttk-based widgets (the vast majority of the app) restyle themselves
        the moment their named styles are reconfigured; the handful of raw
        Tk widgets with a literal color are recolored by walking the widget
        tree and swapping old-theme colors for their new-theme equivalents.
        Graphs already on screen are redrawn automatically in the new theme."""
        old_mode = CURRENT_THEME
        new_mode = "dark" if old_mode == "light" else "light"
        color_map = _theme_color_map(old_mode, new_mode)

        apply_theme(new_mode)
        build_shared_style(self)
        _retheme_widget_tree(self, color_map)

        self.theme_btn.config(
            text="🌙 Dark mode" if new_mode == "light" else "☀️ Light mode",
            bg=PANEL, fg=TEXT)
        self.theme_btn.lift()
        self.update_idletasks()
        run_theme_redraw_hooks()


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()