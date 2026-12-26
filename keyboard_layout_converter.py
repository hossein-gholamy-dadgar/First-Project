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


def convert_text(source_text, *, extras=False):
    """تبدیل خودکار متن بر اساس زبان غالب ورودی و جایگاه کلیدها."""
    direction = detect_direction(source_text)
    mapping = english_to_persian if direction == "en_to_fa" else persian_to_english

    if extras:
        table = EXTRAS if direction == "en_to_fa" else EXTRAS_REVERSE
        mapping = {**mapping, **table}

    return "".join(mapping.get(character, character) for character in source_text)


def main():
    """اجرای نسخه خط فرمان برنامه با تشخیص خودکار جهت."""
    print("تبدیل خودکار چیدمان کیبورد")
    source_text = input("متن را وارد کنید: ")
    print("نتیجه:", convert_text(source_text))


if __name__ == "__main__":
    main()
