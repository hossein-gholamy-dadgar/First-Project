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

# نگاشت معکوس فقط از کلیدهای اصلی ساخته می‌شود.
# بنابراین حروف بزرگ، خروجی تبدیل فارسی به انگلیسی را تغییر نمی‌دهند.
persian_to_english = {}

for english_key, persian_character in english_to_persian.items():
    if english_key.islower() or english_key == "C":
        persian_to_english[persian_character] = english_key

print("تبدیل چیدمان کیبورد")
print("1) انگلیسی به فارسی")
print("2) فارسی به انگلیسی")

direction = input("جهت تبدیل را انتخاب کنید (1 یا 2): ").strip()

if direction == "1":
    mapping = english_to_persian
elif direction == "2":
    mapping = persian_to_english
else:
    print("انتخاب نامعتبر است. فقط عدد 1 یا 2 را وارد کنید.")
    raise SystemExit

source_text = input("متن را وارد کنید: ")
result = ""

for character in source_text:
    result += mapping.get(character, character)

print("نتیجه:", result)
