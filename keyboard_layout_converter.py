# Persian Keyboard Layout Converter
# تبدیل متن بر اساس جایگاه کلیدها در چیدمان فارسی و انگلیسی

english_to_persian = {
    "q": "ض", "w": "ص", "e": "ث", "r": "ق", "t": "ف",
    "y": "غ", "u": "ع", "i": "ه", "o": "خ", "p": "ح",
    "a": "ش", "s": "س", "d": "ی", "f": "ب", "g": "ل",
    "h": "ا", "j": "ت", "k": "ن", "l": "م",
    "z": "ظ", "x": "ط", "c": "ز", "v": "ر", "b": "ذ",
    "n": "د", "m": "ئ",
    "[": "ج", "]": "چ", ";": "ک", "'": "گ",
    ",": "و", "\\": "پ",
    "C": "ژ", "H": "آ"
}

# حروف بزرگ به همان حروف فارسی متناظر با کلید کوچک تبدیل می‌شوند.
for key in list(english_to_persian):
    if len(key) == 1 and "a" <= key <= "z":
        if key.upper() not in english_to_persian:
            english_to_persian[key.upper()] = english_to_persian[key]

# ساخت نگاشت معکوس از کلیدهای اصلی
persian_to_english = {}

for english_key, persian_character in english_to_persian.items():
    if not english_key.isupper() or english_key in ("C", "H"):
        persian_to_english[persian_character] = english_key


# اعداد و علامت سؤال (گزینه «علائم و اعداد Shift»)
EXTRAS = dict(zip("0123456789?", "۰۱۲۳۴۵۶۷۸۹؟"))
EXTRAS_REVERSE = {value: key for key, value in EXTRAS.items()}


def detect_direction(text):
    """تشخیص جهت تبدیل بر اساس تعداد حروف فارسی و انگلیسی."""
    persian = sum("\u0600" <= c <= "\u06ff" for c in text)
    latin = sum(c.isascii() and c.isalpha() for c in text)
    return "fa_to_en" if persian > latin else "en_to_fa"


def convert_text(source_text, direction, extras=False):
    """تبدیل متن بر اساس جایگاه کلیدها در چیدمان فارسی و انگلیسی.

    direction باید یکی از مقادیر en_to_fa یا fa_to_en باشد.
    """
    if direction == "en_to_fa":
        mapping = english_to_persian
    elif direction == "fa_to_en":
        mapping = persian_to_english
    else:
        raise ValueError("جهت تبدیل نامعتبر است.")

    if extras:
        table = EXTRAS if direction == "en_to_fa" else EXTRAS_REVERSE
        mapping = {**mapping, **table}

    return "".join(mapping.get(character, character) for character in source_text)


def main():
    """اجرای نسخه خط فرمان برنامه."""
    print("تبدیل چیدمان کیبورد")
    print("1) انگلیسی به فارسی")
    print("2) فارسی به انگلیسی")

    direction_choice = input("جهت تبدیل را انتخاب کنید (1 یا 2): ").strip()

    if direction_choice == "1":
        direction = "en_to_fa"
    elif direction_choice == "2":
        direction = "fa_to_en"
    else:
        print("انتخاب نامعتبر است. فقط عدد 1 یا 2 را وارد کنید.")
        return

    source_text = input("متن را وارد کنید: ")
    print("نتیجه:", convert_text(source_text, direction))


if __name__ == "__main__":
    main()
