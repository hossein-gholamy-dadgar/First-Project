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
    "C": "ژ"
}

# حروف بزرگ به همان حروف فارسی متناظر با کلید کوچک تبدیل می‌شوند.
for key in list(english_to_persian):
    if len(key) == 1 and "a" <= key <= "z":
        if key.upper() not in english_to_persian:
            english_to_persian[key.upper()] = english_to_persian[key]

# ساخت نگاشت معکوس از کلیدهای اصلی
persian_to_english = {}

for english_key, persian_character in english_to_persian.items():
    if english_key.islower() or english_key == "C":
        persian_to_english[persian_character] = english_key


def convert_text(source_text, direction):
    """تبدیل متن بر اساس جایگاه کلیدها در چیدمان فارسی و انگلیسی.

    direction باید یکی از مقادیر en_to_fa یا fa_to_en باشد.
    """
    if direction == "en_to_fa":
        mapping = english_to_persian
    elif direction == "fa_to_en":
        mapping = persian_to_english
    else:
        raise ValueError("جهت تبدیل نامعتبر است.")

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
