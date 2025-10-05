import unicodedata
import re


def transliterate(text: str) -> str:
    """Transliterate Cyrillic to Latin for Uzbek letters (basic)."""
    mapping = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d",
        "е": "e", "ё": "yo", "ж": "zh", "з": "z", "и": "i",
        "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
        "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
        "у": "u", "ф": "f", "х": "x", "ц": "ts", "ч": "ch",
        "ш": "sh", "щ": "shch", "ъ": "", "ы": "i", "ь": "",
        "э": "e", "ю": "yu", "я": "ya", "қ": "q", "ў": "o‘",
        "ҳ": "h", "ғ": "g‘",

        "А": "A", "Б": "B", "В": "V", "Г": "G", "Д": "D",
        "Е": "E", "Ё": "Yo", "Ж": "Zh", "З": "Z", "И": "I",
        "Й": "Y", "К": "K", "Л": "L", "М": "M", "Н": "N",
        "О": "O", "П": "P", "Р": "R", "С": "S", "Т": "T",
        "У": "U", "Ф": "F", "Х": "X", "Ц": "Ts", "Ч": "Ch",
        "Ш": "Sh", "Щ": "Shch", "Ъ": "", "Ы": "I", "Ь": "",
        "Э": "E", "Ю": "Yu", "Я": "Ya", "Қ": "Q", "Ў": "O‘",
        "Ҳ": "H", "Ғ": "G‘",
    }
    return "".join(mapping.get(c, c) for c in text)

def normalize(text: str) -> str:
    if not text:
        return ""
    text = transliterate(text)
    text = text.lower()
    text = re.sub(r"[^a-z']", "", text)  # keep o‘ and g‘ symbols if needed
    return text
