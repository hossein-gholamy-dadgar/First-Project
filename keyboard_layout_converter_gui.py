# رابط گرافیکی Persian Keyboard Layout Converter
# این فایل از تابع تبدیل موجود در فایل اصلی استفاده می‌کند.

import tkinter as tk
from tkinter import messagebox

from keyboard_layout_converter import convert_text


class KeyboardConverterApp:
    BG = "#F3F5F8"
    WHITE = "#FFFFFF"
    PRIMARY = "#1F3A5F"
    PRIMARY_HOVER = "#294D78"
    ACCENT = "#B4880B"
    TEXT = "#202B38"
    MUTED = "#718096"
    BORDER = "#E1E7EF"
    INPUT_BG = "#FBFCFE"
    SOFT = "#EDF2F7"
    FONT = "Segoe UI"

    def __init__(self, root):
        self.root = root
        self.root.title("تبدیل چیدمان کیبورد")
        self.root.geometry("920x710")
        self.root.minsize(760, 620)
        self.root.configure(bg=self.BG)

        self.direction = tk.StringVar(value="en_to_fa")
        self.direction_buttons = {}

        self.create_widgets()
        self.update_direction_buttons()
        self.root.bind("<Control-Return>", self.convert)

    def create_widgets(self):
        shell = tk.Frame(self.root, bg=self.BG)
        shell.pack(fill="both", expand=True, padx=28, pady=24)

        self.create_header(shell)
        self.create_direction_selector(shell)
        self.create_editors(shell)
        self.create_actions(shell)
        self.create_status(shell)

    def create_header(self, parent):
        header = tk.Frame(parent, bg=self.BG)
        header.pack(fill="x", pady=(0, 20))

        logo = tk.Label(
            header,
            text="⌨",
            font=("Segoe UI Symbol", 25),
            bg=self.PRIMARY,
            fg=self.WHITE,
            width=3,
            height=1
        )
        logo.pack(side="right", padx=(14, 0))

        title_area = tk.Frame(header, bg=self.BG)
        title_area.pack(side="right", fill="y")

        tk.Label(
            title_area,
            text="تبدیل چیدمان کیبورد",
            font=(self.FONT, 19, "bold"),
            bg=self.BG,
            fg=self.PRIMARY,
            anchor="e"
        ).pack(anchor="e")

        tk.Label(
            title_area,
            text="تبدیل متن بر اساس جایگاه کلیدهای فارسی و انگلیسی",
            font=(self.FONT, 10),
            bg=self.BG,
            fg=self.MUTED,
            anchor="e"
        ).pack(anchor="e", pady=(4, 0))

        tk.Label(
            header,
            text="نسخه دسکتاپ",
            font=(self.FONT, 9, "bold"),
            bg="#F5EEDC",
            fg="#80600B",
            padx=12,
            pady=6
        ).pack(side="left", anchor="n")

    def create_direction_selector(self, parent):
        card = tk.Frame(
            parent,
            bg=self.WHITE,
            padx=18,
            pady=14,
            highlightthickness=1,
            highlightbackground=self.BORDER
        )
        card.pack(fill="x", pady=(0, 16))

        tk.Label(
            card,
            text="جهت تبدیل را انتخاب کنید",
            font=(self.FONT, 10, "bold"),
            bg=self.WHITE,
            fg=self.TEXT,
            anchor="e"
        ).pack(anchor="e", pady=(0, 10))

        options = tk.Frame(card, bg=self.WHITE)
        options.pack(fill="x")

        self.direction_buttons["en_to_fa"] = tk.Button(
            options,
            text="English  ←  فارسی",
            command=lambda: self.set_direction("en_to_fa"),
            font=(self.FONT, 10, "bold"),
            relief="flat",
            bd=0,
            padx=16,
            pady=10,
            cursor="hand2"
        )
        self.direction_buttons["en_to_fa"].pack(
            side="right",
            fill="x",
            expand=True,
            padx=(4, 8)
        )

        self.direction_buttons["fa_to_en"] = tk.Button(
            options,
            text="فارسی  ←  English",
            command=lambda: self.set_direction("fa_to_en"),
            font=(self.FONT, 10, "bold"),
            relief="flat",
            bd=0,
            padx=16,
            pady=10,
            cursor="hand2"
        )
        self.direction_buttons["fa_to_en"].pack(
            side="right",
            fill="x",
            expand=True,
            padx=(8, 4)
        )

    def create_editors(self, parent):
        editors = tk.Frame(parent, bg=self.BG)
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
        panel = tk.Frame(
            parent,
            bg=self.WHITE,
            padx=14,
            pady=14,
            highlightthickness=1,
            highlightbackground=self.BORDER
        )
        panel.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=(8, 8),
            pady=2
        )

        heading = tk.Frame(panel, bg=self.WHITE)
        heading.pack(fill="x", pady=(0, 10))

        tk.Label(
            heading,
            text=title,
            font=(self.FONT, 11, "bold"),
            bg=self.WHITE,
            fg=self.TEXT,
            anchor="e"
        ).pack(anchor="e")

        tk.Label(
            heading,
            text=subtitle,
            font=(self.FONT, 8),
            bg=self.WHITE,
            fg=self.MUTED,
            anchor="e"
        ).pack(anchor="e", pady=(3, 0))

        editor_frame = tk.Frame(
            panel,
            bg=self.INPUT_BG,
            highlightthickness=1,
            highlightbackground=self.BORDER
        )
        editor_frame.pack(fill="both", expand=True)

        text_widget = tk.Text(
            editor_frame,
            font=(self.FONT, 12),
            bg=self.INPUT_BG,
            fg=self.TEXT,
            insertbackground=self.PRIMARY,
            selectbackground="#C9D8EA",
            selectforeground=self.TEXT,
            wrap="word",
            relief="flat",
            bd=0,
            padx=12,
            pady=12,
            undo=not read_only,
            spacing1=3,
            spacing3=3
        )
        text_widget.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(4, 0),
            pady=4
        )

        scrollbar = tk.Scrollbar(
            editor_frame,
            command=text_widget.yview,
            relief="flat",
            bd=0,
            width=10
        )
        scrollbar.pack(side="left", fill="y", padx=(3, 0), pady=4)
        text_widget.configure(yscrollcommand=scrollbar.set)

        if read_only:
            text_widget.configure(state="disabled")

        return text_widget

    def create_actions(self, parent):
        actions = tk.Frame(parent, bg=self.BG)
        actions.pack(fill="x", pady=(16, 10))

        self.make_button(
            actions,
            text="تبدیل متن",
            command=self.convert,
            primary=True
        ).pack(side="right", padx=(0, 8))

        self.make_button(
            actions,
            text="کپی نتیجه",
            command=self.copy_result
        ).pack(side="right", padx=4)

        self.make_button(
            actions,
            text="پاک کردن",
            command=self.clear
        ).pack(side="left", padx=(4, 0))

    def make_button(self, parent, text, command, primary=False):
        if primary:
            background = self.PRIMARY
            foreground = self.WHITE
            active_background = self.PRIMARY_HOVER
        else:
            background = self.SOFT
            foreground = self.PRIMARY
            active_background = "#DFE7F0"

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=(self.FONT, 10, "bold" if primary else "normal"),
            bg=background,
            fg=foreground,
            activebackground=active_background,
            activeforeground=foreground,
            relief="flat",
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2"
        )

    def create_status(self, parent):
        footer = tk.Frame(parent, bg=self.BG)
        footer.pack(fill="x", pady=(2, 0))

        self.status = tk.StringVar(value="آماده")
        tk.Label(
            footer,
            textvariable=self.status,
            font=(self.FONT, 9),
            bg=self.BG,
            fg=self.MUTED,
            anchor="e"
        ).pack(side="right")

        tk.Label(
            footer,
            text="Ctrl + Enter  |  تبدیل سریع",
            font=(self.FONT, 8),
            bg=self.BG,
            fg=self.MUTED,
            anchor="w"
        ).pack(side="left")

    def set_direction(self, direction):
        self.direction.set(direction)
        self.update_direction_buttons()
        self.status.set("جهت تبدیل تغییر کرد.")

    def update_direction_buttons(self):
        for direction, button in self.direction_buttons.items():
            selected = direction == self.direction.get()
            button.configure(
                bg=self.PRIMARY if selected else self.SOFT,
                fg=self.WHITE if selected else self.PRIMARY,
                activebackground=(
                    self.PRIMARY_HOVER if selected else "#DFE7F0"
                ),
                activeforeground=self.WHITE if selected else self.PRIMARY
            )

    def set_output(self, value):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", value)
        self.output_text.configure(state="disabled")

    def convert(self, event=None):
        source_text = self.input_text.get("1.0", "end-1c")

        if not source_text.strip():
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
