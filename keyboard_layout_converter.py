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


ARABIC_TO_PERSIAN = str.maketrans({"ي": "ی", "ك": "ک"})


def _normalize_source(text):
    """Normalize Arabic variants and all-uppercase Caps Lock input."""
    text = text.translate(ARABIC_TO_PERSIAN)
    latin = [ch for ch in text if ch.isascii() and ch.isalpha()]
    if latin and all(ch.isupper() for ch in latin):
        text = text.lower()
    return text


def _character_direction(character):
    """جهت تبدیل یک حرف را از نوع نوشتار آن تشخیص می‌دهد."""
    if "\u0600" <= character <= "\u06ff":
        return "fa_to_en"
    if character.isascii() and character.isalpha():
        return "en_to_fa"
    return None


def detect_direction(text):
    """جهت آخرین حرف فارسی یا لاتین متن را برمی‌گرداند."""
    text = _normalize_source(text)
    for character in reversed(text):
        direction = _character_direction(character)
        if direction is not None:
            return direction
    return "en_to_fa"


def convert_text(source_text, *, extras=False):
    """هر بخش را با توجه به زبان همان بخش تبدیل می‌کند.

    با عوض شدن حروف لاتین و فارسی، جهت تبدیل نیز بلافاصله عوض می‌شود.
    نویسه‌های خنثی مانند فاصله و عدد، جهت آخرین حرف را دنبال می‌کنند؛
    نویسه‌های خنثی ابتدای متن از جهت اولین حرف استفاده می‌کنند.
    """
    source_text = _normalize_source(source_text)
    initial_direction = next(
        (
            direction
            for character in source_text
            if (direction := _character_direction(character)) is not None
        ),
        "en_to_fa",
    )
    active_direction = initial_direction
    converted = []

    for character in source_text:
        detected = _character_direction(character)
        if detected is not None:
            active_direction = detected

        if active_direction == "en_to_fa":
            mapping = english_to_persian
            extra_mapping = EXTRAS
        else:
            mapping = persian_to_english
            extra_mapping = EXTRAS_REVERSE

        if extras and character in extra_mapping:
            converted.append(extra_mapping[character])
        else:
            converted.append(mapping.get(character, character))

    return "".join(converted)


def main():
    """اجرای نسخه خط فرمان برنامه با تشخیص خودکار جهت."""
    print("تبدیل خودکار چیدمان کیبورد")
    source_text = input("متن را وارد کنید: ")
    print("نتیجه:", convert_text(source_text))


if __name__ == "__main__":
    main()
