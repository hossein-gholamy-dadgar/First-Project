# رابط گرافیکی Persian Keyboard Layout Converter
import json
import sys
import tkinter as tk
from pathlib import Path

from keyboard_layout_converter import convert_text, detect_direction

FONT = "Segoe UI"
THEMES = {
    "dark": dict(bg="#121216", bar="#1f2025", card="#202126", field="#17181c",
                 text="#f2f2f4", muted="#a0a2aa", border="#3a3c44",
                 soft="#2b2d34", accent="#00c8f0", on_accent="#06222a"),
    "light": dict(bg="#f4f4f4", bar="#f4f4f4", card="#fafafa", field="#ffffff",
                  text="#1d1f22", muted="#666a70", border="#dcdcdc",
                  soft="#ebebeb", accent="#4a5a66", on_accent="#ffffff"),
}


def fa(number):
    return str(number).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


class KeyboardConverterApp:
    def __init__(self, root):
        self.root = root
        root.title("تبدیل چیدمان کیبورد - Persian Keyboard Layout Converter")
        root.geometry("1100x660")
        root.minsize(1000, 560)
        self.settings_file = Path(__file__).with_name("settings.json")
        self.theme = self.load_theme()
        self.mode = tk.StringVar(value="en_to_fa")
        self.live = tk.BooleanVar(value=True)
        self.extras = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="آماده")
        self.history = []
        self.shell = None
        self.build()
        if sys.platform == "win32":
            root.bind_all("<Control-KeyPress>", self.fix_shortcuts)

    # ---------- تنظیمات ----------
    def load_theme(self):
        try:
            name = json.loads(self.settings_file.read_text("utf-8"))["theme"]
            return name if name in THEMES else "light"
        except (OSError, ValueError, KeyError, TypeError):
            return "light"

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        try:
            self.settings_file.write_text(json.dumps({"theme": self.theme}), "utf-8")
        except OSError:
            self.status.set("ذخیره پوسته ممکن نشد.")
        text = self.input.get("1.0", "end-1c")
        self.build(text)

    # ---------- اجزای مشترک ----------
    def label(self, parent, text="", size=10, muted=False, bold=False, **kw):
        return tk.Label(parent, text=text, bg=parent["bg"],
                        fg=self.c["muted" if muted else "text"],
                        font=(FONT, size, "bold" if bold else "normal"), **kw)

    def button(self, parent, text, command, primary=False):
        bg = self.c["accent" if primary else "soft"]
        fg = self.c["on_accent" if primary else "text"]
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                         activebackground=bg, activeforeground=fg, bd=0,
                         relief="flat", padx=16, pady=8, cursor="hand2",
                         font=(FONT, 10, "bold" if primary else "normal"))

    def check(self, parent, text, variable):
        return tk.Checkbutton(parent, text=text, variable=variable,
                              command=self.refresh, bg=parent["bg"],
                              fg=self.c["text"], selectcolor=self.c["field"],
                              activebackground=parent["bg"],
                              activeforeground=self.c["text"], font=(FONT, 10))

    # ---------- ساخت پنجره ----------
    def build(self, text=""):
        if self.shell:
            self.shell.destroy()
        self.c = c = THEMES[self.theme]
        self.root.configure(bg=c["bg"])
        self.shell = tk.Frame(self.root, bg=c["bg"])
        self.shell.pack(fill="both", expand=True)

        header = tk.Frame(self.shell, bg=c["bar"], padx=24, pady=14)
        header.pack(fill="x")
        self.label(header, "⌨", 26).pack(side="right", padx=(12, 0))
        titles = tk.Frame(header, bg=c["bar"])
        titles.pack(side="right")
        self.label(titles, "تبدیل چیدمان کیبورد", 17, bold=True).pack(anchor="e")
        self.label(titles, "تبدیل متن بر اساس جایگاه کلیدها", muted=True).pack(anchor="e")
        self.button(header, "⚙ تنظیمات", self.open_settings).pack(side="left")
        self.button(header, "☀ پوسته روشن" if c is THEMES["dark"] else "☾ پوسته تیره",
                    self.toggle_theme).pack(side="left", padx=8)

        # نوار انتخاب جهت
        tabs = tk.Frame(self.shell, bg=c["soft"], padx=4, pady=4)
        tabs.pack(pady=16)
        for value, title in (("en_to_fa", "انگلیسی به فارسی"),
                             ("fa_to_en", "فارسی به انگلیسی"),
                             ("auto", "✨ تشخیص خودکار")):
            tk.Radiobutton(tabs, text=title, value=value, variable=self.mode,
                           command=self.refresh, indicatoron=False, bd=0,
                           bg=c["soft"], fg=c["text"], selectcolor=c["accent"],
                           activebackground=c["border"], font=(FONT, 10),
                           activeforeground=c["text"], padx=14, pady=7
                           ).pack(side="right")
        self.button(tabs, "⇅ تعویض جهت", self.swap).pack(side="right")
        self.check(tabs, "علائم و اعداد Shift", self.extras).pack(side="right", padx=10)

        # نوار پایین (زودتر چیده می‌شود تا در پنجره کوچک پنهان نشود)
        footer = tk.Frame(self.shell, bg=c["bar"], padx=24, pady=12)
        footer.pack(side="bottom", fill="x")
        self.button(footer, "تبدیل سریع (Ctrl + Enter)", self.convert,
                    primary=True).pack(side="right")
        for title, command in (("⧉ کپی نتیجه", self.copy),
                               ("🗑 پاک کردن", self.clear),
                               ("↺ تاریخچه", self.show_history)):
            self.button(footer, title, command).pack(side="right", padx=(0, 10))
        self.label(footer, muted=True, textvariable=self.status).pack(side="left")

        panels = tk.Frame(self.shell, bg=c["bg"], padx=20)
        panels.pack(fill="both", expand=True, pady=(0, 16))
        panels.columnconfigure((0, 1), weight=1, uniform="p")
        panels.rowconfigure(0, weight=1)
        self.output, self.out_info, top = self.panel(
            panels, 0, "نتیجه تبدیل", "متن تبدیل‌شده بر اساس چیدمان کیبورد")
        self.input, self.in_info, top = self.panel(
            panels, 1, "متن ورودی", "متن اشتباه تایپ‌شده را اینجا بنویسید")
        self.check(top, "تبدیل آنی (Live)", self.live).pack(side="left")

        self.input.insert("1.0", text)
        self.input.edit_modified(False)
        self.input.bind("<<Modified>>", self.on_change)
        self.input.bind("<Control-Return>", self.convert)
        self.input.focus_set()
        self.refresh(force=True)

    def panel(self, parent, column, title, subtitle):
        c = self.c
        card = tk.Frame(parent, bg=c["card"], padx=16, pady=12,
                        highlightthickness=1, highlightbackground=c["border"])
        card.grid(row=0, column=column, sticky="nsew", padx=8)
        top = tk.Frame(card, bg=c["card"])
        top.pack(fill="x", pady=(0, 8))
        titles = tk.Frame(top, bg=c["card"])
        titles.pack(side="right")
        self.label(titles, title, 12, bold=True).pack(anchor="e")
        self.label(titles, subtitle, 9, muted=True).pack(anchor="e")
        info = self.label(card, size=9, muted=True, anchor="e")
        info.pack(side="bottom", fill="x", pady=(6, 0))
        box = tk.Text(card, width=1, height=1, wrap="word", font=(FONT, 13),
                      bg=c["field"], fg=c["text"], insertbackground=c["text"],
                      relief="flat", padx=12, pady=12, undo=True,
                      highlightthickness=1, highlightbackground=c["border"],
                      highlightcolor=c["accent"])
        box.tag_configure("rtl", justify="right")
        box.pack(fill="both", expand=True)
        return box, info, top

    # ---------- رفتار ----------
    def direction(self, text):
        mode = self.mode.get()
        return detect_direction(text) if mode == "auto" else mode

    def align(self, box):
        box.tag_remove("rtl", "1.0", "end")
        if detect_direction(box.get("1.0", "end-1c")) == "fa_to_en":
            box.tag_add("rtl", "1.0", "end")

    def on_change(self, event=None):
        if self.input.edit_modified():
            self.input.edit_modified(False)
            self.refresh()

    def refresh(self, force=False):
        source = self.input.get("1.0", "end-1c")
        direction = self.direction(source)
        language = "انگلیسی" if direction == "en_to_fa" else "فارسی"
        self.in_info.config(text=f"تعداد نویسه: {fa(len(source))}   |   زبان: {language}")
        self.align(self.input)
        # در حالت Live خاموش هم با خالی شدن ورودی، خروجی قبلی پاک می‌شود.
        if self.live.get() or force or not source.strip():
            self.show(convert_text(source, direction, self.extras.get()))

    def show(self, result):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", result)
        self.align(self.output)
        self.output.config(state="disabled")
        ready = "   |   ● آماده کپی" if result else ""
        self.out_info.config(text=f"تعداد نویسه: {fa(len(result))}{ready}")

    def result(self):
        return self.output.get("1.0", "end-1c")

    def remember(self):
        item = (self.input.get("1.0", "end-1c"), self.result())
        if item[1] and item not in self.history:
            self.history = [item] + self.history[:19]

    def convert(self, event=None):
        if not self.input.get("1.0", "end-1c").strip():
            self.show("")
            self.status.set("ابتدا متنی وارد کنید.")
        else:
            self.refresh(force=True)
            self.remember()
            self.status.set("✓ تبدیل با موفقیت انجام شد")
        return "break"

    def swap(self):
        self.refresh(force=True)  # وقتی تبدیل آنی خاموش است
        source, result = self.input.get("1.0", "end-1c"), self.result()
        old = self.direction(source)
        self.mode.set("fa_to_en" if old == "en_to_fa" else "en_to_fa")
        self.input.delete("1.0", "end")
        self.input.insert("1.0", result)
        self.refresh(force=True)

    def copy(self):
        self.refresh(force=True)  # وقتی تبدیل آنی خاموش است
        if not self.result():
            self.status.set("هنوز نتیجه‌ای برای کپی وجود ندارد.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(self.result())
        self.remember()
        self.status.set("✓ نتیجه کپی شد")

    def clear(self):
        self.input.delete("1.0", "end")
        self.show("")
        self.status.set("متن‌ها پاک شدند.")

    def fix_shortcuts(self, event):
        """کار کردن Ctrl+C/V/X/A وقتی کیبورد ویندوز روی فارسی است."""
        actions = {86: ("v", "<<Paste>>"), 67: ("c", "<<Copy>>"),
                   88: ("x", "<<Cut>>"), 65: ("a", "<<SelectAll>>")}
        if event.keycode in actions:
            letter, virtual = actions[event.keycode]
            if event.keysym.lower() != letter:
                event.widget.event_generate(virtual)
                return "break"

    # ---------- پنجره‌ها ----------
    def window(self, title, size):
        win = tk.Toplevel(self.shell, bg=self.c["bg"], padx=18, pady=18)
        win.title(title)
        win.geometry(size)
        win.transient(self.root)
        return win

    def open_settings(self):
        win = self.window("تنظیمات", "340x170")
        self.label(win, "تنظیمات", 14, bold=True).pack(anchor="e")
        self.check(win, "تبدیل آنی", self.live).pack(anchor="e", pady=6)
        self.button(win, "تغییر پوسته", self.toggle_theme).pack(anchor="e")

    def show_history(self):
        win = self.window("تاریخچه", "480x320")
        if not self.history:
            self.label(win, "تاریخچه خالی است. پس از تبدیل یا کپی، اینجا دیده می‌شود.",
                       wraplength=420).pack()
            return
        box = tk.Listbox(win, bg=self.c["field"], fg=self.c["text"],
                         font=(FONT, 11), justify="right", bd=0)
        box.pack(fill="both", expand=True)
        items = list(self.history)
        for _, result in items:
            box.insert("end", result.replace("\n", " ")[:60])

        def restore(event):
            if box.curselection():
                source = items[box.curselection()[0]][0]
                self.input.delete("1.0", "end")
                self.input.insert("1.0", source)
                self.input.edit_modified(False)
                self.refresh(force=True)
                win.destroy()

        box.bind("<Double-Button-1>", restore)


def main():
    root = tk.Tk()
    KeyboardConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
