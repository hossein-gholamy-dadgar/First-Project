# ⌨️ Persian Keyboard Layout Converter

مبدل متن بین چیدمان کیبورد فارسی و انگلیسی؛ بدون ترجمه و فقط بر اساس جایگاه کلیدها.

## ✨ امکانات

- تبدیل دوطرفه فارسی و انگلیسی و تشخیص خودکار جهت
- رابط Tkinter با شش پوسته رنگی
- انتخاب‌گر متحرک جهت تبدیل و کلیدهای روشن/خاموش انیمیشنی
- محو شدن نرم پنجره و پنجره تنظیمات، Hover دکمه‌ها و اعلان شناور
- پشتیبانی از تبدیل آنی، اعداد و علائم Shift
- کپی خروجی، پاک کردن متن، جابه‌جایی جهت و تاریخچه نشست جاری
- نسخه جایگزین رابط با CustomTkinter در فایل modern_gui.py
- ذخیره پوسته انتخابی در settings.json

## 🧰 فناوری‌ها

- Python 3.10+
- Tkinter (همراه Python)
- CustomTkinter و Pillow برای رابط جایگزین
- pytest برای آزمون‌ها

## 📦 نصب وابستگی‌ها

برای اجرای رابط Tkinter اصلی، به نصب کتابخانه خارجی نیاز نیست.

برای رابط جایگزین CustomTkinter:

```bash
python -m pip install -r requirements.txt
```

برای اجرای آزمون‌ها:

```bash
python -m pip install pytest
```

## ▶️ اجرا

رابط Tkinter دارای انیمیشن:

```bash
python keyboard_layout_converter_gui.py
```

رابط جایگزین CustomTkinter:

```bash
python modern_gui.py
```

نسخه خط فرمان موتور تبدیل:

```bash
python keyboard_layout_converter.py
```

## 🧪 آزمون‌ها

```bash
python -m pytest -q
```

آزمون‌ها منطق تبدیل، ابزارهای انیمیشن و واردشدن ماژول‌های رابط را بررسی می‌کنند. برای بررسی تصویری پنجره‌ها باید برنامه در یک محیط گرافیکی اجرا شود.

## 📁 ساختار فایل‌ها

```text
.
├── keyboard_layout_converter.py       # موتور مستقل تبدیل
├── keyboard_layout_converter_gui.py   # رابط Tkinter اصلی
├── ui_effects.py                      # ابزارهای انیمیشن و اجزای متحرک
├── modern_gui.py                      # رابط جایگزین CustomTkinter
├── requirements.txt                   # وابستگی‌های رابط جایگزین
├── tests/
│   ├── test_converter.py
│   └── test_ui_effects.py
└── .github/workflows/
    └── tests.yml
```

تنظیمات در settings.json ذخیره می‌شوند. فایل‌های محلی و کش Python نباید به مخزن اضافه شوند.

## 🔤 نمونه

```text
Input:  sghl
Output: سلام
```

این ابزار مترجم زبان نیست؛ حروف را از یک چیدمان صفحه‌کلید به چیدمان دیگر نگاشت می‌کند.

## 🚧 وضعیت توسعه

رابط Tkinter و ابزارهای انیمیشن در حال نگهداری و بهبود هستند.