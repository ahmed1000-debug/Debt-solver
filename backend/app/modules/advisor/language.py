"""Work out which language text is written in."""
import re

_ARABIC_LETTERS = re.compile(r"[\u0600-\u06FF]")
_LATIN_LETTERS = re.compile(r"[A-Za-z]")


def detect_language(text: str, default: str = "en") -> str:
    """'ar' when Arabic letters outnumber Latin ones, 'en' when Latin ones do.

    Returns `default` when there is no clear winner (no letters, or a tie).
    """
    arabic = len(_ARABIC_LETTERS.findall(text))
    latin = len(_LATIN_LETTERS.findall(text))
    if arabic == latin:
        return default
    return "ar" if arabic > latin else "en"
