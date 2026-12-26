# ⌨️ Persian Keyboard Layout Converter

مبدل متن بین چیدمان کیبورد فارسی و انگلیسی؛ بدون ترجمه و فقط بر اساس جایگاه کلیدها.

## ✨ امکانات

- تشخیص خودکار جهت تبدیل بین فارسی و انگلیسی
- تغییر خودکار جهت در متن‌های ترکیبی، حتی وسط یک جمله
- رابط گرافیکی مدرن با CustomTkinter
- داشبورد، مبدل متن، تاریخچه، تنظیمات و صفحه درباره برنامه
- پوسته روشن و تاریک
- پیش‌نمایش زنده هنگام تایپ با کاهش پردازش‌های تکراری
- انیمیشن ورود، جابه‌جایی صفحات، تغییر پوسته و Hover دکمه‌ها
- تبدیل اختیاری اعداد و علائم پشتیبانی‌شده
- ذخیره تاریخچه با SQLite و ذخیره تنظیمات
- کپی خروجی و میانبر `Ctrl + Enter`

## 🧰 فناوری‌ها

- Python 3.10+
- CustomTkinter
- Pillow
- SQLite
- pytest

## 📦 نصب وابستگی‌ها

```bash
python -m pip install -r requirements.txt
```

برای اجرای آزمون‌ها:

```bash
python -m pip install pytest
```

## ▶️ اجرای برنامه

رابط گرافیکی اصلی:

```bash
python modern_gui.py
```

## 🧪 آزمون‌ها

```bash
python -m pytest -q
```

GitHub Actions با هر Push و Pull Request، فایل‌های Python را بررسی و آزمون‌های موتور تبدیل و رابط گرافیکی را اجرا می‌کند.

## 📁 ساختار فایل‌ها

```text
.
├── keyboard_layout_converter.py  # موتور مستقل تبدیل
├── modern_gui.py                 # رابط گرافیکی اصلی
├── requirements.txt              # وابستگی‌ها
├── tests/
│   └── test_converter.py
└── .github/workflows/
    └── tests.yml
```

فایل‌های محلی `settings.json` و `history.sqlite3` هنگام اجرای برنامه ساخته می‌شوند و نباید در Git ثبت شوند.

## 🔤 نمونه

```text
Input:  sghl
Output: سلام
```

این ابزار مترجم زبان نیست؛ حروف را از یک چیدمان صفحه‌کلید به چیدمان دیگر نگاشت می‌کند.
