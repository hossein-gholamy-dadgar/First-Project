# رابط گرافیکی Persian Keyboard Layout Converter
# این فایل از تابع تبدیل موجود در فایل اصلی استفاده می‌کند.

import tkinter as tk
from tkinter import ttk, messagebox

from keyboard_layout_converter import convert_text


class KeyboardConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("تبدیل چیدمان کیبورد")
        self.root.geometry("760x620")
        self.root.minsize(600, 500)

        self.font_name = "Segoe UI"
        self.setup_style()
        self.create_widgets()

        self.root.bind("<Control-Return>", lambda event: self.convert())

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#f4f6f8")
        style.configure(
            "Title.TLabel",
            background="#f4f6f8",
            foreground="#1f3a5f",
            font=(self.font_name, 19, "bold")
        )
        style.configure(
            "Subtitle.TLabel",
            background="#f4f6f8",
            foreground="#526477",
            font=(self.font_name, 10)
        )
        style.configure(
            "TLabel",
            background="#f4f6f8",
            font=(self.font_name, 11)
        )
        style.configure("TButton", font=(self.font_name, 10), padding=8)
        style.configure(
            "Accent.TButton",
            font=(self.font_name, 11, "bold"),
            padding=10
        )
        style.configure("TCombobox", font=(self.font_name, 10), padding=6)

    def create_widgets(self):
        container = ttk.Frame(self.root, padding=22)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="⌨️ تبدیل چیدمان کیبورد",
            style="Title.TLabel",
            anchor="center"
        ).pack(fill="x", pady=(0, 5))

        ttk.Label(
            container,
            text="تبدیل متن بین جایگاه کلیدهای فارسی و انگلیسی",
            style="Subtitle.TLabel",
            anchor="center"
        ).pack(fill="x", pady=(0, 20))

        ttk.Label(container, text="جهت تبدیل:").pack(anchor="e")

        self.direction_labels = {
            "انگلیسی به فارسی": "en_to_fa",
            "فارسی به انگلیسی": "fa_to_en"
        }
        self.direction = tk.StringVar(value="انگلیسی به فارسی")

        direction_box = ttk.Combobox(
            container,
            textvariable=self.direction,
            values=tuple(self.direction_labels.keys()),
            state="readonly",
            justify="center"
        )
        direction_box.pack(fill="x", pady=(5, 15))

        ttk.Label(container, text="متن ورودی:").pack(anchor="e")

        self.input_text = tk.Text(
            container,
            height=7,
            wrap="word",
            font=(self.font_name, 12),
            undo=True,
            padx=10,
            pady=10
        )
        self.input_text.pack(fill="both", expand=True, pady=(5, 12))

        buttons = ttk.Frame(container)
        buttons.pack(fill="x", pady=(0, 12))

        ttk.Button(
            buttons,
            text="تبدیل متن",
            style="Accent.TButton",
            command=self.convert
        ).pack(side="right", padx=(5, 0))

        ttk.Button(
            buttons,
            text="پاک کردن",
            command=self.clear
        ).pack(side="right", padx=5)

        ttk.Button(
            buttons,
            text="کپی نتیجه",
            command=self.copy_result
        ).pack(side="left", padx=(0, 5))

        ttk.Label(container, text="نتیجه:").pack(anchor="e")

        self.output_text = tk.Text(
            container,
            height=7,
            wrap="word",
            font=(self.font_name, 12),
            padx=10,
            pady=10
        )
        self.output_text.pack(fill="both", expand=True, pady=(5, 0))

        self.status = tk.StringVar(value="آماده")
        ttk.Label(
            container,
            textvariable=self.status,
            style="Subtitle.TLabel",
            anchor="e"
        ).pack(fill="x", pady=(10, 0))

    def convert(self):
        source_text = self.input_text.get("1.0", "end-1c")
        direction_label = self.direction.get()
        direction = self.direction_labels[direction_label]

        if not source_text:
            messagebox.showinfo("متن ورودی", "ابتدا متنی وارد کنید.")
            self.input_text.focus_set()
            return

        try:
            result = convert_text(source_text, direction)
        except ValueError as error:
            messagebox.showerror("خطا", str(error))
            return

        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", result)
        self.status.set("تبدیل با موفقیت انجام شد.")

    def clear(self):
        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")
        self.status.set("متن‌ها پاک شدند.")
        self.input_text.focus_set()

    def copy_result(self):
        result = self.output_text.get("1.0", "end-1c")
        if not result:
            messagebox.showinfo("کپی نتیجه", "هنوز نتیجه‌ای برای کپی وجود ندارد.")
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
