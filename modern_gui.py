"""Modern CustomTkinter desktop UI for the keyboard layout converter."""
from __future__ import annotations

import json
import sqlite3
import sys
import tkinter as tk
from datetime import datetime
from pathlib import Path
from typing import Any

import customtkinter as ctk

from keyboard_layout_converter import convert_text, detect_direction

APP_VERSION = "0.2.0"
FONT = "Vazirmatn"
THEMES = {
    "light": {
        "bg": "#F3F6FB", "surface": "#FFFFFF", "card": "#FFFFFF",
        "sidebar": "#17243A", "sidebar_hover": "#253752", "text": "#18243A",
        "muted": "#748198", "border": "#E4EAF2", "field": "#F7F9FC",
        "soft": "#EDF3FC", "accent": "#3478F6", "hover": "#2467DF",
        "on_accent": "#FFFFFF",
    },
    "dark": {
        "bg": "#0B1220", "surface": "#121D2E", "card": "#162338",
        "sidebar": "#080F1C", "sidebar_hover": "#1B2A40", "text": "#EAF0F8",
        "muted": "#9AAAC0", "border": "#293A52", "field": "#0E1929",
        "soft": "#20314A", "accent": "#6BA4FF", "hover": "#8AB7FF",
        "on_accent": "#081322",
    },
}
MODES = {
    "auto": "تشخیص خودکار",
    "en_to_fa": "انگلیسی به فارسی",
    "fa_to_en": "فارسی به انگلیسی",
}


class ConverterApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.base = Path(__file__).resolve().parent
        self.settings_path = self.base / "settings.json"
        self.database_path = self.base / "history.sqlite3"
        self.settings = self._load_settings()
        self.theme = self.settings["theme"]
        self.mode = self.settings["mode"]
        self.live = self.settings["live"]
        self.extras = self.settings["extras"]
        self.page = "home"
        self.source = ""
        self.palette = THEMES[self.theme]
        self.input_box = None
        self.output_box = None
        self.status = None
        self._window_anim_job = None
        self._transition_busy = False
        self._hover_jobs = {}
        self._hover_colors = {}
        self._live_job = None
        self._alpha_available = False
        self._init_database()

        try:
            self.attributes("-alpha", 0.0)
            self._alpha_available = True
        except tk.TclError:
            self._alpha_available = False

        ctk.set_appearance_mode(self.theme)
        ctk.set_default_color_theme("blue")
        self.title("مبدل چیدمان کیبورد | KeyConvert")
        self.geometry("1240x780")
        self.minsize(1040, 680)
        self.configure(fg_color=self.palette["bg"])
        self._build_layout()
        if self._alpha_available:
            self.after(35, lambda: self._animate_alpha(1.0, duration=220))
        self.bind_all("<Control-Return>", self._hotkey)
        if sys.platform == "win32":
            self.bind_all("<Control-KeyPress>", self._windows_shortcuts)

    def _load_settings(self) -> dict[str, Any]:
        data = {"theme": "light", "mode": "auto", "live": True, "extras": False}
        try:
            saved = json.loads(self.settings_path.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                data.update(saved)
        except (OSError, ValueError, TypeError):
            pass
        if data["theme"] not in THEMES:
            data["theme"] = "light"
        if data["mode"] not in MODES:
            data["mode"] = "auto"
        data["live"] = bool(data["live"])
        data["extras"] = bool(data["extras"])
        return data

    def _save_settings(self) -> None:
        self.settings = {
            "theme": self.theme, "mode": self.mode,
            "live": self.live, "extras": self.extras,
        }
        try:
            self.settings_path.write_text(
                json.dumps(self.settings, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError:
            self._set_status("ذخیره تنظیمات انجام نشد.")

    def _init_database(self) -> None:
        with sqlite3.connect(self.database_path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL, result TEXT NOT NULL,
                direction TEXT NOT NULL, created_at TEXT NOT NULL
            )""")

    def _save_history(self, source: str, result: str, direction: str) -> None:
        if not source.strip() or not result:
            return
        with sqlite3.connect(self.database_path) as db:
            db.execute(
                "INSERT INTO history(source,result,direction,created_at) VALUES(?,?,?,?)",
                (source, result, direction, datetime.now().isoformat(timespec="seconds")),
            )
            db.execute("DELETE FROM history WHERE id NOT IN (SELECT id FROM history ORDER BY id DESC LIMIT 100)")

    def _history(self, limit: int = 50) -> list[tuple[Any, ...]]:
        with sqlite3.connect(self.database_path) as db:
            return db.execute(
                "SELECT id,source,result,direction,created_at FROM history ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()

    def _build_layout(self) -> None:
        self._cancel_hover_animations()
        if self._live_job is not None:
            try:
                self.after_cancel(self._live_job)
            except tk.TclError:
                pass
            self._live_job = None
        p = self.palette = THEMES[self.theme]
        for child in self.winfo_children():
            child.destroy()
        self.configure(fg_color=p["bg"])

        sidebar = ctk.CTkFrame(self, width=228, corner_radius=0, fg_color=p["sidebar"])
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)
        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=17, pady=(25, 30))
        ctk.CTkLabel(brand, text="⌨", width=48, height=48, corner_radius=14,
                     fg_color=p["accent"], text_color="#FFFFFF",
                     font=("Segoe UI Symbol", 26, "bold")).pack(side="right", padx=(10, 0))
        ctk.CTkLabel(brand, text="KeyConvert\nمبدل چیدمان کیبورد", justify="right",
                     anchor="e", font=(FONT, 12, "bold"), text_color="#FFFFFF").pack(side="right")
        ctk.CTkLabel(sidebar, text="منوی اصلی", anchor="e", font=(FONT, 10),
                     text_color="#8FA0B8").pack(fill="x", padx=20, pady=(0, 9))
        self.nav = {}
        for key, icon, label in [
            ("home", "⌂", "داشبورد"), ("converter", "⇄", "مبدل متن"),
            ("history", "◷", "تاریخچه"), ("settings", "⚙", "تنظیمات"),
            ("about", "ⓘ", "درباره برنامه"),
        ]:
            normal = p["accent"] if key == self.page else p["sidebar"]
            hover = p["hover"] if key == self.page else p["sidebar_hover"]
            button = ctk.CTkButton(
                sidebar, text=f"{label}     {icon}", anchor="e", height=44,
                corner_radius=10, font=(FONT, 11), hover=False,
                fg_color=normal, hover_color=hover, text_color="#FFFFFF",
                command=lambda page=key: self._navigate(page),
            )
            button.pack(fill="x", padx=13, pady=4)
            self._bind_smooth_hover(button, normal, hover)
            self.nav[key] = button
        ctk.CTkFrame(sidebar, fg_color="transparent").pack(fill="both", expand=True)
        ctk.CTkLabel(sidebar, text=f"نسخه {APP_VERSION}", font=("Segoe UI", 10),
                     text_color="#A9B7CC").pack(pady=17)

        self.workspace = ctk.CTkFrame(self, fg_color=p["bg"], corner_radius=0)
        self.workspace.pack(side="left", fill="both", expand=True)
        top = ctk.CTkFrame(self.workspace, height=82, fg_color=p["surface"], corner_radius=0)
        top.pack(fill="x")
        top.pack_propagate(False)
        self.heading = ctk.CTkLabel(top, text="", anchor="e", justify="right",
                                    font=(FONT, 17, "bold"), text_color=p["text"])
        self.heading.pack(side="right", padx=26, pady=23)
        theme_button = ctk.CTkButton(
            top, text="☼  تغییر پوسته", width=130, height=36,
            fg_color=p["soft"], hover_color=p["border"], text_color=p["text"],
            font=(FONT, 10), hover=False, command=self._toggle_theme,
        )
        theme_button.pack(side="left", padx=24)
        self._bind_smooth_hover(theme_button, p["soft"], p["border"])
        self.page_host = ctk.CTkFrame(self.workspace, fg_color=p["bg"], corner_radius=0)
        self.page_host.pack(fill="both", expand=True, padx=25, pady=20)
        self._render_page()

    @staticmethod
    def _mix_color(start: str, end: str, amount: float) -> str:
        """Interpolate two #RRGGBB colors for a lightweight hover transition."""
        amount = max(0.0, min(1.0, amount))
        a = tuple(int(start[i:i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(end[i:i + 2], 16) for i in (1, 3, 5))
        channels = tuple(round(x + (y - x) * amount) for x, y in zip(a, b))
        return "#{:02X}{:02X}{:02X}".format(*channels)

    def _cancel_hover_animations(self) -> None:
        for job in list(self._hover_jobs.values()):
            try:
                self.after_cancel(job)
            except tk.TclError:
                pass
        self._hover_jobs.clear()
        self._hover_colors.clear()

    def _bind_smooth_hover(self, widget: Any, normal: str, hover: str) -> None:
        self._hover_colors[widget] = normal
        widget.bind(
            "<Enter>",
            lambda _event, w=widget, target=hover: self._animate_widget_color(w, target),
            add="+",
        )
        widget.bind(
            "<Leave>",
            lambda _event, w=widget, target=normal: self._animate_widget_color(w, target),
            add="+",
        )

    def _animate_widget_color(self, widget: Any, target: str) -> None:
        previous = self._hover_jobs.pop(widget, None)
        if previous is not None:
            try:
                self.after_cancel(previous)
            except tk.TclError:
                pass
        start = self._hover_colors.get(widget, target)
        steps = 7
        duration_ms = 126

        def frame(step: int = 0) -> None:
            progress = step / steps
            eased = 1 - (1 - progress) ** 3
            color = self._mix_color(start, target, eased)
            try:
                widget.configure(fg_color=color)
            except tk.TclError:
                self._hover_jobs.pop(widget, None)
                self._hover_colors.pop(widget, None)
                return
            self._hover_colors[widget] = color
            if step < steps:
                self._hover_jobs[widget] = self.after(
                    max(1, duration_ms // steps), lambda: frame(step + 1)
                )
            else:
                self._hover_jobs.pop(widget, None)
                self._hover_colors[widget] = target

        frame()

    def _animate_alpha(self, target: float, duration: int = 160,
                       on_complete: Any = None) -> None:
        if not self._alpha_available:
            if on_complete is not None:
                on_complete()
            return
        if self._window_anim_job is not None:
            try:
                self.after_cancel(self._window_anim_job)
            except tk.TclError:
                pass
            self._window_anim_job = None
        try:
            start = float(self.attributes("-alpha"))
        except (tk.TclError, ValueError):
            self._alpha_available = False
            if on_complete is not None:
                on_complete()
            return

        steps = max(1, duration // 16)

        def frame(step: int = 0) -> None:
            progress = step / steps
            eased = 1 - (1 - progress) ** 3
            alpha = start + (target - start) * eased
            try:
                self.attributes("-alpha", alpha)
            except tk.TclError:
                self._alpha_available = False
                self._window_anim_job = None
                if on_complete is not None:
                    on_complete()
                return
            if step < steps:
                self._window_anim_job = self.after(
                    max(1, duration // steps), lambda: frame(step + 1)
                )
            else:
                self._window_anim_job = None
                if on_complete is not None:
                    on_complete()

        frame()

    def _run_transition(self, callback: Any) -> None:
        if self._transition_busy:
            return
        self._transition_busy = True

        def rebuild() -> None:
            try:
                callback()
            finally:
                self._animate_alpha(
                    1.0, duration=145,
                    on_complete=lambda: setattr(self, "_transition_busy", False),
                )

        self._animate_alpha(0.94, duration=85, on_complete=rebuild)

    def _label(self, parent: Any, text: str, size: int = 12, bold: bool = False,
               color: str | None = None, **kwargs: Any) -> ctk.CTkLabel:
        return ctk.CTkLabel(parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
                            text_color=color or self.palette["text"], **kwargs)

    def _card(self, parent: Any, **kwargs: Any) -> ctk.CTkFrame:
        p = self.palette
        return ctk.CTkFrame(parent, fg_color=kwargs.pop("fg_color", p["card"]),
                            corner_radius=kwargs.pop("corner_radius", 15),
                            border_width=1, border_color=p["border"], **kwargs)

    def _button(self, parent: Any, text: str, command: Any, primary: bool = False,
                width: int = 120) -> ctk.CTkButton:
        p = self.palette
        normal = p["accent"] if primary else p["soft"]
        hover = p["hover"] if primary else p["border"]
        button = ctk.CTkButton(
            parent, text=text, command=command, width=width, height=39,
            corner_radius=10, font=(FONT, 10), hover=False,
            fg_color=normal, hover_color=hover,
            text_color=p["on_accent"] if primary else p["text"],
        )
        self._bind_smooth_hover(button, normal, hover)
        return button

    def _navigate(self, page: str) -> None:
        if page == self.page or self._transition_busy:
            return
        self._remember_source()
        self.page = page
        self._run_transition(self._build_layout)

    def _render_page(self) -> None:
        for child in self.page_host.winfo_children():
            child.destroy()
        self.input_box = None
        self.output_box = None
        self.status = None
        titles = {
            "home": "داشبورد  |  مرکز مدیریت مبدل",
            "converter": "مبدل متن  |  تبدیل بر اساس جایگاه کلیدها",
            "history": "تاریخچه تبدیل‌ها", "settings": "تنظیمات برنامه",
            "about": "درباره KeyConvert",
        }
        self.heading.configure(text=titles[self.page])
        self.input_box = self.output_box = self.status = None
        pages = {
            "home": self._home, "converter": self._converter,
            "history": self._history_page, "settings": self._settings_page,
            "about": self._about_page,
        }
        pages[self.page]()

    def _home(self) -> None:
        p = self.palette
        hero = self._card(self.page_host, fg_color=p["surface"])
        hero.pack(fill="x", pady=(4, 17))
        ctk.CTkLabel(hero, text="⌨", width=70, height=70, corner_radius=19,
                     fg_color=p["soft"], text_color=p["accent"],
                     font=("Segoe UI Symbol", 35)).pack(side="left", padx=25, pady=22)
        content = ctk.CTkFrame(hero, fg_color="transparent")
        content.pack(side="right", fill="x", expand=True, padx=25, pady=22)
        self._label(content, "سلام! متن اشتباه تایپ‌شده‌ات را اصلاح کن.", 20, True).pack(anchor="e")
        self._label(content, "تبدیل سریع فارسی و انگلیسی بدون ترجمه؛ فقط بر اساس جایگاه کلیدهای صفحه‌کلید.",
                    11, color=p["muted"], justify="right", wraplength=680).pack(anchor="e", pady=9)
        self._button(content, "شروع تبدیل  ←", lambda: self._navigate("converter"), True, 145).pack(anchor="e")

        count = len(self._history(100))
        stats = ctk.CTkFrame(self.page_host, fg_color="transparent")
        stats.pack(fill="x", pady=(0, 17))
        for title, value in [("تبدیل‌های ذخیره‌شده", str(count)), ("زبان‌های پشتیبانی‌شده", "۲"), ("روش تبدیل", "۳ حالت")]:
            card = self._card(stats)
            card.pack(side="right", fill="both", expand=True, padx=(0, 10))
            self._label(card, title, 10, color=p["muted"]).pack(anchor="e", padx=17, pady=(15, 5))
            self._label(card, value, 23, True, p["accent"]).pack(anchor="e", padx=17, pady=(0, 15))

        lower = ctk.CTkFrame(self.page_host, fg_color="transparent")
        lower.pack(fill="both", expand=True)
        quick = self._card(lower)
        quick.pack(side="right", fill="both", expand=True, padx=(0, 10))
        self._label(quick, "دسترسی سریع", 13, True).pack(anchor="e", padx=17, pady=15)
        for label, detail, page in [("مبدل متن", "پیش‌نمایش زنده و تبدیل دوطرفه", "converter"),
                                    ("تاریخچه", "بازیابی تبدیل‌های پیشین", "history"),
                                    ("تنظیمات", "مدیریت پوسته و رفتار برنامه", "settings")]:
            row = ctk.CTkFrame(quick, fg_color=p["field"], corner_radius=10)
            row.pack(fill="x", padx=14, pady=5)
            self._button(row, "باز کردن", lambda dest=page: self._navigate(dest), width=90).pack(side="left", padx=9, pady=8)
            text = ctk.CTkFrame(row, fg_color="transparent")
            text.pack(side="right", padx=12, pady=6)
            self._label(text, label, 11, True).pack(anchor="e")
            self._label(text, detail, 9, color=p["muted"]).pack(anchor="e")

        recent = self._card(lower, width=275)
        recent.pack(side="left", fill="both", padx=(10, 0))
        self._label(recent, "آخرین تبدیل‌ها", 13, True).pack(anchor="e", padx=15, pady=15)
        for item in self._history(4):
            self._label(recent, item[2][:35], 10).pack(anchor="e", padx=14, pady=5)

    def _converter(self) -> None:
        p = self.palette
        toolbar = self._card(self.page_host)
        toolbar.pack(fill="x", pady=(0, 12))
        self.mode_control = ctk.CTkSegmentedButton(
            toolbar, values=list(MODES.values()), command=self._mode_changed,
            selected_color=p["accent"], selected_hover_color=p["hover"],
            unselected_color=p["soft"], unselected_hover_color=p["border"],
            text_color=p["text"], font=(FONT, 10), height=35,
        )
        self.mode_control.pack(side="right", padx=14, pady=12)
        self.mode_control.set(MODES[self.mode])
        self.extra_switch = ctk.CTkSwitch(toolbar, text="اعداد و علائم", font=(FONT, 10),
                                          command=self._extras_changed)
        self.extra_switch.pack(side="left", padx=15)
        if self.extras:
            self.extra_switch.select()
        self.live_switch = ctk.CTkSwitch(toolbar, text="تبدیل آنی", font=(FONT, 10),
                                         command=self._live_changed)
        self.live_switch.pack(side="left", padx=10)
        if self.live:
            self.live_switch.select()

        editors = ctk.CTkFrame(self.page_host, fg_color="transparent")
        editors.pack(fill="both", expand=True)
        editors.grid_columnconfigure((0, 1), weight=1, uniform="editor")
        editors.grid_rowconfigure(0, weight=1)
        self.output_box, self.output_info = self._editor(editors, 0, "نتیجه تبدیل", True)
        self.input_box, self.input_info = self._editor(editors, 1, "متن ورودی", False)
        if self.source:
            self.input_box.insert("1.0", self.source)
            self._align(self.input_box, self.source)
        self.input_box.bind("<KeyRelease>", self._input_changed)
        self._update_output()

        actions = ctk.CTkFrame(self.page_host, fg_color="transparent")
        actions.pack(fill="x", pady=(12, 0))
        self._button(actions, "پاک کردن", self._clear, width=100).pack(side="right", padx=5)
        self._button(actions, "تعویض جهت ⇄", self._swap, width=115).pack(side="right", padx=5)
        self._button(actions, "کپی نتیجه", self._copy, width=105).pack(side="left", padx=5)
        self._button(actions, "تبدیل متن  ↵", self._convert, True, 135).pack(side="left")
        self.status = self._label(actions, "آماده", 10, color=p["muted"])
        self.status.pack(side="left", padx=13)

    def _editor(self, parent: Any, column: int, title: str, readonly: bool):
        p = self.palette
        card = self._card(parent)
        card.grid(row=0, column=column, sticky="nsew", padx=6)
        self._label(card, title, 13, True).pack(anchor="e", padx=15, pady=(14, 8))
        box = ctk.CTkTextbox(card, fg_color=p["field"], text_color=p["text"],
                             border_width=1, border_color=p["border"], corner_radius=10,
                             font=(FONT, 14), wrap="word", undo=True)
        box.pack(fill="both", expand=True, padx=13, pady=(0, 8))
        box.tag_config("rtl", justify="right")
        if readonly:
            box.configure(state="disabled")
        info = self._label(card, "۰ نویسه", 9, color=p["muted"])
        info.pack(anchor="e", padx=15, pady=(0, 10))
        return box, info

    def _direction(self, source: str) -> str:
        return detect_direction(source) if self.mode == "auto" else self.mode

    @staticmethod
    def _align(box: Any, text: str) -> None:
        box.tag_remove("rtl", "1.0", "end")
        if any("\u0600" <= ch <= "\u06ff" for ch in text):
            box.tag_add("rtl", "1.0", "end")

    def _update_output(self) -> str:
        if self.input_box is None or self.output_box is None:
            return ""
        source = self.input_box.get("1.0", "end-1c")
        self.source = source
        direction = self._direction(source)
        result = convert_text(source, direction, self.extras)
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        self.output_box.insert("1.0", result)
        self._align(self.output_box, result)
        self.output_box.configure(state="disabled")
        self.input_info.configure(text=f"{len(source)} نویسه")
        self.output_info.configure(text=f"{len(result)} نویسه")
        return result

    def _remember_source(self) -> None:
        if self.input_box is not None:
            self.source = self.input_box.get("1.0", "end-1c")

    def _input_changed(self, _event: Any = None) -> None:
        self._remember_source()
        if not self.live:
            return
        if self._live_job is not None:
            try:
                self.after_cancel(self._live_job)
            except tk.TclError:
                pass
        self._live_job = self.after(32, self._flush_live_update)

    def _flush_live_update(self) -> None:
        self._live_job = None
        self._update_output()

    def _mode_changed(self, label: str) -> None:
        self.mode = {value: key for key, value in MODES.items()}[label]
        self._save_settings()
        self._update_output()

    def _extras_changed(self) -> None:
        self.extras = bool(self.extra_switch.get())
        self._save_settings()
        self._update_output()

    def _live_changed(self) -> None:
        self.live = bool(self.live_switch.get())
        self._save_settings()
        if self.live:
            self._update_output()

    def _convert(self, _event: Any = None) -> str:
        if self.input_box is None:
            return "break"
        if self._live_job is not None:
            try:
                self.after_cancel(self._live_job)
            except tk.TclError:
                pass
            self._live_job = None
        source = self.input_box.get("1.0", "end-1c")
        if not source.strip():
            self._set_status("ابتدا متن را وارد کنید.")
            return "break"
        result = self._update_output()
        self._save_history(source, result, self._direction(source))
        self._set_status("تبدیل انجام شد.")
        return "break"

    def _copy(self) -> None:
        result = self._update_output()
        if not result:
            self._set_status("نتیجه‌ای برای کپی وجود ندارد.")
            return
        self.clipboard_clear()
        self.clipboard_append(result)
        self._save_history(self.source, result, self._direction(self.source))
        self._set_status("نتیجه کپی شد.")

    def _clear(self) -> None:
        if self.input_box is not None:
            self.input_box.delete("1.0", "end")
        self.source = ""
        self._update_output()
        self._set_status("متن‌ها پاک شدند.")

    def _swap(self) -> None:
        if self.input_box is None:
            return
        result = self._update_output()
        old = self._direction(self.source)
        self.mode = "fa_to_en" if old == "en_to_fa" else "en_to_fa"
        self.mode_control.set(MODES[self.mode])
        self.input_box.delete("1.0", "end")
        self.input_box.insert("1.0", result)
        self._align(self.input_box, result)
        self.source = result
        self._save_settings()
        self._update_output()

    def _history_page(self) -> None:
        p = self.palette
        rows = self._history(100)
        bar = ctk.CTkFrame(self.page_host, fg_color="transparent")
        bar.pack(fill="x", pady=(0, 10))
        self._label(bar, f"{len(rows)} تبدیل ذخیره‌شده", 10, color=p["muted"]).pack(side="right")
        self._button(bar, "حذف تاریخچه", self._clear_history, width=115).pack(side="left")
        scroll = ctk.CTkScrollableFrame(self.page_host, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        if not rows:
            self._label(scroll, "هنوز تبدیلی ذخیره نشده است.", 12, color=p["muted"]).pack(pady=35)
        for _id, source, result, direction, stamp in rows:
            card = self._card(scroll)
            card.pack(fill="x", pady=5)
            self._button(card, "بازیابی", lambda s=source, d=direction: self._restore(s, d), width=85).pack(side="left", padx=12, pady=12)
            detail = ctk.CTkFrame(card, fg_color="transparent")
            detail.pack(side="right", fill="x", expand=True, padx=12, pady=10)
            self._label(detail, result[:90], 11, True).pack(anchor="e")
            self._label(detail, f"ورودی: {source[:65]}   •   {stamp}", 9, color=p["muted"]).pack(anchor="e", pady=(4, 0))

    def _restore(self, source: str, direction: str) -> None:
        self.source = source
        if direction in MODES:
            self.mode = direction
            self._save_settings()
        self._navigate("converter")

    def _clear_history(self) -> None:
        with sqlite3.connect(self.database_path) as db:
            db.execute("DELETE FROM history")
        self._render_page()

    def _settings_page(self) -> None:
        p = self.palette
        theme = self._card(self.page_host)
        theme.pack(fill="x", pady=7)
        self._label(theme, "پوسته ظاهری", 14, True).pack(anchor="e", padx=18, pady=(17, 7))
        buttons = ctk.CTkFrame(theme, fg_color="transparent")
        buttons.pack(fill="x", padx=14, pady=(4, 16))
        self._button(buttons, "روشن", lambda: self._set_theme("light"), self.theme == "light", 95).pack(side="right", padx=4)
        self._button(buttons, "تاریک", lambda: self._set_theme("dark"), self.theme == "dark", 95).pack(side="right", padx=4)
        behavior = self._card(self.page_host)
        behavior.pack(fill="x", pady=7)
        self._label(behavior, "رفتار مبدل", 14, True).pack(anchor="e", padx=18, pady=(17, 12))
        live = ctk.CTkSwitch(behavior, text="تبدیل آنی هنگام تایپ", font=(FONT, 11), command=self._settings_live)
        live.pack(anchor="e", padx=20, pady=8)
        if self.live:
            live.select()
        extras = ctk.CTkSwitch(behavior, text="تبدیل اعداد و علائم پشتیبانی‌شده", font=(FONT, 11), command=self._settings_extras)
        extras.pack(anchor="e", padx=20, pady=(4, 17))
        if self.extras:
            extras.select()
        self._label(self.page_host, "تنظیمات به‌صورت خودکار در settings.json ذخیره می‌شوند.", 9, color=p["muted"]).pack(anchor="e", pady=8)

    def _settings_live(self) -> None:
        self.live = not self.live
        self._save_settings()

    def _settings_extras(self) -> None:
        self.extras = not self.extras
        self._save_settings()

    def _about_page(self) -> None:
        p = self.palette
        card = self._card(self.page_host)
        card.pack(fill="x", pady=12)
        ctk.CTkLabel(card, text="⌨", width=82, height=82, corner_radius=20,
                     fg_color=p["soft"], text_color=p["accent"],
                     font=("Segoe UI Symbol", 40)).pack(pady=(28, 12))
        self._label(card, "Persian Keyboard Layout Converter", 17, True).pack()
        self._label(card, f"نسخه {APP_VERSION}", 10, color=p["muted"]).pack(pady=8)
        self._label(card, "این نرم‌افزار مترجم نیست؛ متن را بر اساس جایگاه فیزیکی کلیدها بین چیدمان فارسی و انگلیسی تبدیل می‌کند.",
                    11, color=p["muted"], wraplength=720, justify="right").pack(padx=20, pady=(7, 28))

    def _set_status(self, text: str) -> None:
        if self.status is not None:
            self.status.configure(text=text)

    def _toggle_theme(self) -> None:
        self._set_theme("dark" if self.theme == "light" else "light")

    def _set_theme(self, theme: str) -> None:
        if theme == self.theme or self._transition_busy:
            return
        self._remember_source()
        self.theme = theme
        self._save_settings()
        ctk.set_appearance_mode(theme)
        self._run_transition(self._build_layout)

    def _hotkey(self, _event: Any = None) -> str:
        if self.page != "converter":
            self._navigate("converter")
            return "break"
        return self._convert()

    @staticmethod
    def _windows_shortcuts(event: Any) -> str | None:
        keys = {86: "<<Paste>>", 67: "<<Copy>>", 88: "<<Cut>>", 65: "<<SelectAll>>"}
        virtual = keys.get(getattr(event, "keycode", -1))
        if virtual and getattr(event, "widget", None) is not None:
            event.widget.event_generate(virtual)
            return "break"
        return None


def main() -> None:
    app = ConverterApp()
    app.mainloop()


if __name__ == "__main__":
    main()
