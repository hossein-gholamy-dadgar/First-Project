# ⌨️ Persian Keyboard Layout Converter

مبدل متن بین چیدمان کیبورد فارسی و انگلیسی برای ویندوز؛ بدون ترجمه، فقط بر اساس جایگاه فیزیکی کلیدها.

## ✨ امکانات

- تبدیل دوطرفه فارسی و انگلیسی
- تشخیص خودکار جهت تبدیل
- رابط دسکتاپ مدرن با CustomTkinter
- داشبورد، مبدل متن، تاریخچه، تنظیمات و صفحه درباره برنامه
- پوسته روشن و تاریک
- پیش‌نمایش زنده هنگام تایپ
- تبدیل اعداد و علائم پشتیبانی‌شده به‌صورت اختیاری
- ذخیره تاریخچه با SQLite و ذخیره تنظیمات به‌صورت خودکار
- کپی خروجی، تعویض جهت تبدیل و میانبر `Ctrl + Enter`
- حفظ موتور تبدیل در ماژولی جدا از رابط گرافیکی

## 🧰 فناوری‌ها

- Python 3.10+
- CustomTkinter و Pillow
- SQLite
- pytest برای آزمون‌ها

## 📦 نصب وابستگی‌ها

```bash
python -m pip install -r requirements.txt
```

برای اجرای آزمون‌ها:

```bash
python -m pip install pytest
```

## ▶️ اجرای رابط مدرن

```bash
python modern_gui.py
```

نسخه قدیمی مبتنی بر Tkinter نیز برای مقایسه و سازگاری حفظ شده است:

```bash
python keyboard_layout_converter_gui.py
```

برای نمایش بهتر متن فارسی، نصب فونت Vazirmatn روی ویندوز توصیه می‌شود. در صورت نبود این فونت، سیستم از فونت جایگزین استفاده می‌کند.

## 🧪 آزمون‌ها

```bash
python -m pytest -q
```

GitHub Actions نیز هنگام Push به شاخه‌های `main` و `feature/**` و هنگام ایجاد Pull Request آزمون‌های تبدیل و بررسی نحوی فایل‌های Python را اجرا می‌کند.

## 📁 ساختار فایل‌ها

```text
.
├── keyboard_layout_converter.py       # موتور مستقل تبدیل
├── keyboard_layout_converter_gui.py   # رابط قدیمی Tkinter
├── modern_gui.py                      # رابط جدید CustomTkinter
├── requirements.txt                   # وابستگی‌های برنامه
├── tests/
│   └── test_converter.py
└── .github/workflows/
    └── tests.yml
```

فایل‌های `settings.json` و `history.sqlite3` هنگام اجرای برنامه ساخته می‌شوند و در Git ثبت نمی‌شوند.

## 🔤 نمونه

```text
Input:  sghl
Output: سلام
```

این ابزار مترجم زبان نیست؛ حروف را از یک چیدمان صفحه‌کلید به چیدمان دیگر نگاشت می‌کند.

## 🚧 وضعیت توسعه

رابط جدید در شاخه `feature/customtkinter-ui` آزمایش می‌شود و هنوز به شاخه اصلی ادغام نشده است.
