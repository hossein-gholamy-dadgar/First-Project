# رابط گرافیکی Persian Keyboard Layout Converter
# این فایل از تابع تبدیل موجود در فایل اصلی استفاده می‌کند.

import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from keyboard_layout_converter import convert_text


class KeyboardConverterApp:
    FONT = "Segoe UI"

    THEMES = {
        "light": {
            "bg": "#F5F5F5",
            "surface": "#FFFFFF",
            "input": "#FFFFFF",
            "text": "#111111",
            "muted": "#555555",
            "border": "#D9D9D9",
            "soft": "#EDEDED",
            "primary": "#111111",
            "primary_text": "#FFFFFF",
            "primary_hover": "#333333",
            "secondary_text": "#111111",
            "secondary_hover": "#DCDCDC",
            "selection": "#D0D0D0",
            "selection_text": "#111111",
        },
        "dark": {
            "bg": "#0B0B0B",
            "surface": "#171717",
            "input": "#101010",
            "text": "#F5F5F5",
            "muted": "#B8B8B8",
            "border": "#3A3A3A",
            "soft": "#292929",
            "primary": "#FFFFFF",
            "primary_text": "#000000",
            "primary_hover": "#DDDDDD",
            "secondary_text": "#F5F5F5",
            "secondary_hover": "#404040",
            "selection": "#4A4A4A",
            "selection_text": "#FFFFFF",
        },
    }

    def __init__(self, root):
        self.root = root
        self.root.title("تبدیل چیدمان کیبورد")
        self.root.geometry("940x720")
        self.root.minsize(780, 640)

        self.settings_file = Path(__file__).with_name("settings.json")
        self.theme_name = self.load_theme()
        self.direction = tk.StringVar(value="en_to_fa")
        self.direction_buttons = {}
        self.main_theme_widgets = []
        self.settings_theme_widgets = []
        self.settings_window = None
        self.settings_theme_var = None

        self.create_widgets()
        self.apply_theme()

        self.root.bind("<Control-Return>", self.convert)

    def load_theme(self):
        """بازیابی پوسته ذخیره‌شده؛ در صورت نبود فایل، حالت روشن فعال است."""
        try:
            settings = json.loads(
                self.settings_file.read_text(encoding="utf-8")
            )
            theme = settings.get("theme")
            if theme in self.THEMES:
                return theme
        except (OSError, json.JSONDecodeError, AttributeError):
            pass

        return "light"

    def save_theme(self):
        """ذخیره انتخاب پوسته برای اجرای بعدی برنامه."""
        try:
            self.settings_file.write_text(
                json.dumps({"theme": self.theme_name}, ensure_ascii=False, indent=4),
                encoding="utf-8"
            )
            return True
        except OSError:
            return False

    def track(self, widget, role, settings=False):
        target = (
            self.settings_theme_widgets if settings
            else self.main_theme_widgets
        )
        target.append((widget, role))
        return widget

    def create_widgets(self):
        self.shell = self.track(
            tk.Frame(self.root),
            "background"
        )
        self.shell.pack(fill="both", expand=True, padx=28, pady=24)

        self.create_header(self.shell)
        self.create_direction_selector(self.shell)
        self.create_editors(self.shell)
        self.create_actions(self.shell)
        self.create_status(self.shell)

    def create_header(self, parent):
        header = self.track(tk.Frame(parent), "background")
        header.pack(fill="x", pady=(0, 20))

        logo = self.track(
            tk.Label(
                header,
                text="⌨",
                font=("Segoe UI Symbol", 25),
                width=3,
                height=1
            ),
            "logo"
        )
        logo.pack(side="right", padx=(14, 0))

        title_area = self.track(tk.Frame(header), "background")
        title_area.pack(side="right", fill="y")

        self.track(
            tk.Label(
                title_area,
                text="تبدیل چیدمان کیبورد",
                font=(self.FONT, 19, "bold"),
                anchor="e"
            ),
            "background_label"
        ).pack(anchor="e")

        self.track(
            tk.Label(
                title_area,
                text="تبدیل متن بر اساس جایگاه کلیدهای فارسی و انگلیسی",
                font=(self.FONT, 10),
                anchor="e"
            ),
            "background_muted_label"
        ).pack(anchor="e", pady=(4, 0))

        self.make_button(
            header,
            text="⚙ تنظیمات",
            command=self.open_settings,
            role="secondary_button",
            settings=False
        ).pack(side="left", anchor="n")

    def create_direction_selector(self, parent):
        card = self.track(
            tk.Frame(
                parent,
                padx=18,
                pady=14,
                highlightthickness=1
            ),
            "card"
        )
        card.pack(fill="x", pady=(0, 16))

        self.track(
            tk.Label(
                card,
                text="جهت تبدیل را انتخاب کنید",
                font=(self.FONT, 10, "bold"),
                anchor="e"
            ),
            "label"
        ).pack(anchor="e", pady=(0, 10))

        options = self.track(tk.Frame(card), "surface")
        options.pack(fill="x")

        self.direction_buttons["en_to_fa"] = self.make_button(
            options,
            text="انگلیسی به فارسی",
            command=lambda: self.set_direction("en_to_fa"),
            role="direction_button"
        )
        self.direction_buttons["en_to_fa"].pack(
            side="right",
            fill="x",
            expand=True,
            padx=(4, 8)
        )

        self.direction_buttons["fa_to_en"] = self.make_button(
            options,
            text="فارسی به انگلیسی",
            command=lambda: self.set_direction("fa_to_en"),
            role="direction_button"
        )
        self.direction_buttons["fa_to_en"].pack(
            side="right",
            fill="x",
            expand=True,
            padx=(8, 4)
        )

    def create_editors(self, parent):
        editors = self.track(tk.Frame(parent), "background")
        editors.pack(fill="both", expand=True)

        editors.grid_columnconfigure(0, weight=1, uniform="editors")
        editors.grid_columnconfigure(1, weight=1, uniform="editors")
        editors.grid_rowconfigure(0, weight=1)

        # در چیدمان فارسی، ورودی در سمت راست و نتیجه در سمت چپ قرار می‌گیرد.
        self.output_text = self.create_editor_panel(
            editors,
            title="نتیجه تبدیل",
            subtitle="متن تبدیل‌شده در این بخش نمایش داده می‌شود",
            row=0,
            column=0,
            read_only=True
        )

        self.input_text = self.create_editor_panel(
            editors,
            title="متن ورودی",
            subtitle="متنی را که می‌خواهید تبدیل شود وارد کنید",
            row=0,
            column=1,
            read_only=False
        )

    def create_editor_panel(
        self, parent, title, subtitle, row, column, read_only=False
    ):
        panel = self.track(
            tk.Frame(
                parent,
                padx=14,
                pady=14,
                highlightthickness=1
            ),
            "card"
        )
        panel.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=8,
            pady=2
        )

        heading = self.track(tk.Frame(panel), "surface")
        heading.pack(fill="x", pady=(0, 10))

        self.track(
            tk.Label(
                heading,
                text=title,
                font=(self.FONT, 11, "bold"),
                anchor="e"
            ),
            "label"
        ).pack(anchor="e")

        self.track(
            tk.Label(
                heading,
                text=subtitle,
                font=(self.FONT, 8),
                anchor="e"
            ),
            "muted_label"
        ).pack(anchor="e", pady=(3, 0))

        editor_frame = self.track(
            tk.Frame(panel, highlightthickness=1),
            "input_frame"
        )
        editor_frame.pack(fill="both", expand=True)

        text_widget = self.track(
            tk.Text(
                editor_frame,
                font=(self.FONT, 12),
                wrap="word",
                relief="flat",
                bd=0,
                padx=12,
                pady=12,
                undo=not read_only,
                spacing1=3,
                spacing3=3
            ),
            "text"
        )
        text_widget.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(4, 0),
            pady=4
        )

        scrollbar = self.track(
            tk.Scrollbar(
                editor_frame,
                command=text_widget.yview,
                relief="flat",
                bd=0,
                width=10
            ),
            "scrollbar"
        )
        scrollbar.pack(side="left", fill="y", padx=(3, 0), pady=4)
        text_widget.configure(yscrollcommand=scrollbar.set)

        if read_only:
            text_widget.configure(state="disabled")

        return text_widget

    def create_actions(self, parent):
        actions = self.track(tk.Frame(parent), "background")
        actions.pack(fill="x", pady=(16, 10))

        self.make_button(
            actions,
            text="تبدیل متن",
            command=self.convert,
            role="primary_button"
        ).pack(side="right", padx=(0, 8))

        self.make_button(
            actions,
            text="کپی نتیجه",
            command=self.copy_result,
            role="secondary_button"
        ).pack(side="right", padx=4)

        self.make_button(
            actions,
            text="پاک کردن",
            command=self.clear,
            role="secondary_button"
        ).pack(side="left", padx=(4, 0))

    def make_button(
        self, parent, text, command, role, settings=False
    ):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=(self.FONT, 10, "bold" if role == "primary_button" else "normal"),
            relief="flat",
            bd=0,
            padx=18,
            pady=10,
            cursor="hand2"
        )
        return self.track(button, role, settings=settings)

    def create_status(self, parent):
        footer = self.track(tk.Frame(parent), "background")
        footer.pack(fill="x", pady=(2, 0))

        self.status = tk.StringVar(value="آماده")
        self.track(
            tk.Label(
                footer,
                textvariable=self.status,
                font=(self.FONT, 9),
                anchor="e"
            ),
            "background_muted_label"
        ).pack(side="right")

        self.track(
            tk.Label(
                footer,
                text="Ctrl + Enter  |  تبدیل سریع",
                font=(self.FONT, 8),
                anchor="w"
            ),
            "background_muted_label"
        ).pack(side="left")

    def open_settings(self):
        if self.settings_window is not None:
            try:
                if self.settings_window.winfo_exists():
                    self.settings_window.lift()
                    self.settings_window.focus_force()
                    return
            except tk.TclError:
                pass

        self.settings_theme_widgets = []

        window = tk.Toplevel(self.root)
        self.settings_window = window
        self.track(window, "background", settings=True)
        window.title("تنظیمات")
        window.geometry("420x330")
        window.resizable(False, False)
        window.transient(self.root)
        window.protocol("WM_DELETE_WINDOW", self.close_settings)

        panel = self.track(
            tk.Frame(window, padx=24, pady=22),
            "background",
            settings=True
        )
        panel.pack(fill="both", expand=True)

        self.track(
            tk.Label(
                panel,
                text="تنظیمات ظاهری",
                font=(self.FONT, 16, "bold"),
                anchor="e"
            ),
            "background_label",
            settings=True
        ).pack(anchor="e")

        self.track(
            tk.Label(
                panel,
                text="رنگ‌بندی موردنظر خود را انتخاب کنید.",
                font=(self.FONT, 10),
                anchor="e"
            ),
            "background_muted_label",
            settings=True
        ).pack(anchor="e", pady=(6, 20))

        section = self.track(
            tk.Frame(panel, padx=14, pady=14, highlightthickness=1),
            "card",
            settings=True
        )
        section.pack(fill="x")

        self.track(
            tk.Label(
                section,
                text="پوسته برنامه",
                font=(self.FONT, 11, "bold"),
                anchor="e"
            ),
            "label",
            settings=True
        ).pack(anchor="e", pady=(0, 10))

        self.settings_theme_var = tk.StringVar(value=self.theme_name)

        self.light_radio = self.track(
            tk.Radiobutton(
                section,
                text="حالت روشن (سفید)",
                variable=self.settings_theme_var,
                value="light",
                command=lambda: self.change_theme("light"),
                indicatoron=False,
                font=(self.FONT, 10),
                relief="flat",
                bd=0,
                padx=12,
                pady=9,
                anchor="e",
                cursor="hand2"
            ),
            "settings_radio",
            settings=True
        )
        self.light_radio.pack(fill="x", pady=3)

        self.dark_radio = self.track(
            tk.Radiobutton(
                section,
                text="حالت تیره (مشکی)",
                variable=self.settings_theme_var,
                value="dark",
                command=lambda: self.change_theme("dark"),
                indicatoron=False,
                font=(self.FONT, 10),
                relief="flat",
                bd=0,
                padx=12,
                pady=9,
                anchor="e",
                cursor="hand2"
            ),
            "settings_radio",
            settings=True
        )
        self.dark_radio.pack(fill="x", pady=3)

        self.make_button(
            panel,
            text="بستن",
            command=self.close_settings,
            role="secondary_button",
            settings=True
        ).pack(anchor="w", pady=(16, 0))

        self.apply_theme()

    def close_settings(self):
        if self.settings_window is not None:
            try:
                self.settings_window.destroy()
            except tk.TclError:
                pass

        self.settings_window = None
        self.settings_theme_widgets = []
        self.settings_theme_var = None

    def change_theme(self, theme_name):
        if theme_name not in self.THEMES:
            return

        self.theme_name = theme_name
        self.apply_theme()

        if self.save_theme():
            self.status.set("تنظیمات ظاهری ذخیره شد.")
        else:
            self.status.set("ظاهر تغییر کرد، اما ذخیره تنظیمات ممکن نشد.")

    def apply_theme(self):
        colors = self.THEMES[self.theme_name]
        self.root.configure(bg=colors["bg"])

        for widget, role in (
            self.main_theme_widgets + self.settings_theme_widgets
        ):
            try:
                if role == "background":
                    widget.configure(bg=colors["bg"])
                elif role == "surface":
                    widget.configure(bg=colors["surface"])
                elif role == "card":
                    widget.configure(
                        bg=colors["surface"],
                        highlightbackground=colors["border"]
                    )
                elif role == "input_frame":
                    widget.configure(
                        bg=colors["input"],
                        highlightbackground=colors["border"]
                    )
                elif role == "label":
                    widget.configure(
                        bg=colors["surface"],
                        fg=colors["text"]
                    )
                elif role == "muted_label":
                    widget.configure(
                        bg=colors["surface"],
                        fg=colors["muted"]
                    )
                elif role == "background_label":
                    widget.configure(
                        bg=colors["bg"],
                        fg=colors["text"]
                    )
                elif role == "background_muted_label":
                    widget.configure(
                        bg=colors["bg"],
                        fg=colors["muted"]
                    )
                elif role == "logo":
                    widget.configure(
                        bg=colors["primary"],
                        fg=colors["primary_text"]
                    )
                elif role == "text":
                    widget.configure(
                        bg=colors["input"],
                        fg=colors["text"],
                        insertbackground=colors["text"],
                        selectbackground=colors["selection"],
                        selectforeground=colors["selection_text"]
                    )
                elif role == "scrollbar":
                    widget.configure(
                        bg=colors["soft"],
                        activebackground=colors["border"],
                        troughcolor=colors["surface"],
                        highlightbackground=colors["surface"]
                    )
                elif role == "primary_button":
                    widget.configure(
                        bg=colors["primary"],
                        fg=colors["primary_text"],
                        activebackground=colors["primary_hover"],
                        activeforeground=colors["primary_text"]
                    )
                elif role == "secondary_button":
                    widget.configure(
                        bg=colors["soft"],
                        fg=colors["secondary_text"],
                        activebackground=colors["secondary_hover"],
                        activeforeground=colors["secondary_text"]
                    )
                elif role == "direction_button":
                    selected = (
                        widget == self.direction_buttons.get(self.direction.get())
                    )
                    widget.configure(
                        bg=colors["primary"] if selected else colors["soft"],
                        fg=(
                            colors["primary_text"]
                            if selected else colors["secondary_text"]
                        ),
                        activebackground=(
                            colors["primary_hover"]
                            if selected else colors["secondary_hover"]
                        ),
                        activeforeground=(
                            colors["primary_text"]
                            if selected else colors["secondary_text"]
                        )
                    )
                elif role == "settings_radio":
                    selected = widget.cget("value") == self.theme_name
                    widget.configure(
                        bg=colors["primary"] if selected else colors["soft"],
                        fg=(
                            colors["primary_text"]
                            if selected else colors["secondary_text"]
                        ),
                        selectcolor=colors["soft"],
                        activebackground=(
                            colors["primary_hover"]
                            if selected else colors["secondary_hover"]
                        ),
                        activeforeground=(
                            colors["primary_text"]
                            if selected else colors["secondary_text"]
                        )
                    )
            except tk.TclError:
                # ویجت ممکن است همراه پنجره تنظیمات بسته شده باشد.
                continue

    def set_direction(self, direction):
        self.direction.set(direction)
        self.apply_theme()
        self.status.set("جهت تبدیل تغییر کرد.")

    def set_output(self, value):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", value)
        self.output_text.configure(state="disabled")

    def convert(self, event=None):
        source_text = self.input_text.get("1.0", "end-1c")

        if not source_text.strip():
            # از باقی ماندن نتیجه قبلی پس از خالی شدن ورودی جلوگیری می‌کنیم.
            self.set_output("")
            messagebox.showinfo(
                "متن ورودی",
                "ابتدا متنی وارد کنید.",
                parent=self.root
            )
            self.input_text.focus_set()
            return "break"

        try:
            result = convert_text(source_text, self.direction.get())
        except ValueError as error:
            messagebox.showerror("خطا", str(error), parent=self.root)
            return "break"

        self.set_output(result)
        self.status.set("تبدیل با موفقیت انجام شد.")
        return "break"

    def clear(self):
        self.input_text.delete("1.0", "end")
        self.set_output("")
        self.status.set("متن‌ها پاک شدند.")
        self.input_text.focus_set()

    def copy_result(self):
        result = self.output_text.get("1.0", "end-1c")

        if not result:
            messagebox.showinfo(
                "کپی نتیجه",
                "هنوز نتیجه‌ای برای کپی وجود ندارد.",
                parent=self.root
            )
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(result)
        self.root.update()
        self.status.set("نتیجه در کلیپ‌بورد کپی شد.")


def main():
    root = tk.Tk()
    KeyboardConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
