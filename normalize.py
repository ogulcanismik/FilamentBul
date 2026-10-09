import re

from constants import BRANDS, COLOR_MAP, COLORS, MATERIALS

_WORD_CHARS = "0-9a-zçğıöşü"

# Checked in this order so the stored name stays stable.
_SUFFIXES = (
    ("silk", "Silk"),
    ("hyper", "Hyper"),
    ("fast", "Fast"),
    ("eco", "Eco"),
    ("smart", "Smart"),
    ("stone", "Stone"),
    ("marble", "Marble"),
    ("luminous", "Luminous"),
    ("wood", "Wood"),
)


def tr_lower(text: str) -> str:
    translation_table = str.maketrans("İIŞĞÜÖÇ", "iışğüöç")
    return text.translate(translation_table).lower()


def contains_term(text: str, term: str) -> bool:
    pattern = rf"(?<![{_WORD_CHARS}]){re.escape(term)}(?![{_WORD_CHARS}])"
    return re.search(pattern, text) is not None


def longest_term(text: str, terms: list[str]) -> str:
    for term in sorted(terms, key=len, reverse=True):
        if contains_term(text, term):
            return term
    return "other"


def normalize_color_name(raw_name: str) -> str:
    text = tr_lower(raw_name.strip())

    for standard_color, variations in COLOR_MAP.items():
        if any(tr_lower(variation) == text for variation in variations):
            return standard_color

    return next((color for color in COLORS if color in text), "Undefined")


def _has_suffix(text: str, key: str) -> bool:
    if key == "hyper":
        return "hyper" in text or contains_term(text, "hs")
    if key == "wood":
        return "wood" in text or "ahşap" in text
    return key in text


def normalize_product_name(raw_name: str) -> tuple[str, str, str]:
    """Return the display name plus the brand and material stored on the product."""
    text = tr_lower(raw_name.strip())
    brand = longest_term(text, BRANDS)
    material = longest_term(text, MATERIALS)
    color = normalize_color_name(text)

    display = f"{brand.capitalize()} {material.upper()}"
    for key, label in _SUFFIXES:
        if _has_suffix(text, key):
            display += f" {label}"
    display += f" - {color.capitalize()}"
    if "makarasız" in text or "refill" in text:
        display += " (Refill)"

    return display, brand.capitalize(), material.upper()


def parse_price(raw_price: str) -> float | None:
    cleaned = raw_price.replace("₺", "").replace("TL", "").replace("tl", "").strip()
    cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None
