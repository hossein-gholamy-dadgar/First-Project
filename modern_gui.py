"""Two-panel CustomTkinter interface for the keyboard layout converter."""
from __future__ import annotations

import json
import sqlite3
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
        "bg": "#EEF3F8", "surface": "#F8FAFC", "card": "#FFFFFF",
        "field": "#FFFFFF", "text": "#17212F", "muted": "#718096",
        "border": "#D8E0E8", "soft": "#E8EEF4", "accent": "#55B6A9",
        "hover": "#3DA294", "accent_soft": "#E0F5EF",
        "success": "#279B70", "success_soft": "#E2F5EB",
    },
    "dark": {
        "bg": "#0B0B11", "surface": "#15151D", "card": "#191922",
        "field": "#0D0D14", "text": "#F0F0F5", "muted": "#9A9AAA",
        "border": "#30303C", "soft": "#242431", "accent": "#42C5C9",
        "hover": "#60D8DB", "accent_soft": "#153437",
        "success": "#45C99A", "success_soft": "#17352D",
    },
}


class ConverterApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.base = Path(__file__).resolve().parent
        self.settings_path = self.base / "settings.json"
        self.database_path = self.base / "history.sqlite3"
        self.settings = self._load_settings()
        self.theme = self.settings["theme"]
        self.live = self.settings["live"]
        self.extras = self.settings["extras"]
        self.palette = THEMES[self.theme]
        self.source = ""
        self._job = None
        self.settings_window = None
        self.history_window = None
        self.history_list = None
        self.input_box = None
        self.output_box = None
        self._init_database()
        ctk.set_appearance_mode(self.theme)
        ctk.set_default_color_theme("blue")
        self.title("Persian Keyboard Layout Converter — تبدیل چیدمان کیبورد")
        self.geometry("1280x760")
        self.minsize(940, 640)
        self.configure(fg_color=self.palette["bg"])
        self._build()
        self.bind_all("<Control-Return>", self._hotkey)

    def _load_settings(self) -> dict[str, Any]:
        data = {"theme": "light", "live": True, "extras": False}
        try:
            saved = json.loads(self.settings_path.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                data.update(saved)
        except (OSError, ValueError, TypeError):
            pass
        if data.get("theme") not in THEMES:
            data["theme"] = "light"
        data["live"] = bool(data.get("live", True))
        data["extras"] = bool(data.get("extras", False))
        return data

    def _save_settings(self) -> None:
        self.settings = {"theme": self.theme, "live": self.live, "extras": self.extras}
        try:
            self.settings_path.write_text(
                json.dumps(self.settings, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError:
            self._status("ذخیره تنظیمات انجام نشد.")

    def _init_database(self) -> None:
        with sqlite3.connect(self.database_path) as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL, result TEXT NOT NULL,
                    direction TEXT NOT NULL, created_at TEXT NOT NULL
                )"""
            )

    def _history(self, limit: int = 100) -> list[tuple[Any, ...]]:
        with sqlite3.connect(self.database_path) as db:
            return db.execute(
                "SELECT id,source,result,direction,created_at FROM history "
                "ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()

    def _save_history(self, source: str, result: str) -> None:
        if not source.strip() or not result:
            return
        with sqlite3.connect(self.database_path) as db:
            db.execute(
                "INSERT INTO history(source,result,direction,created_at) VALUES(?,?,?,?)",
                (source, result, detect_direction(source),
                 datetime.now().isoformat(timespec="seconds")),
            )
            db.execute(
                "DELETE FROM history WHERE id NOT IN "
                "(SELECT id FROM history ORDER BY id DESC LIMIT 100)"
            )

    def _label(self, parent: Any, text: str, size: int = 11,
               bold: bool = False, color: str | None = None, **kwargs: Any):
        return ctk.CTkLabel(
            parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
            text_color=color or self.palette["text"], **kwargs
        )

    def _button(self, parent: Any, text: str, command: Any,
                primary: bool = False, width: int = 110):
        p = self.palette
        return ctk.CTkButton(
            parent, text=text, command=command, width=width, height=37,
            corner_radius=10, border_width=0 if primary else 1,
            border_color=p["border"],
            fg_color=p["accent"] if primary else p["surface"],
            hover_color=p["hover"] if primary else p["soft"],
            text_color="#071416" if primary else p["text"],
            font=(FONT, 10, "bold" if primary else "normal"),
        )

    def _build(self) -> None:
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None
        p = self.palette = THEMES[self.theme]
        self.configure(fg_color=p["bg"])
        for child in self.winfo_children():
            child.destroy()

        shell = ctk.CTkFrame(self, fg_color="transparent")
        shell.pack(fill="both", expand=True, padx=22, pady=17)
        shell.grid_columnconfigure(0, weight=1)
        shell.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(shell, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 17))
        header.grid_columnconfigure(1, weight=1)

        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.grid(row=0, column=0, sticky="w")
        self._button(
            controls, "☼  " + ("حالت تیره" if self.theme == "light" else "حالت روشن"),
            self._toggle_theme, width=125
        ).pack(side="left", padx=(0, 8))
        self._button(controls, "⚙  تنظیمات", self._open_settings, width=105).pack(
            side="left", padx=(0, 8)
        )
        self._label(
            controls, f"نسخه {APP_VERSION}", 9, color=p["muted"],
            fg_color=p["soft"], corner_radius=16, width=82, height=28,
        ).pack(side="left")

        auto = ctk.CTkFrame(
            header, fg_color=p["accent_soft"], corner_radius=22,
            border_width=1, border_color=p["border"],
        )
        auto.grid(row=0, column=1, sticky="")
        self._label(auto, "●  تشخیص خودکار فعال", 11, True, p["success"]).pack(
            padx=17, pady=9
        )

        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.grid(row=0, column=2, sticky="e")
        self._label(
            brand, "⌨", 25, True, p["accent"], fg_color=p["accent_soft"],
            corner_radius=12, width=48, height=48,
        ).pack(side="right", padx=(12, 0))
        title = ctk.CTkFrame(brand, fg_color="transparent")
        title.pack(side="right")
        self._label(title, "تبدیل چیدمان کیبورد", 19, True).pack(anchor="e")
        self._label(
            title, "تبدیل هوشمند متن بر اساس جایگاه کلیدها بین فارسی و انگلیسی",
            10, color=p["muted"],
        ).pack(anchor="e", pady=(3, 0))

        cards = ctk.CTkFrame(shell, fg_color="transparent")
        cards.grid(row=1, column=0, sticky="nsew")
        cards.grid_rowconfigure(0, weight=1)
        cards.grid_columnconfigure((0, 1), weight=1, uniform="editors")

        output_card = self._make_card(cards)
        output_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        input_card = self._make_card(cards)
        input_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self._build_output(output_card)
        self._build_input(input_card)

        footer = ctk.CTkFrame(
            shell, fg_color=p["surface"], corner_radius=13,
            border_width=1, border_color=p["border"],
        )
        footer.grid(row=2, column=0, sticky="ew", pady=(16, 0))
        left = ctk.CTkFrame(footer, fg_color="transparent")
        left.pack(side="left", padx=15, pady=10)
        self.status_label = self._label(
            left, "●  تشخیص خودکار فعال  •  تبدیل آنی فعال",
            9, color=p["muted"]
        )
        self.status_label.pack(side="left")
        self._label(left, "Ctrl + Enter", 9, color=p["muted"]).pack(
            side="left", padx=(12, 0)
        )
        actions = ctk.CTkFrame(footer, fg_color="transparent")
        actions.pack(side="right", padx=12, pady=8)
        self._button(actions, "◷  تاریخچه", self._open_history, width=105).pack(
            side="left", padx=4
        )
        self._button(actions, "▤  پاک کردن", self._clear, width=105).pack(
            side="left", padx=4
        )
        self._button(actions, "▢  کپی نتیجه", self._copy, True, 112).pack(
            side="left", padx=4
        )

        if self.source:
            self.input_box.insert("1.0", self.source)
            self._align(self.input_box, self.source)
        self._update_output()

    def _make_card(self, parent: Any):
        p = self.palette
        card = ctk.CTkFrame(
            parent, fg_color=p["card"], corner_radius=16,
            border_width=1, border_color=p["border"],
        )
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)
        return card

    def _build_output(self, card: Any) -> None:
        p = self.palette
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=17, pady=(15, 11))
        live = ctk.CTkFrame(header, fg_color="transparent")
        live.pack(side="left")
        self.live_switch = ctk.CTkSwitch(
            live, text="تبدیل آنی (Live)", font=(FONT, 10),
            progress_color=p["accent"], button_color=p["accent"],
            command=self._live_changed,
        )
        self.live_switch.pack(side="left")
        if self.live:
            self.live_switch.select()
        title = ctk.CTkFrame(header, fg_color="transparent")
        title.pack(side="right")
        self._label(title, "نتیجه تبدیل", 15, True).pack(anchor="e")
        self._label(title, "متن تبدیل‌شده بر اساس جایگاه کلیدها",
                    10, color=p["muted"]).pack(anchor="e", pady=(3, 0))

        self.output_box = ctk.CTkTextbox(
            card, fg_color=p["field"], text_color=p["text"],
            border_width=1, border_color=p["border"], corner_radius=11,
            font=(FONT, 15), wrap="word",
        )
        self.output_box.pack(fill="both", expand=True, padx=15, pady=(0, 8))
        self.output_box.tag_config("rtl", justify="right")
        self.output_box.configure(state="disabled")

        foot = ctk.CTkFrame(card, fg_color="transparent")
        foot.pack(fill="x", padx=16, pady=(3, 12))
        left = ctk.CTkFrame(foot, fg_color="transparent")
        left.pack(side="left")
        self._button(left, "کپی سریع  ▢", self._copy, width=96).pack(
            side="left", padx=(0, 8)
        )
        self._label(left, "✓  آماده کپی", 9, color=p["success"],
                    fg_color=p["success_soft"], corner_radius=15,
                    width=95, height=28).pack(side="left")
        self.output_count = self._label(foot, "۰ نویسه", 9, color=p["muted"])
        self.output_count.pack(side="right")

    def _build_input(self, card: Any) -> None:
        p = self.palette
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=17, pady=(15, 11))
        self.detect_badge = self._label(
            header, "●  منتظر متن ورودی", 9, color=p["muted"],
            fg_color=p["soft"], corner_radius=15, width=138, height=28,
        )
        self.detect_badge.pack(side="left")
        title = ctk.CTkFrame(header, fg_color="transparent")
        title.pack(side="right")
        self._label(title, "متن ورودی", 15, True).pack(anchor="e")
        self._label(title, "متن اشتباه تایپ‌شده را اینجا بنویسید",
                    10, color=p["muted"]).pack(anchor="e", pady=(3, 0))

        self.input_box = ctk.CTkTextbox(
            card, fg_color=p["field"], text_color=p["text"],
            border_width=1, border_color=p["border"], corner_radius=11,
            font=(FONT, 15), wrap="word", undo=True,
        )
        self.input_box.pack(fill="both", expand=True, padx=15, pady=(0, 8))
        self.input_box.tag_config("rtl", justify="right")
        self.input_box.bind("<KeyRelease>", self._input_changed)
        self.input_box.bind("<<Paste>>", self._input_changed, add="+")

        foot = ctk.CTkFrame(card, fg_color="transparent")
        foot.pack(fill="x", padx=16, pady=(3, 12))
        self.direction_detail = self._label(
            foot, "زبان ورودی: —", 9, color=p["accent"],
            fg_color=p["accent_soft"], corner_radius=15, width=270, height=28,
        )
        self.direction_detail.pack(side="left")
        self.input_count = self._label(foot, "۰ نویسه", 9, color=p["muted"])
        self.input_count.pack(side="right")

    @staticmethod
    def _align(box: Any, text: str) -> None:
        box.tag_remove("rtl", "1.0", "end")
        if any("\u0600" <= ch <= "\u06ff" for ch in text):
            box.tag_add("rtl", "1.0", "end")

    @staticmethod
    def _mix_color(start: str, end: str, amount: float) -> str:
        amount = max(0.0, min(1.0, amount))
        a = tuple(int(start[i:i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(end[i:i + 2], 16) for i in (1, 3, 5))
        return "#{:02X}{:02X}{:02X}".format(
            *(round(x + (y - x) * amount) for x, y in zip(a, b))
        )

    def _update_output(self) -> str:
        if self.input_box is None or self.output_box is None:
            return ""
        source = self.input_box.get("1.0", "end-1c")
        self.source = source
        result = convert_text(source, extras=self.extras)
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        if result:
            self.output_box.insert("1.0", result)
        self._align(self.output_box, result)
        self.output_box.configure(state="disabled")
        self._update_detection(source)
        self.output_count.configure(text=f"{len(result)} نویسه")
        return result

    def _update_detection(self, source: str) -> None:
        self.input_count.configure(text=f"{len(source)} نویسه")
        if source.strip():
            if detect_direction(source) == "fa_to_en":
                badge = "●  تشخیص فارسی"
                detail = "زبان: فارسی (FA)  ←  چیدمان مقصد: انگلیسی"
            else:
                badge = "●  تشخیص انگلیسی"
                detail = "زبان: انگلیسی (EN)  ←  چیدمان مقصد: فارسی"
            self.detect_badge.configure(
                text=badge, text_color=self.palette["success"]
            )
            self.direction_detail.configure(text=detail)
        else:
            self.detect_badge.configure(
                text="●  منتظر متن ورودی", text_color=self.palette["muted"]
            )
            self.direction_detail.configure(text="زبان ورودی: —")

    def _input_changed(self, _event: Any = None) -> None:
        self.source = self.input_box.get("1.0", "end-1c")
        self._align(self.input_box, self.source)
        self._update_detection(self.source)
        if not self.source.strip():
            if self._job is not None:
                try:
                    self.after_cancel(self._job)
                except tk.TclError:
                    pass
                self._job = None
            self._update_output()
            self._status("متن ورودی پاک شد.")
            return
        if self.live:
            if self._job is not None:
                try:
                    self.after_cancel(self._job)
                except tk.TclError:
                    pass
            self._job = self.after(35, self._flush_live)

    def _flush_live(self) -> None:
        self._job = None
        if self._update_output():
            self._status("تبدیل آنی موفقیت‌آمیز بود.")

    def _status(self, message: str) -> None:
        if getattr(self, "status_label", None) is not None:
            self.status_label.configure(text=f"●  {message}")

    def _live_changed(self) -> None:
        self.live = bool(self.live_switch.get())
        self._save_settings()
        if self.live:
            self._update_output()
            self._status("تبدیل آنی فعال شد.")
        else:
            self._status("پیش‌نمایش زنده غیرفعال است.")

    def _convert(self, _event: Any = None) -> str:
        source = self.input_box.get("1.0", "end-1c")
        if not source.strip():
            self._status("ابتدا متن را وارد کنید.")
            return "break"
        result = self._update_output()
        self._save_history(source, result)
        self._status("تبدیل انجام شد.")
        return "break"

    def _copy(self) -> None:
        result = self._update_output()
        if not result:
            self._status("نتیجه‌ای برای کپی وجود ندارد.")
            return
        self.clipboard_clear()
        self.clipboard_append(result)
        self._save_history(self.source, result)
        self._status("نتیجه کپی شد.")

    def _clear(self) -> None:
        self.input_box.delete("1.0", "end")
        self.input_box.focus_set()
        self.source = ""
        self._update_output()
        self._status("متن‌ها پاک شدند.")

    def _toggle_theme(self) -> None:
        self._set_theme("dark" if self.theme == "light" else "light")

    def _set_theme(self, theme: str) -> None:
        if theme not in THEMES or theme == self.theme:
            return
        self.source = self.input_box.get("1.0", "end-1c")
        self.theme = theme
        self._save_settings()
        if self.settings_window is not None:
            self.settings_window.destroy()
            self.settings_window = None
        ctk.set_appearance_mode(theme)
        self._build()

    def _open_settings(self) -> None:
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.lift()
            return
        p = self.palette
        win = ctk.CTkToplevel(self)
        self.settings_window = win
        win.title("تنظیمات")
        win.geometry("420x320")
        win.resizable(False, False)
        win.transient(self)
        panel = ctk.CTkFrame(win, fg_color=p["card"], corner_radius=14)
        panel.pack(fill="both", expand=True, padx=16, pady=16)
        self._label(panel, "تنظیمات برنامه", 17, True).pack(
            anchor="e", padx=18, pady=(18, 12)
        )
        theme_row = ctk.CTkFrame(panel, fg_color="transparent")
        theme_row.pack(fill="x", padx=14)
        self._button(theme_row, "روشن", lambda: self._set_theme("light"), width=95).pack(side="right", padx=4)
        self._button(theme_row, "تاریک", lambda: self._set_theme("dark"), width=95).pack(side="right", padx=4)
        live = ctk.CTkSwitch(
            panel, text="تبدیل آنی هنگام تایپ", font=(FONT, 11),
            command=self._settings_live_changed,
        )
        live.pack(anchor="e", padx=22, pady=(20, 8))
        if self.live:
            live.select()
        extras = ctk.CTkSwitch(
            panel, text="تبدیل اعداد و علائم پشتیبانی‌شده", font=(FONT, 11),
            command=self._settings_extras_changed,
        )
        extras.pack(anchor="e", padx=22, pady=8)
        if self.extras:
            extras.select()
        self.settings_live = live
        self.settings_extras = extras
        self._label(
            panel, "تشخیص زبان همیشه خودکار است و با تغییر زبان متن عوض می‌شود.",
            9, color=p["muted"],
        ).pack(anchor="e", padx=18, pady=14)
        win.protocol("WM_DELETE_WINDOW", self._close_settings)

    def _close_settings(self) -> None:
        if self.settings_window is not None:
            self.settings_window.destroy()
        self.settings_window = None

    def _settings_live_changed(self) -> None:
        self.live = bool(self.settings_live.get())
        self.live_switch.select() if self.live else self.live_switch.deselect()
        self._save_settings()
        self._update_output() if self.live else self._status("پیش‌نمایش زنده غیرفعال است.")

    def _settings_extras_changed(self) -> None:
        self.extras = bool(self.settings_extras.get())
        self._save_settings()
        self._update_output()

    def _open_history(self) -> None:
        if self.history_window is not None and self.history_window.winfo_exists():
            self.history_window.lift()
            self._render_history()
            return
        p = self.palette
        win = ctk.CTkToplevel(self)
        self.history_window = win
        win.title("تاریخچه تبدیل‌ها")
        win.geometry("740x520")
        win.transient(self)
        bar = ctk.CTkFrame(win, fg_color="transparent")
        bar.pack(fill="x", padx=16, pady=12)
        self._label(bar, "تاریخچه تبدیل‌ها", 17, True).pack(side="right")
        self._button(bar, "حذف همه", self._clear_history, width=90).pack(side="left")
        self.history_list = ctk.CTkScrollableFrame(win, fg_color="transparent")
        self.history_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        win.protocol("WM_DELETE_WINDOW", self._close_history)
        self._render_history()

    def _render_history(self) -> None:
        if self.history_list is None:
            return
        for child in self.history_list.winfo_children():
            child.destroy()
        rows = self._history()
        if not rows:
            self._label(
                self.history_list, "هنوز تبدیلی ذخیره نشده است.",
                12, color=self.palette["muted"],
            ).pack(pady=32)
            return
        for _id, source, result, _direction, stamp in rows:
            row = self._make_card(self.history_list)
            row.pack(fill="x", pady=5)
            self._button(
                row, "بازیابی", lambda value=source: self._restore(value), width=85
            ).pack(side="left", padx=10, pady=10)
            detail = ctk.CTkFrame(row, fg_color="transparent")
            detail.pack(side="right", fill="x", expand=True, padx=10, pady=8)
            self._label(detail, result[:90], 11, True).pack(anchor="e")
            self._label(
                detail, f"ورودی: {source[:70]}  •  {stamp}",
                9, color=self.palette["muted"],
            ).pack(anchor="e", pady=(3, 0))

    def _restore(self, source: str) -> None:
        self.source = source
        self.input_box.delete("1.0", "end")
        self.input_box.insert("1.0", source)
        self._align(self.input_box, source)
        self._update_output()
        self._close_history()
        self.input_box.focus_set()

    def _clear_history(self) -> None:
        with sqlite3.connect(self.database_path) as db:
            db.execute("DELETE FROM history")
        self._render_history()

    def _close_history(self) -> None:
        if self.history_window is not None:
            self.history_window.destroy()
        self.history_window = None
        self.history_list = None

    def _hotkey(self, _event: Any = None) -> str:
        return self._convert()


def main() -> None:
    ConverterApp().mainloop()


if __name__ == "__main__":
    main()
